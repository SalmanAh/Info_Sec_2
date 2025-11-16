"""AES-128 ECB mode with PKCS#7 padding."""

from cryptography.hazmat.primitives.ciphers import Cipher, algorithms, modes
from cryptography.hazmat.backends import default_backend

def pkcs7_pad(data: bytes, block_size: int = 16) -> bytes:
    """Add PKCS#7 padding to data."""
    padding_length = block_size - (len(data) % block_size)
    padding = bytes([padding_length] * padding_length)
    return data + padding

def pkcs7_unpad(data: bytes) -> bytes:
    """Remove PKCS#7 padding from data."""
    padding_length = data[-1]
    # Validate padding
    if padding_length > len(data) or padding_length == 0:
        raise ValueError("Invalid padding")
    for i in range(padding_length):
        if data[-(i+1)] != padding_length:
            raise ValueError("Invalid padding")
    return data[:-padding_length]

def aes_encrypt(key: bytes, plaintext: bytes) -> bytes:
    """
    Encrypt plaintext using AES-128 ECB mode.
    
    Args:
        key: 16-byte AES key
        plaintext: data to encrypt (will be padded)
    
    Returns:
        ciphertext bytes
    """
    if len(key) != 16:
        raise ValueError("AES-128 requires 16-byte key")
    
    # Pad plaintext
    padded = pkcs7_pad(plaintext)
    
    # Create cipher and encrypt
    cipher = Cipher(algorithms.AES(key), modes.ECB(), backend=default_backend())
    encryptor = cipher.encryptor()
    ciphertext = encryptor.update(padded) + encryptor.finalize()
    
    return ciphertext

def aes_decrypt(key: bytes, ciphertext: bytes) -> bytes:
    """
    Decrypt ciphertext using AES-128 ECB mode.
    
    Args:
        key: 16-byte AES key
        ciphertext: encrypted data
    
    Returns:
        plaintext bytes (unpadded)
    """
    if len(key) != 16:
        raise ValueError("AES-128 requires 16-byte key")
    
    # Create cipher and decrypt
    cipher = Cipher(algorithms.AES(key), modes.ECB(), backend=default_backend())
    decryptor = cipher.decryptor()
    padded = decryptor.update(ciphertext) + decryptor.finalize()
    
    # Remove padding
    plaintext = pkcs7_unpad(padded)
    
    return plaintext
