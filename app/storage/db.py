"""MySQL users table + salted hashing (no chat storage)."""

import pymysql
import secrets
import hashlib
import os
from dotenv import load_dotenv

load_dotenv()

# Database configuration
DB_CONFIG = {
    'host': os.getenv('DB_HOST', 'localhost'),
    'port': int(os.getenv('DB_PORT', 3306)),
    'user': os.getenv('DB_USER', 'scuser'),
    'password': os.getenv('DB_PASSWORD', 'scpass'),
    'database': os.getenv('DB_NAME', 'securechat'),
}

def get_connection():
    """Create and return a database connection."""
    return pymysql.connect(**DB_CONFIG)

def init_database():
    """Initialize database schema."""
    conn = get_connection()
    cursor = conn.cursor()
    
    # Create users table
    cursor.execute("""
        CREATE TABLE IF NOT EXISTS users (
            id INT AUTO_INCREMENT PRIMARY KEY,
            email VARCHAR(255) UNIQUE NOT NULL,
            username VARCHAR(255) UNIQUE NOT NULL,
            salt VARBINARY(16) NOT NULL,
            pwd_hash CHAR(64) NOT NULL,
            created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
        )
    """)
    
    conn.commit()
    cursor.close()
    conn.close()
    print("[+] Database initialized successfully")

def generate_salt() -> bytes:
    """Generate a random 16-byte salt."""
    return secrets.token_bytes(16)

def hash_password(salt: bytes, password: str) -> str:
    """
    Compute salted password hash: SHA256(salt || password).
    
    Args:
        salt: 16-byte random salt
        password: plaintext password
    
    Returns:
        hex string of hash (64 characters)
    """
    # Concatenate salt and password
    data = salt + password.encode('utf-8')
    # Hash and return hex
    return hashlib.sha256(data).hexdigest()

def register_user(email: str, username: str, password: str, salt: bytes = None) -> tuple[bool, str]:
    """
    Register a new user with salted password hash.
    
    Args:
        email: user email
        username: unique username
        password: plaintext password OR pre-hashed password
        salt: optional salt (if None, generates new one)
    
    Returns:
        (success, message) tuple
    """
    try:
        conn = get_connection()
        cursor = conn.cursor()
        
        # Check if user already exists
        cursor.execute("SELECT id FROM users WHERE email = %s OR username = %s", (email, username))
        if cursor.fetchone():
            cursor.close()
            conn.close()
            return False, "User already exists"
        
        # If salt not provided, generate it and hash password
        if salt is None:
            salt = generate_salt()
            pwd_hash = hash_password(salt, password)
        else:
            # Password is already hashed, use as-is
            pwd_hash = password
        
        # Insert user
        cursor.execute(
            "INSERT INTO users (email, username, salt, pwd_hash) VALUES (%s, %s, %s, %s)",
            (email, username, salt, pwd_hash)
        )
        
        conn.commit()
        cursor.close()
        conn.close()
        
        return True, "User registered successfully"
        
    except Exception as e:
        return False, f"Registration error: {str(e)}"

def verify_login(email: str, password: str) -> tuple[bool, str]:
    """
    Verify user login credentials.
    
    Args:
        email: user email
        password: plaintext password
    
    Returns:
        (success, message) tuple
    """
    try:
        conn = get_connection()
        cursor = conn.cursor()
        
        # Fetch user salt and hash
        cursor.execute("SELECT salt, pwd_hash, username FROM users WHERE email = %s", (email,))
        result = cursor.fetchone()
        
        cursor.close()
        conn.close()
        
        if not result:
            return False, "User not found"
        
        stored_salt, stored_hash, username = result
        
        # Compute hash with provided password
        computed_hash = hash_password(stored_salt, password)
        
        # Constant-time comparison
        if secrets.compare_digest(computed_hash, stored_hash):
            return True, f"Login successful (username: {username})"
        else:
            return False, "Invalid password"
            
    except Exception as e:
        return False, f"Login error: {str(e)}"

def get_user_salt(email: str) -> bytes:
    """
    Get salt for a user (needed for client-side hashing).
    
    Args:
        email: user email
    
    Returns:
        salt bytes or None if user not found
    """
    try:
        conn = get_connection()
        cursor = conn.cursor()
        
        cursor.execute("SELECT salt FROM users WHERE email = %s", (email,))
        result = cursor.fetchone()
        
        cursor.close()
        conn.close()
        
        if result:
            return result[0]
        return None
        
    except Exception:
        return None

if __name__ == "__main__":
    import sys
    if len(sys.argv) > 1 and sys.argv[1] == "--init":
        init_database()
