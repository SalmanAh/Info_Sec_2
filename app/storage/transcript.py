"""Append-only transcript + TranscriptHash helpers."""

import hashlib
from pathlib import Path
from datetime import datetime

class TranscriptManager:
    """Manages append-only transcript for non-repudiation."""
    
    def __init__(self, filepath: str):
        """
        Initialize transcript manager.
        
        Args:
            filepath: path to transcript file
        """
        self.filepath = Path(filepath)
        self.filepath.parent.mkdir(parents=True, exist_ok=True)
        self.entries = []
        
        # Create file if it doesn't exist
        if not self.filepath.exists():
            self.filepath.touch()
    
    def append_message(self, seqno: int, timestamp: int, ciphertext: str, 
                      signature: str, peer_cert_fingerprint: str):
        """
        Append a message to the transcript.
        
        Args:
            seqno: sequence number
            timestamp: unix timestamp in milliseconds
            ciphertext: base64 encoded ciphertext
            signature: base64 encoded signature
            peer_cert_fingerprint: hex fingerprint of peer's certificate
        """
        # Format: seqno | ts | ct | sig | peer-cert-fingerprint
        entry = f"{seqno}|{timestamp}|{ciphertext}|{signature}|{peer_cert_fingerprint}"
        
        # Append to file
        with open(self.filepath, 'a') as f:
            f.write(entry + '\n')
        
        # Keep in memory too
        self.entries.append(entry)
    
    def compute_transcript_hash(self) -> str:
        """
        Compute SHA-256 hash of entire transcript.
        
        Returns:
            hex string of transcript hash
        """
        # Read all lines from file
        with open(self.filepath, 'r') as f:
            lines = f.readlines()
        
        # Concatenate all lines (including newlines)
        transcript_data = ''.join(lines).encode('utf-8')
        
        # Compute SHA-256
        return hashlib.sha256(transcript_data).hexdigest()
    
    def get_sequence_range(self) -> tuple[int, int]:
        """
        Get first and last sequence numbers in transcript.
        
        Returns:
            (first_seq, last_seq) tuple, or (0, 0) if empty
        """
        if not self.entries:
            # Try to load from file
            with open(self.filepath, 'r') as f:
                lines = [line.strip() for line in f if line.strip()]
            
            if not lines:
                return 0, 0
            
            first_seq = int(lines[0].split('|')[0])
            last_seq = int(lines[-1].split('|')[0])
            return first_seq, last_seq
        
        first_seq = int(self.entries[0].split('|')[0])
        last_seq = int(self.entries[-1].split('|')[0])
        return first_seq, last_seq
    
    def verify_transcript_integrity(self, expected_hash: str) -> bool:
        """
        Verify transcript hasn't been tampered with.
        
        Args:
            expected_hash: expected SHA-256 hash
        
        Returns:
            True if hash matches, False otherwise
        """
        actual_hash = self.compute_transcript_hash()
        return actual_hash == expected_hash
    
    def export_transcript(self, output_path: str):
        """
        Export transcript to another location.
        
        Args:
            output_path: destination file path
        """
        import shutil
        shutil.copy(self.filepath, output_path)
        print(f"[+] Transcript exported to: {output_path}")
