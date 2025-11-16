"""Verification script to check if setup is complete."""

import sys
from pathlib import Path

def check_file(path, description):
    """Check if a file exists."""
    if Path(path).exists():
        print(f"[✓] {description}: {path}")
        return True
    else:
        print(f"[✗] {description} missing: {path}")
        return False

def main():
    print("=" * 60)
    print("SecureChat Setup Verification")
    print("=" * 60)
    print()
    
    all_good = True
    
    # Check certificates
    print("[*] Checking PKI certificates...")
    all_good &= check_file("certs/ca_cert.pem", "Root CA certificate")
    all_good &= check_file("certs/ca_key.pem", "Root CA private key")
    all_good &= check_file("certs/server_cert.pem", "Server certificate")
    all_good &= check_file("certs/server_key.pem", "Server private key")
    all_good &= check_file("certs/client_cert.pem", "Client certificate")
    all_good &= check_file("certs/client_key.pem", "Client private key")
    print()
    
    # Check environment
    print("[*] Checking environment...")
    all_good &= check_file(".env", "Environment configuration")
    print()
    
    # Check Python modules
    print("[*] Checking Python dependencies...")
    try:
        import cryptography
        print("[✓] cryptography library installed")
    except ImportError:
        print("[✗] cryptography library not installed")
        all_good = False
    
    try:
        import pymysql
        print("[✓] pymysql library installed")
    except ImportError:
        print("[✗] pymysql library not installed")
        all_good = False
    
    try:
        import pydantic
        print("[✓] pydantic library installed")
    except ImportError:
        print("[✗] pydantic library not installed")
        all_good = False
    
    print()
    
    # Test database connection
    print("[*] Testing database connection...")
    try:
        from app.storage.db import get_connection
        conn = get_connection()
        conn.close()
        print("[✓] Database connection successful")
    except Exception as e:
        print(f"[✗] Database connection failed: {e}")
        print("    Make sure MySQL is running and credentials in .env are correct")
        all_good = False
    
    print()
    print("=" * 60)
    
    if all_good:
        print("[✓] All checks passed! You're ready to run SecureChat.")
        print()
        print("Next steps:")
        print("  1. Terminal 1: python -m app.server")
        print("  2. Terminal 2: python -m app.client")
    else:
        print("[✗] Some checks failed. Please complete the setup steps.")
        print()
        print("Run setup:")
        print("  Windows: setup.bat")
        print("  Linux/Mac: ./setup.sh")
        sys.exit(1)
    
    print("=" * 60)

if __name__ == "__main__":
    main()
