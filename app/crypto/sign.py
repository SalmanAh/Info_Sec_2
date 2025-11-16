"""RSA signing and verification using PKCS#1 v1.5 with SHA-256."""

from cryptography.hazmat.primitives import hashes, serialization
from cryptography.hazmat.primitives.asymmetric import padding
from cryptography.hazmat.backends import default_backend
from cryptography.x509 import load_pem_x509_certificate

def sign_data(private_key_pem: bytes, data: bytes) -> bytes:
    """
    Sign data using RSA private key with SHA-256.
    
    Args:
        private_key_pem: PEM-encoded RSA private key
        data: data to sign (typically a SHA-256 hash)
    
    Returns:
        signature bytes
    """
    # Load private key
    private_key = serialization.load_pem_private_key(
        private_key_pem,
        password=None,
        backend=default_backend()
    )
    
    # Sign using PKCS#1 v1.5 padding with SHA-256
    signature = private_key.sign(
        data,
        padding.PKCS1v15(),
        hashes.SHA256()
    )
    
    return signature

def verify_signature(cert_pem: bytes, data: bytes, signature: bytes) -> bool:
    """
    Verify RSA signature using certificate's public key.
    
    Args:
        cert_pem: PEM-encoded X.509 certificate
        data: original data that was signed
        signature: signature to verify
    
    Returns:
        True if signature is valid, False otherwise
    """
    try:
        # Load certificate and extract public key
        cert = load_pem_x509_certificate(cert_pem, default_backend())
        public_key = cert.public_key()
        
        # Verify signature
        public_key.verify(
            signature,
            data,
            padding.PKCS1v15(),
            hashes.SHA256()
        )
        return True
    except Exception:
        return False
