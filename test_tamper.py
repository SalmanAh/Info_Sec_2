"""
Quick script to enable/disable tampering test in client.py
"""

import sys

def enable_tamper():
    with open('app/client.py', 'r', encoding='utf-8') as f:
        content = f.read()
    
    content = content.replace(
        '        # TAMPER TEST: Flip a bit in ciphertext (UNCOMMENT TO TEST)\n'
        '        # ct_bytes = bytearray(b64d(ct_b64))\n'
        '        # ct_bytes[0] ^= 0x01  # Flip first bit\n'
        '        # ct_b64 = b64e(bytes(ct_bytes))',
        '        # TAMPER TEST: Flip a bit in ciphertext (ENABLED)\n'
        '        ct_bytes = bytearray(b64d(ct_b64))\n'
        '        ct_bytes[0] ^= 0x01  # Flip first bit\n'
        '        ct_b64 = b64e(bytes(ct_bytes))'
    )
    
    with open('app/client.py', 'w', encoding='utf-8') as f:
        f.write(content)
    
    print("[+] Tampering ENABLED - messages will be corrupted")

def disable_tamper():
    with open('app/client.py', 'r', encoding='utf-8') as f:
        content = f.read()
    
    content = content.replace(
        '        # TAMPER TEST: Flip a bit in ciphertext (ENABLED)\n'
        '        ct_bytes = bytearray(b64d(ct_b64))\n'
        '        ct_bytes[0] ^= 0x01  # Flip first bit\n'
        '        ct_b64 = b64e(bytes(ct_bytes))',
        '        # TAMPER TEST: Flip a bit in ciphertext (UNCOMMENT TO TEST)\n'
        '        # ct_bytes = bytearray(b64d(ct_b64))\n'
        '        # ct_bytes[0] ^= 0x01  # Flip first bit\n'
        '        # ct_b64 = b64e(bytes(ct_bytes))'
    )
    
    with open('app/client.py', 'w', encoding='utf-8') as f:
        f.write(content)
    
    print("[+] Tampering DISABLED - normal operation restored")

if __name__ == "__main__":
    if len(sys.argv) < 2:
        print("Usage: python test_tamper.py [enable|disable]")
        sys.exit(1)
    
    if sys.argv[1] == "enable":
        enable_tamper()
    elif sys.argv[1] == "disable":
        disable_tamper()
    else:
        print("Invalid option. Use 'enable' or 'disable'")
