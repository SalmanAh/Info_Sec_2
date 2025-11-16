"""Server skeleton — plain TCP; no TLS. See assignment spec."""

import socket
import json
import os
from pathlib import Path
from dotenv import load_dotenv

from app.common.protocol import *
from app.common.utils import *
from app.crypto.aes import aes_encrypt, aes_decrypt
from app.crypto.dh import DH_PRIME, DH_GENERATOR, generate_dh_keypair, compute_dh_shared_secret, derive_aes_key
from app.crypto.pki import validate_certificate, get_cert_fingerprint, get_cert_subject_cn, load_private_key
from app.crypto.sign import verify_signature, sign_data
from app.storage.db import register_user, verify_login, hash_password
from app.storage.transcript import TranscriptManager

load_dotenv()

class SecureChatServer:
    """Secure chat server implementing the protocol."""
    
    def __init__(self):
        self.host = os.getenv('SERVER_HOST', 'localhost')
        self.port = int(os.getenv('SERVER_PORT', 9999))
        
        # Load server certificate and key
        self.cert_path = Path(os.getenv('SERVER_CERT_PATH', 'certs/server_cert.pem'))
        self.key_path = Path(os.getenv('SERVER_KEY_PATH', 'certs/server_key.pem'))
        self.ca_cert_path = Path(os.getenv('CA_CERT_PATH', 'certs/ca_cert.pem'))
        
        # Load certificates
        with open(self.cert_path, 'rb') as f:
            self.server_cert_pem = f.read()
        with open(self.key_path, 'rb') as f:
            self.server_key_pem = f.read()
        with open(self.ca_cert_path, 'rb') as f:
            self.ca_cert_pem = f.read()
        
        self.server_private_key = load_private_key(self.server_key_pem)
        
        print(f"[+] Server initialized")
        print(f"    Listening on: {self.host}:{self.port}")
    
    def handle_client(self, conn: socket.socket, addr):
        """Handle a single client connection."""
        print(f"\n[*] New connection from {addr}")
        
        try:
            # State variables
            client_cert_pem = None
            client_username = None
            session_key = None
            expected_seqno = 1
            transcript = None
            
            while True:
                # Receive message
                data = conn.recv(8192)
                if not data:
                    break
                
                try:
                    msg_dict = json.loads(data.decode('utf-8'))
                    msg_type = msg_dict.get('type')
                    
                    # === CONTROL PLANE: Certificate Exchange ===
                    if msg_type == 'hello':
                        msg = HelloMessage(**msg_dict)
                        print(f"[*] Received HELLO from client")
                        
                        # Validate client certificate
                        client_cert_pem = msg.client_cert.encode('utf-8')
                        is_valid, error_msg = validate_certificate(client_cert_pem, self.ca_cert_pem)
                        
                        if not is_valid:
                            print(f"[!] {error_msg}")
                            response = ResponseMessage(status="bad_cert", message=error_msg)
                            conn.sendall(json.dumps(response.dict()).encode('utf-8'))
                            break
                        
                        print(f"[+] Client certificate validated")
                        print(f"    CN: {get_cert_subject_cn(client_cert_pem)}")
                        
                        # Send server certificate
                        server_hello = ServerHelloMessage(
                            server_cert=self.server_cert_pem.decode('utf-8'),
                            nonce=b64e(os.urandom(16))
                        )
                        conn.sendall(json.dumps(server_hello.dict()).encode('utf-8'))
                        print(f"[+] Sent SERVER_HELLO")
                    
                    # === CONTROL PLANE: DH for Registration/Login ===
                    elif msg_type == 'dh_client':
                        msg = DHClientMessage(**msg_dict)
                        print(f"[*] Received DH_CLIENT (for auth)")
                        
                        # Generate server DH keypair
                        dh_private, dh_public = generate_dh_keypair()
                        
                        # Compute shared secret
                        shared_secret = compute_dh_shared_secret(dh_private, msg.A)
                        temp_aes_key = derive_aes_key(shared_secret)
                        
                        # Send server DH public key
                        dh_response = DHServerMessage(B=dh_public)
                        conn.sendall(json.dumps(dh_response.dict()).encode('utf-8'))
                        print(f"[+] Sent DH_SERVER (temp key established)")
                        
                        # Store temp key for next message
                        self.temp_aes_key = temp_aes_key
                    
                    # === CONTROL PLANE: Registration ===
                    elif msg_type == 'register':
                        # Decrypt the registration data
                        encrypted_data = data.decode('utf-8')
                        msg_dict = json.loads(encrypted_data)
                        
                        # Extract encrypted payload (if sent encrypted)
                        if 'encrypted_payload' in msg_dict:
                            ct = b64d(msg_dict['encrypted_payload'])
                            plaintext = aes_decrypt(self.temp_aes_key, ct)
                            msg_dict = json.loads(plaintext.decode('utf-8'))
                        
                        msg = RegisterMessage(**msg_dict)
                        print(f"[*] Registration request: {msg.username} ({msg.email})")
                        
                        # Register user (password already hashed by client)
                        salt = b64d(msg.salt)
                        # Store the already-hashed password with the salt
                        success, message = register_user(msg.email, msg.username, msg.pwd, salt)
                        
                        if success:
                            print(f"[+] User registered: {msg.username}")
                            client_username = msg.username
                            response = ResponseMessage(status="ok", message="Registration successful")
                        else:
                            print(f"[!] Registration failed: {message}")
                            response = ResponseMessage(status="error", message=message)
                        
                        conn.sendall(json.dumps(response.dict()).encode('utf-8'))
                    
                    # === CONTROL PLANE: Login ===
                    elif msg_type == 'login':
                        # Decrypt if needed
                        if 'encrypted_payload' in msg_dict:
                            ct = b64d(msg_dict['encrypted_payload'])
                            plaintext = aes_decrypt(self.temp_aes_key, ct)
                            msg_dict = json.loads(plaintext.decode('utf-8'))
                        
                        msg = LoginMessage(**msg_dict)
                        print(f"[*] Login request: {msg.email}")
                        
                        # Verify credentials (password already hashed by client)
                        success, message = verify_login(msg.email, msg.pwd)
                        
                        if success:
                            print(f"[+] Login successful: {msg.email}")
                            client_username = msg.email.split('@')[0]
                            response = ResponseMessage(status="ok", message="Login successful")
                        else:
                            print(f"[!] Login failed: {message}")
                            response = ResponseMessage(status="error", message=message)
                        
                        conn.sendall(json.dumps(response.dict()).encode('utf-8'))
                    
                    # === KEY AGREEMENT: Session DH ===
                    elif msg_type == 'dh_session':
                        msg = DHClientMessage(**msg_dict)
                        print(f"[*] Received DH_SESSION (for chat)")
                        
                        # Generate server DH keypair for session
                        dh_private, dh_public = generate_dh_keypair()
                        
                        # Compute shared secret
                        shared_secret = compute_dh_shared_secret(dh_private, msg.A)
                        session_key = derive_aes_key(shared_secret)
                        
                        # Send server DH public key
                        dh_response = DHServerMessage(B=dh_public)
                        conn.sendall(json.dumps(dh_response.dict()).encode('utf-8'))
                        print(f"[+] Session key established")
                        
                        # Initialize transcript
                        transcript_path = f"transcripts/server_{client_username}_{now_ms()}.txt"
                        transcript = TranscriptManager(transcript_path)
                        print(f"[+] Transcript initialized: {transcript_path}")
                    
                    # === DATA PLANE: Encrypted Messages ===
                    elif msg_type == 'msg':
                        msg = ChatMessage(**msg_dict)
                        
                        # 1. Check sequence number (replay protection)
                        if msg.seqno != expected_seqno:
                            print(f"[!] REPLAY detected: expected {expected_seqno}, got {msg.seqno}")
                            response = ResponseMessage(status="replay", message="Invalid sequence number")
                            conn.sendall(json.dumps(response.dict()).encode('utf-8'))
                            continue
                        
                        # 2. Verify signature
                        # Recompute hash: SHA256(seqno || ts || ct)
                        hash_data = f"{msg.seqno}{msg.ts}{msg.ct}".encode('utf-8')
                        hash_digest = sha256_hex(hash_data).encode('utf-8')
                        
                        signature = b64d(msg.sig)
                        if not verify_signature(client_cert_pem, hash_digest, signature):
                            print(f"[!] SIG_FAIL: Invalid signature")
                            response = ResponseMessage(status="sig_fail", message="Signature verification failed")
                            conn.sendall(json.dumps(response.dict()).encode('utf-8'))
                            continue
                        
                        # 3. Decrypt message
                        ciphertext = b64d(msg.ct)
                        plaintext = aes_decrypt(session_key, ciphertext)
                        message_text = plaintext.decode('utf-8')
                        
                        print(f"[{msg.seqno}] Client: {message_text}")
                        
                        # 4. Log to transcript
                        client_fingerprint = get_cert_fingerprint(client_cert_pem)
                        transcript.append_message(msg.seqno, msg.ts, msg.ct, msg.sig, client_fingerprint)
                        
                        # 5. Increment expected sequence
                        expected_seqno += 1
                        
                        # 6. Check for exit command
                        if message_text.strip().lower() in ['exit', 'quit', 'bye']:
                            print(f"[*] Client requested disconnect")
                            
                            # Generate session receipt
                            first_seq, last_seq = transcript.get_sequence_range()
                            transcript_hash = transcript.compute_transcript_hash()
                            
                            # Sign transcript hash
                            receipt_sig = sign_data(self.server_key_pem, transcript_hash.encode('utf-8'))
                            
                            receipt = SessionReceipt(
                                peer="server",
                                first_seq=first_seq,
                                last_seq=last_seq,
                                transcript_sha256=transcript_hash,
                                sig=b64e(receipt_sig)
                            )
                            
                            conn.sendall(json.dumps(receipt.dict()).encode('utf-8'))
                            print(f"[+] Session receipt sent")
                            break
                        
                        # Send acknowledgment
                        response = ResponseMessage(status="ok", message="Message received")
                        conn.sendall(json.dumps(response.dict()).encode('utf-8'))
                    
                    else:
                        print(f"[!] Unknown message type: {msg_type}")
                
                except json.JSONDecodeError as e:
                    print(f"[!] JSON decode error: {e}")
                    break
                except Exception as e:
                    print(f"[!] Error processing message: {e}")
                    import traceback
                    traceback.print_exc()
                    break
        
        except Exception as e:
            print(f"[!] Connection error: {e}")
            import traceback
            traceback.print_exc()
        finally:
            conn.close()
            print(f"[*] Connection closed: {addr}")
    
    def start(self):
        """Start the server."""
        server_socket = socket.socket(socket.AF_INET, socket.SOCK_STREAM)
        server_socket.setsockopt(socket.SOL_SOCKET, socket.SO_REUSEADDR, 1)
        server_socket.bind((self.host, self.port))
        server_socket.listen(5)
        
        print(f"[+] Server listening on {self.host}:{self.port}")
        print(f"[*] Waiting for connections...")
        
        try:
            while True:
                conn, addr = server_socket.accept()
                self.handle_client(conn, addr)
        except KeyboardInterrupt:
            print("\n[*] Server shutting down...")
        finally:
            server_socket.close()

def main():
    server = SecureChatServer()
    server.start()

if __name__ == "__main__":
    main()
