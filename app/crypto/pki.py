"""X.509 certificate validation functions."""

from cryptography import x509
from cryptography.hazmat.backends import default_backend
from cryptography.hazmat.primitives import hashes
from cryptography.x509.oid import ExtensionOID, NameOID
from datetime import datetime, timezone
import hashlib

def load_cert(cert_pem: bytes):
    """Load X.509 certificate from PEM bytes."""
    return x509.load_pem_x509_certificate(cert_pem, default_backend())

def load_private_key(key_pem: bytes):
    """Load RSA private key from PEM bytes."""
    from cryptography.hazmat.primitives import serialization
    return serialization.load_pem_private_key(
        key_pem,
        password=None,
        backend=default_backend()
    )

def validate_certificate(cert_pem: bytes, ca_cert_pem: bytes, expected_cn: str = None) -> tuple[bool, str]:
    """
    Validate certificate against CA and check validity period.
    
    Args:
        cert_pem: PEM-encoded certificate to validate
        ca_cert_pem: PEM-encoded CA certificate
        expected_cn: expected Common Name (optional)
    
    Returns:
        (is_valid, error_message) tuple
    """
    try:
        cert = load_cert(cert_pem)
        ca_cert = load_cert(ca_cert_pem)
        
        # 1. Check signature - verify cert is signed by CA
        try:
            ca_public_key = ca_cert.public_key()
            ca_public_key.verify(
                cert.signature,
                cert.tbs_certificate_bytes,
                cert.signature_algorithm_parameters,
                cert.signature_hash_algorithm
            )
        except Exception as e:
            return False, f"BAD_CERT: Invalid signature - {str(e)}"
        
        # 2. Check validity period
        now = datetime.now(timezone.utc)
        if now < cert.not_valid_before_utc:
            return False, f"BAD_CERT: Certificate not yet valid (starts {cert.not_valid_before_utc})"
        if now > cert.not_valid_after_utc:
            return False, f"BAD_CERT: Certificate expired (ended {cert.not_valid_after_utc})"
        
        # 3. Check Common Name if specified
        if expected_cn:
            cn = cert.subject.get_attributes_for_oid(NameOID.COMMON_NAME)[0].value
            if cn != expected_cn:
                # Also check Subject Alternative Names
                try:
                    san_ext = cert.extensions.get_extension_for_oid(ExtensionOID.SUBJECT_ALTERNATIVE_NAME)
                    dns_names = san_ext.value.get_values_for_type(x509.DNSName)
                    if expected_cn not in dns_names and cn != expected_cn:
                        return False, f"BAD_CERT: CN mismatch (expected {expected_cn}, got {cn})"
                except x509.ExtensionNotFound:
                    if cn != expected_cn:
                        return False, f"BAD_CERT: CN mismatch (expected {expected_cn}, got {cn})"
        
        return True, "Certificate valid"
        
    except Exception as e:
        return False, f"BAD_CERT: Validation error - {str(e)}"

def get_cert_fingerprint(cert_pem: bytes) -> str:
    """
    Get SHA-256 fingerprint of certificate.
    
    Args:
        cert_pem: PEM-encoded certificate
    
    Returns:
        hex string of certificate fingerprint
    """
    cert = load_cert(cert_pem)
    fingerprint = cert.fingerprint(hashes.SHA256())
    return fingerprint.hex()

def get_cert_subject_cn(cert_pem: bytes) -> str:
    """Extract Common Name from certificate subject."""
    cert = load_cert(cert_pem)
    cn_attrs = cert.subject.get_attributes_for_oid(NameOID.COMMON_NAME)
    if cn_attrs:
        return cn_attrs[0].value
    return "Unknown"
