"""Script to dump MySQL schema and sample data for submission."""

import sys
from pathlib import Path
sys.path.insert(0, str(Path(__file__).parent.parent))

from app.storage.db import get_connection
import pymysql

def dump_schema_and_data(output_file="database_dump.sql"):
    """Dump database schema and sample data to SQL file."""
    
    try:
        conn = get_connection()
        cursor = conn.cursor()
        
        with open(output_file, 'w') as f:
            # Write header
            f.write("-- SecureChat Database Dump\n")
            f.write("-- Generated for Assignment #2 Submission\n")
            f.write("-- Student: Salman Ahmed (22I-0743)\n\n")
            
            # Dump schema
            f.write("-- ============================================\n")
            f.write("-- TABLE STRUCTURE\n")
            f.write("-- ============================================\n\n")
            
            cursor.execute("SHOW CREATE TABLE users")
            result = cursor.fetchone()
            f.write(f"{result[1]};\n\n")
            
            # Dump sample data
            f.write("-- ============================================\n")
            f.write("-- SAMPLE DATA\n")
            f.write("-- ============================================\n\n")
            
            cursor.execute("SELECT COUNT(*) FROM users")
            count = cursor.fetchone()[0]
            
            if count > 0:
                cursor.execute("SELECT id, email, username, HEX(salt), pwd_hash, created_at FROM users LIMIT 5")
                rows = cursor.fetchall()
                
                f.write("-- Sample users (passwords are salted SHA-256 hashes)\n")
                for row in rows:
                    user_id, email, username, salt_hex, pwd_hash, created_at = row
                    f.write(f"-- User: {username} ({email})\n")
                    f.write(f"INSERT INTO users (id, email, username, salt, pwd_hash, created_at) VALUES\n")
                    f.write(f"  ({user_id}, '{email}', '{username}', UNHEX('{salt_hex}'), '{pwd_hash}', '{created_at}');\n\n")
            else:
                f.write("-- No users registered yet\n")
                f.write("-- Run the client and register some users first\n\n")
            
            # Add statistics
            f.write("-- ============================================\n")
            f.write("-- STATISTICS\n")
            f.write("-- ============================================\n\n")
            f.write(f"-- Total users: {count}\n")
        
        cursor.close()
        conn.close()
        
        print(f"[+] Database dump saved to: {output_file}")
        print(f"[+] Total users in database: {count}")
        
        if count == 0:
            print("\n[!] Note: No users found in database")
            print("    Register some users first by running the client")
        
    except Exception as e:
        print(f"[!] Error dumping database: {e}")
        import traceback
        traceback.print_exc()

if __name__ == "__main__":
    output = "database_dump.sql"
    if len(sys.argv) > 1:
        output = sys.argv[1]
    
    dump_schema_and_data(output)
