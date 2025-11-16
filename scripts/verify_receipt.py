"""Offline verification script for session receipts (non-repudiation)."""

import sys
import json
from pathlib import Path

sys.path.insert(0, str(Path(__file__).parent.parent))

from app.storage.transcript import TranscriptManager
from app.crypto.sign import verify_signature
from app.common.utils import b64d

def verify_session_receipt(transcript_path, receipt_json, cert_path):
    """
    Verify a session receipt offline.
    
    Args:
        transcript_path: path to transcript file
        receipt_json: JSON string or dict of session receipt
        cert_path: path to signer's certificate
    """
    print("=" * 60)
    print("Session Receipt Verification")
    print("=" * 60)
    print()
    
    # Load receipt
    if isinstance(receipt_json, str):
        with open(receipt_json, 'r') as f:
            receipt = json.load(f)
    else:
        receipt = receipt_json
    
    print(f"[*] Receipt from: {receipt['peer']}")
    print(f"[*] Sequence range: {receipt['first_seq']} to {receipt['last_seq']}")
    print(f"[*] Transcript hash: {receipt['transcript_sha256']}")
    print()
    
    # Load transcript
    print(f"[*] Loading transcript: {transcript_path}")
    tm = TranscriptManager(transcript_path)
    
    # Compute transcript hash
    print(f"[*] Computing transcript hash...")
    computed_hash = tm.compute_transcript_hash()
    print(f"    Computed: {computed_hash}")
    print(f"    Expected: {receipt['transcript_sha256']}")
    
    # Verify hash matches
    if computed_hash == receipt['transcript_sha256']:
        print(f"[✓] Transcript hash matches!")
    else:
        print(f"[✗] Transcript hash mismatch!")
        print(f"    This means the transcript has been tampered with!")
        return False
    
    print()
    
    # Load certificate
    print(f"[*] Loading certificate: {cert_path}")
    with open(cert_path, 'rb') as f:
        cert_pem = f.read()
    
    # Verify signature
    print(f"[*] Verifying signature...")
    signature = b64d(receipt['sig'])
    hash_bytes = receipt['transcript_sha256'].encode('utf-8')
    
    if verify_signature(cert_pem, hash_bytes, signature):
        print(f"[✓] Signature valid!")
        print(f"    The receipt was signed by the holder of this certificate")
    else:
        print(f"[✗] Signature invalid!")
        print(f"    The receipt may be forged or tampered with!")
        return False
    
    print()
    
    # Verify individual messages
    print(f"[*] Verifying individual message signatures...")
    with open(transcript_path, 'r') as f:
        lines = f.readlines()
    
    verified_count = 0
    failed_count = 0
    
    for i, line in enumerate(lines, 1):
        if not line.strip():
            continue
        
        parts = line.strip().split('|')
        if len(parts) != 5:
            print(f"[!] Line {i}: Invalid format")
            continue
        
        seqno, ts, ct, sig, peer_fp = parts
        
        # Recompute hash for this message
        hash_data = f"{seqno}{ts}{ct}".encode('utf-8')
        from app.common.utils import sha256_hex
        hash_digest = sha256_hex(hash_data).encode('utf-8')
        
        # Verify signature
        sig_bytes = b64d(sig)
        if verify_signature(cert_pem, hash_digest, sig_bytes):
            verified_count += 1
        else:
            failed_count += 1
            print(f"[!] Line {i} (seqno {seqno}): Signature verification failed!")
    
    print(f"[*] Message verification complete:")
    print(f"    Verified: {verified_count}")
    print(f"    Failed: {failed_count}")
    
    if failed_count == 0:
        print()
        print("=" * 60)
        print("[✓] NON-REPUDIATION VERIFIED")
        print("=" * 60)
        print()
        print("This session receipt provides cryptographic proof that:")
        print(f"  1. The transcript has not been tampered with")
        print(f"  2. All messages were signed by the certificate holder")
        print(f"  3. The {receipt['peer']} cannot deny participation")
        return True
    else:
        print()
        print("=" * 60)
        print("[✗] VERIFICATION FAILED")
        print("=" * 60)
        return False

def main():
    if len(sys.argv) < 4:
        print("Usage: python verify_receipt.py <transcript_file> <receipt_json> <cert_file>")
        print()
        print("Example:")
        print("  python scripts/verify_receipt.py \\")
        print("    transcripts/client_1234567890.txt \\")
        print("    receipt.json \\")
        print("    certs/server_cert.pem")
        sys.exit(1)
    
    transcript_path = sys.argv[1]
    receipt_json = sys.argv[2]
    cert_path = sys.argv[3]
    
    if not Path(transcript_path).exists():
        print(f"[!] Transcript file not found: {transcript_path}")
        sys.exit(1)
    
    if not Path(receipt_json).exists():
        print(f"[!] Receipt file not found: {receipt_json}")
        sys.exit(1)
    
    if not Path(cert_path).exists():
        print(f"[!] Certificate file not found: {cert_path}")
        sys.exit(1)
    
    success = verify_session_receipt(transcript_path, receipt_json, cert_path)
    sys.exit(0 if success else 1)

if __name__ == "__main__":
    main()
