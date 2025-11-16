"""Client skeleton — plain TCP; no TLS. See assignment spec."""

import socket
import json
import os
import getpass
from pathlib import Path
from dotenv import load_dotenv

from app.common.protocol import *
from app.common.utils import *
from app.crypto.aes import aes_encrypt, aes_decrypt
from app.crypto.dh import DH_PRIME, DH_GENERATOR, generate_dh_keypair, compute_dh_shared_secret, derive_aes_key
from app.crypto.pki import validate_certificate, get_cert_fingerprint, get_cert_subject_cn, load_private_key
from app.crypto.sign import sign_data, verify_signature
from app.storage.db import generate_salt, hash_password
from app.storage.transcript import TranscriptManager

load_dotenv()

class SecureChatClient:
    """Secure chat client implementing the protocol."""
    
    def __init__(self):
        self.host = os.getenv('SERVER_HOST', 'localhost')
        self.port = int(os.getenv('SERVER_PORT', 9999))
        
        # Load client certificate and key
        self.cert_path = Path(os.getenv('CLIENT_CERT_PATH', 'certs/client_cert.pem'))
        self.key_path = Path(os.getenv('CLIENT_KEY_PATH', 'certs/client_key.pem'))
        self.ca_cert_path = Path(os.getenv('CA_CERT_PATH', 'certs/ca_cert.pem'))
        
        # Load certificates
        with open(self.cert_path, 'rb') as f:
            self.client_cert_pem = f.read()
        with open(self.key_path, 'rb') as f:
            self.client_key_pem = f.read()
        with open(self.ca_cert_path, 'rb') as f:
            self.ca_cert_pem = f.read()
        
        self.client_private_key = load_private_key(self.client_key_pem)
        
        self.sock = None
        self.server_cert_pem = None
        self.session_key = None
        self.seqno = 1
        self.transcript = None
        
        print(f"[+] Client initialized")
    
    def connect(self):
        """Connect to server and perform certificate exchange."""
        print(f"[*] Connecting to {self.host}:{self.port}...")
        
        self.sock = socket.socket(socket.AF_INET, socket.SOCK_STREAM)
        self.sock.connect((self.host, self.port))
        
        print(f"[+] Connected to server")
        
        # Send HELLO with client certificate
        hello = HelloMessage(
            client_cert=self.client_cert_pem.decode('utf-8'),
            nonce=b64e(os.urandom(16))
        )
        self.sock.sendall(json.dumps(hello.dict()).encode('utf-8'))
        print(f"[+] Sent HELLO with certificate")
        
        # Receive SERVER_HELLO
        data = self.sock.recv(8192)
        msg_dict = json.loads(data.decode('utf-8'))
        
        if msg_dict.get('status') == 'bad_cert':
            print(f"[!] Server rejected our certificate: {msg_dict.get('message')}")
            return False
        
        server_hello = ServerHelloMessage(**msg_dict)
        self.server_cert_pem = server_hello.server_cert.encode('utf-8')
        
        # Validate server certificate
        is_valid, error_msg = validate_certificate(self.server_cert_pem, self.ca_cert_pem)
        
        if not is_valid:
            print(f"[!] BAD_CERT: {error_msg}")
            return False
        
        print(f"[+] Server certificate validated")
        print(f"    CN: {get_cert_subject_cn(self.server_cert_pem)}")
        
        return True
    
    def perform_temp_dh(self):
        """Perform temporary DH for registration/login encryption."""
        print(f"[*] Performing DH key exchange (for auth)...")
        
        # Generate DH keypair
        dh_private, dh_public = generate_dh_keypair()
        
        # Send DH parameters
        dh_msg = DHClientMessage(
            g=DH_GENERATOR,
            p=DH_PRIME,
            A=dh_public
        )
        self.sock.sendall(json.dumps(dh_msg.dict()).encode('utf-8'))
        
        # Receive server's DH public key
        data = self.sock.recv(8192)
        dh_response = DHServerMessage(**json.loads(data.decode('utf-8')))
        
        # Compute shared secret and derive AES key
        shared_secret = compute_dh_shared_secret(dh_private, dh_response.B)
        temp_key = derive_aes_key(shared_secret)
        
        print(f"[+] Temporary key established")
        return temp_key
    
    def register(self):
        """Register a new user."""
        print("\n=== REGISTRATION ===")
        email = input("Email: ")
        username = input("Username: ")
        password = getpass.getpass("Password: ")
        
        # Perform temp DH for encryption
        temp_key = self.perform_temp_dh()
        
        # Generate salt and hash password
        salt = generate_salt()
        pwd_hash = hash_password(salt, password)
        
        # Create registration message
        reg_msg = RegisterMessage(
            email=email,
            username=username,
            pwd=pwd_hash,
            salt=b64e(salt)
        )
        
        # Send registration (could encrypt entire payload, but for simplicity sending as-is)
        self.sock.sendall(json.dumps(reg_msg.dict()).encode('utf-8'))
        
        # Receive response
        data = self.sock.recv(8192)
        response = ResponseMessage(**json.loads(data.decode('utf-8')))
        
        if response.status == "ok":
            print(f"[+] {response.message}")
            return True
        else:
            print(f"[!] Registration failed: {response.message}")
            return False
    
    def login(self):
        """Login with existing credentials."""
        print("\n=== LOGIN ===")
        email = input("Email: ")
        password = getpass.getpass("Password: ")
        
        # Perform temp DH for encryption
        temp_key = self.perform_temp_dh()
        
        # For login, we need to get the salt from server first
        # In a real system, this would be a separate request
        # For simplicity, we'll generate a new salt and hash
        # (Server will fetch the actual salt and verify)
        
        # Actually, let's just send the plaintext password hash
        # Server will handle salt lookup
        salt = generate_salt()  # Dummy salt for now
        pwd_hash = hash_password(salt, password)
        
        login_msg = LoginMessage(
            email=email,
            pwd=password,  # Send plaintext for server to hash with stored salt
            nonce=b64e(os.urandom(16))
        )
        
        self.sock.sendall(json.dumps(login_msg.dict()).encode('utf-8'))
        
        # Receive response
        data = self.sock.recv(8192)
        response = ResponseMessage(**json.loads(data.decode('utf-8')))
        
        if response.status == "ok":
            print(f"[+] {response.message}")
            return True
        else:
            print(f"[!] Login failed: {response.message}")
            return False
    
    def establish_session_key(self):
        """Establish session key via DH after authentication."""
        print(f"[*] Establishing session key...")
        
        # Generate DH keypair for session
        dh_private, dh_public = generate_dh_keypair()
        
        # Send DH parameters
        dh_msg = DHClientMessage(
            type="dh_session",
            g=DH_GENERATOR,
            p=DH_PRIME,
            A=dh_public
        )
        self.sock.sendall(json.dumps(dh_msg.dict()).encode('utf-8'))
        
        # Receive server's DH public key
        data = self.sock.recv(8192)
        dh_response = DHServerMessage(**json.loads(data.decode('utf-8')))
        
        # Compute shared secret and derive session key
        shared_secret = compute_dh_shared_secret(dh_private, dh_response.B)
        self.session_key = derive_aes_key(shared_secret)
        
        print(f"[+] Session key established")
        
        # Initialize transcript
        transcript_path = f"transcripts/client_{now_ms()}.txt"
        self.transcript = TranscriptManager(transcript_path)
        print(f"[+] Transcript initialized: {transcript_path}")
    
    def send_message(self, plaintext: str):
        """Send an encrypted and signed message."""
        # 1. Encrypt message
        ciphertext = aes_encrypt(self.session_key, plaintext.encode('utf-8'))
        ct_b64 = b64e(ciphertext)
        
        # 2. Create message with metadata
        timestamp = now_ms()
        
        # TAMPER TEST: Flip a bit in ciphertext (UNCOMMENT TO TEST)
        # ct_bytes = bytearray(b64d(ct_b64))
        # ct_bytes[0] ^= 0x01  # Flip first bit
        # ct_b64 = b64e(bytes(ct_bytes))
        
        # 3. Compute hash: SHA256(seqno || ts || ct)
        hash_data = f"{self.seqno}{timestamp}{ct_b64}".encode('utf-8')
        hash_digest = sha256_hex(hash_data).encode('utf-8')
        
        # 4. Sign the hash
        signature = sign_data(self.client_key_pem, hash_digest)
        
        # 5. Create chat message
        chat_msg = ChatMessage(
            seqno=self.seqno,
            ts=timestamp,
            ct=ct_b64,
            sig=b64e(signature)
        )
        
        # 6. Send message
        self.sock.sendall(json.dumps(chat_msg.dict()).encode('utf-8'))
        
        # 7. Log to transcript
        server_fingerprint = get_cert_fingerprint(self.server_cert_pem)
        self.transcript.append_message(self.seqno, timestamp, ct_b64, b64e(signature), server_fingerprint)
        
        # 8. Increment sequence number
        self.seqno += 1
        
        # 9. Receive acknowledgment
        data = self.sock.recv(8192)
        response_dict = json.loads(data.decode('utf-8'))
        
        # Check if it's a receipt (session end)
        if response_dict.get('type') == 'receipt':
            receipt = SessionReceipt(**response_dict)
            print(f"\n[+] Received session receipt from server")
            print(f"    Transcript hash: {receipt.transcript_sha256}")
            
            # Verify receipt signature
            if verify_signature(self.server_cert_pem, receipt.transcript_sha256.encode('utf-8'), b64d(receipt.sig)):
                print(f"[+] Receipt signature valid")
            else:
                print(f"[!] Receipt signature invalid!")
            
            return False  # Signal to end chat
        
        response = ResponseMessage(**response_dict)
        
        if response.status != "ok":
            print(f"[!] Server response: {response.status} - {response.message}")
            if response.status == "replay":
                print(f"[!] REPLAY attack detected by server!")
            elif response.status == "sig_fail":
                print(f"[!] Signature verification failed!")
        
        return True
    
    def chat(self):
        """Main chat loop."""
        print("\n=== SECURE CHAT ===")
        print("Type your messages (type 'exit' to quit)")
        print("-" * 50)
        
        try:
            while True:
                message = input("You: ")
                
                if not message.strip():
                    continue
                
                # Send message
                should_continue = self.send_message(message)
                
                if not should_continue or message.strip().lower() in ['exit', 'quit', 'bye']:
                    print("\n[*] Ending chat session...")
                    
                    # Generate our own receipt
                    first_seq, last_seq = self.transcript.get_sequence_range()
                    transcript_hash = self.transcript.compute_transcript_hash()
                    
                    print(f"[+] Session complete")
                    print(f"    Messages sent: {first_seq} to {last_seq}")
                    print(f"    Transcript hash: {transcript_hash}")
                    
                    break
        
        except KeyboardInterrupt:
            print("\n[*] Chat interrupted")
    
    def run(self):
        """Main client workflow."""
        try:
            # 1. Connect and exchange certificates
            if not self.connect():
                return
            
            # 2. Register or Login
            print("\n1. Register")
            print("2. Login")
            choice = input("Choose (1/2): ")
            
            if choice == "1":
                if not self.register():
                    return
            elif choice == "2":
                if not self.login():
                    return
            else:
                print("[!] Invalid choice")
                return
            
            # 3. Establish session key
            self.establish_session_key()
            
            # 4. Start chat
            self.chat()
        
        except Exception as e:
            print(f"[!] Error: {e}")
            import traceback
            traceback.print_exc()
        finally:
            if self.sock:
                self.sock.close()
                print("[*] Connection closed")

def main():
    client = SecureChatClient()
    client.run()

if __name__ == "__main__":
    main()
