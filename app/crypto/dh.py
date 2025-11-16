"""Diffie-Hellman key exchange and session key derivation."""

import secrets
import hashlib

# Safe prime and generator for DH (2048-bit)
# Using RFC 3526 Group 14 parameters
DH_PRIME = int(
    "FFFFFFFFFFFFFFFFC90FDAA22168C234C4C6628B80DC1CD1"
    "29024E088A67CC74020BBEA63B139B22514A08798E3404DD"
    "EF9519B3CD3A431B302B0A6DF25F14374FE1356D6D51C245"
    "E485B576625E7EC6F44C42E9A637ED6B0BFF5CB6F406B7ED"
    "EE386BFB5A899FA5AE9F24117C4B1FE649286651ECE45B3D"
    "C2007CB8A163BF0598DA48361C55D39A69163FA8FD24CF5F"
    "83655D23DCA3AD961C62F356208552BB9ED529077096966D"
    "670C354E4ABC9804F1746C08CA18217C32905E462E36CE3B"
    "E39E772C180E86039B2783A2EC07A28FB5C55DF06F4C52C9"
    "DE2BCBF6955817183995497CEA956AE515D2261898FA0510"
    "15728E5A8AACAA68FFFFFFFFFFFFFFFF", 16
)
DH_GENERATOR = 2

def generate_dh_keypair():
    """
    Generate DH private and public keys.
    
    Returns:
        (private_key, public_key) tuple
        private_key: random secret exponent
        public_key: g^private mod p
    """
    # Generate random private key (256 bits)
    private_key = secrets.randbits(256)
    
    # Compute public key: g^private mod p
    public_key = pow(DH_GENERATOR, private_key, DH_PRIME)
    
    return private_key, public_key

def compute_dh_shared_secret(private_key: int, peer_public_key: int) -> int:
    """
    Compute DH shared secret.
    
    Args:
        private_key: our private exponent
        peer_public_key: peer's public key (g^b mod p)
    
    Returns:
        shared_secret: peer_public^private mod p
    """
    shared_secret = pow(peer_public_key, private_key, DH_PRIME)
    return shared_secret

def derive_aes_key(shared_secret: int) -> bytes:
    """
    Derive AES-128 key from DH shared secret.
    
    K = Trunc16(SHA256(big-endian(Ks)))
    
    Args:
        shared_secret: DH shared secret (integer)
    
    Returns:
        16-byte AES key
    """
    # Convert shared secret to big-endian bytes
    # Calculate byte length needed
    byte_length = (shared_secret.bit_length() + 7) // 8
    secret_bytes = shared_secret.to_bytes(byte_length, byteorder='big')
    
    # Hash and truncate to 16 bytes
    hash_digest = hashlib.sha256(secret_bytes).digest()
    aes_key = hash_digest[:16]
    
    return aes_key
