"""Pydantic models for all protocol messages."""

from pydantic import BaseModel
from typing import Optional

# Control Plane Messages
class HelloMessage(BaseModel):
    """Client sends certificate and nonce to server."""
    type: str = "hello"
    client_cert: str  # PEM format
    nonce: str  # base64 encoded

class ServerHelloMessage(BaseModel):
    """Server responds with its certificate and nonce."""
    type: str = "server_hello"
    server_cert: str  # PEM format
    nonce: str  # base64 encoded

class RegisterMessage(BaseModel):
    """Client registration with encrypted credentials."""
    type: str = "register"
    email: str
    username: str
    pwd: str  # base64(sha256(salt||password))
    salt: str  # base64 encoded salt

class LoginMessage(BaseModel):
    """Client login with encrypted credentials."""
    type: str = "login"
    email: str
    pwd: str  # base64(sha256(salt||password))
    nonce: str  # base64 for freshness

# Key Agreement Messages
class DHClientMessage(BaseModel):
    """Client sends DH public parameters and public key."""
    type: str = "dh_client"
    g: int  # generator
    p: int  # prime modulus
    A: int  # client public key (g^a mod p)

class DHServerMessage(BaseModel):
    """Server responds with its DH public key."""
    type: str = "dh_server"
    B: int  # server public key (g^b mod p)

# Data Plane Messages
class ChatMessage(BaseModel):
    """Encrypted and signed chat message."""
    type: str = "msg"
    seqno: int  # sequence number for replay protection
    ts: int  # timestamp in milliseconds
    ct: str  # base64 encoded ciphertext
    sig: str  # base64 RSA signature over SHA256(seqno||ts||ct)

# Non-Repudiation
class SessionReceipt(BaseModel):
    """Signed transcript hash for non-repudiation."""
    type: str = "receipt"
    peer: str  # "client" or "server"
    first_seq: int
    last_seq: int
    transcript_sha256: str  # hex digest
    sig: str  # base64 RSA signature over transcript hash

# Response Messages
class ResponseMessage(BaseModel):
    """Generic response for success/error."""
    type: str = "response"
    status: str  # "ok", "error", "bad_cert", "sig_fail", "replay"
    message: Optional[str] = None
