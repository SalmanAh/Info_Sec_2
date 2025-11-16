"""
Quick script to enable/disable replay attack test in client.py
"""

import sys

def enable_replay():
    with open('app/client.py', 'r', encoding='utf-8') as f:
        content = f.read()
    
    # Find the line that increments seqno
    content = content.replace(
        '        self.seqno += 1',
        '        # self.seqno += 1  # REPLAY TEST: Disabled to reuse sequence number'
    )
    
    with open('app/client.py', 'w', encoding='utf-8') as f:
        f.write(content)
    
    print("[+] Replay test ENABLED - sequence numbers will NOT increment")
    print("[!] First message will work, second will be rejected as replay")

def disable_replay():
    with open('app/client.py', 'r', encoding='utf-8') as f:
        content = f.read()
    
    content = content.replace(
        '        # self.seqno += 1  # REPLAY TEST: Disabled to reuse sequence number',
        '        self.seqno += 1'
    )
    
    with open('app/client.py', 'w', encoding='utf-8') as f:
        f.write(content)
    
    print("[+] Replay test DISABLED - normal operation restored")

if __name__ == "__main__":
    if len(sys.argv) < 2:
        print("Usage: python test_replay.py [enable|disable]")
        sys.exit(1)
    
    if sys.argv[1] == "enable":
        enable_replay()
    elif sys.argv[1] == "disable":
        disable_replay()
    else:
        print("Invalid option. Use 'enable' or 'disable'")
