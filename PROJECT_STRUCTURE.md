# SecureChat Project Structure

**Student:** Salman Ahmed (22I-0743)  
**Course:** CS-3002 Information Security, Fall 2025  
**Assignment:** #2 - Secure Client-Server Chat System

## Overview

This project implements a console-based secure chat system demonstrating:
- **Confidentiality** via AES-128 encryption
- **Integrity** via SHA-256 hashing
- **Authenticity** via RSA signatures and X.509 certificates
- **Non-Repudiation** via signed session transcripts

## Directory Structure

```
securechat-skeleton/
├── app/                          # Main application code
│   ├── client.py                 # Client implementation
│   ├── server.py                 # Server implementation
│   ├── common/                   # Shared utilities
│   │   ├── protocol.py           # Pydantic message models
│   │   └── utils.py              # Helper functions (base64, SHA-256, etc.)
│   ├── crypto/                   # Cryptographic primitives
│   │   ├── aes.py                # AES-128 ECB + PKCS#7 padding
│   │   ├── dh.py                 # Diffie-Hellman key exchange
│   │   ├── pki.py                # X.509 certificate validation
│   │   └── sign.py               # RSA signing/verification
│   └── storage/                  # Data persistence
│       ├── db.py                 # MySQL user management
│       └── transcript.py         # Append-only transcript logs
│
├── scripts/                      # Utility scripts
│   ├── gen_ca.py                 # Generate Root CA
│   ├── gen_cert.py               # Issue certificates
│   ├── dump_db.py                # Export database schema/data
│   └── verify_receipt.py         # Offline receipt verification
│
├── tests/manual/                 # Testing documentation
│   └── test_scenarios.md         # Detailed test procedures
│
├── certs/                        # PKI certificates (gitignored)
│   ├── ca_cert.pem               # Root CA certificate
│   ├── ca_key.pem                # Root CA private key
│   ├── server_cert.pem           # Server certificate
│   ├── server_key.pem            # Server private key
│   ├── client_cert.pem           # Client certificate
│   └── client_key.pem            # Client private key
│
├── transcripts/                  # Session logs (gitignored)
│   ├── client_*.txt              # Client-side transcripts
│   └── server_*.txt              # Server-side transcripts
│
├── setup.sh                      # Linux/Mac setup script
├── setup.bat                     # Windows setup script
├── verify_setup.py               # Setup verification script
├── .env.example                  # Environment configuration template
├── .env                          # Actual configuration (gitignored)
├── requirements.txt              # Python dependencies
└── README.md                     # Main documentation
```

## Protocol Flow

### Phase 1: Control Plane (Authentication)

1. **Certificate Exchange**
   - Client sends `hello` with certificate
   - Server validates client certificate against CA
   - Server sends `server_hello` with its certificate
   - Client validates server certificate

2. **Temporary DH for Credentials**
   - Client initiates DH exchange
   - Both derive temporary AES key
   - Used to encrypt registration/login data

3. **Registration/Login**
   - Client sends encrypted credentials
   - Server stores salted SHA-256 password hash
   - Or verifies against stored hash for login

### Phase 2: Key Agreement

1. **Session DH Exchange**
   - After successful authentication
   - New DH exchange for session key
   - Derives AES-128 key: `K = Trunc16(SHA256(Ks))`

### Phase 3: Data Plane (Encrypted Chat)

1. **Message Sending**
   - Plaintext → PKCS#7 padding → AES-128 encryption
   - Compute: `h = SHA256(seqno || ts || ct)`
   - Sign: `sig = RSA_SIGN(h)`
   - Send: `{seqno, ts, ct, sig}`

2. **Message Receiving**
   - Verify sequence number (replay protection)
   - Verify RSA signature
   - Decrypt ciphertext
   - Log to transcript

### Phase 4: Non-Repudiation

1. **Session End**
   - Compute: `TranscriptHash = SHA256(all transcript lines)`
   - Sign: `sig = RSA_SIGN(TranscriptHash)`
   - Exchange session receipts

2. **Offline Verification**
   - Recompute transcript hash
   - Verify RSA signature
   - Proves authenticity and completeness

## Key Components

### Cryptographic Primitives

| Component | Implementation | Purpose |
|-----------|---------------|---------|
| AES-128 | `cryptography` library | Message confidentiality |
| RSA-2048 | `cryptography` library | Digital signatures |
| DH-2048 | RFC 3526 Group 14 | Key agreement |
| SHA-256 | `hashlib` | Integrity checking |
| X.509 | `cryptography` library | Certificate management |

### Message Types

| Type | Direction | Purpose |
|------|-----------|---------|
| `hello` | Client → Server | Certificate exchange |
| `server_hello` | Server → Client | Certificate response |
| `dh_client` | Client → Server | DH public key |
| `dh_server` | Server → Client | DH public key response |
| `register` | Client → Server | User registration |
| `login` | Client → Server | User authentication |
| `msg` | Bidirectional | Encrypted chat message |
| `receipt` | Bidirectional | Session proof |
| `response` | Server → Client | Status/error messages |

### Database Schema

```sql
CREATE TABLE users (
    id INT AUTO_INCREMENT PRIMARY KEY,
    email VARCHAR(255) UNIQUE NOT NULL,
    username VARCHAR(255) UNIQUE NOT NULL,
    salt VARBINARY(16) NOT NULL,
    pwd_hash CHAR(64) NOT NULL,
    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
);
```

**Security Features:**
- Each user has unique 16-byte random salt
- Password stored as: `SHA256(salt || password)`
- No plaintext passwords ever stored
- Constant-time comparison for login verification

### Transcript Format

Each line in transcript file:
```
seqno|timestamp|ciphertext|signature|peer_cert_fingerprint
```

Example:
```
1|1700000000000|YWJjZGVm...|ZGVmZ2hp...|a1b2c3d4...
2|1700000001000|Z2hpamts...|amtsbW5v...|a1b2c3d4...
```

## Security Properties

### Confidentiality
- All messages encrypted with AES-128
- Session keys derived via DH (never transmitted)
- Credentials encrypted during transit

### Integrity
- SHA-256 hash over `seqno || timestamp || ciphertext`
- Any bit flip invalidates signature
- Detected and rejected with `SIG_FAIL`

### Authenticity
- RSA signatures using private keys
- Verified using X.509 certificates
- Mutual authentication via certificate exchange

### Non-Repudiation
- Append-only transcripts
- Signed session receipts
- Offline verifiable
- Cannot deny participation

### Replay Protection
- Strictly increasing sequence numbers
- Timestamp validation
- Rejected with `REPLAY` error

## Testing Checklist

- [ ] Normal operation (register, login, chat)
- [ ] Invalid certificate rejection (`BAD_CERT`)
- [ ] Message tampering detection (`SIG_FAIL`)
- [ ] Replay attack detection (`REPLAY`)
- [ ] Wireshark capture (encrypted traffic)
- [ ] Database security (salted hashes)
- [ ] Non-repudiation verification
- [ ] Certificate inspection

## Dependencies

```
cryptography==41.0.7    # AES, RSA, X.509, DH
PyMySQL==1.1.0          # MySQL database
python-dotenv==1.0.0    # Environment configuration
pydantic==2.5.0         # Message validation
rich==13.7.0            # Pretty console output (optional)
```

## Environment Variables

```bash
# Database
DB_HOST=localhost
DB_PORT=3306
DB_USER=scuser
DB_PASSWORD=scpass
DB_NAME=securechat

# Server
SERVER_HOST=localhost
SERVER_PORT=9999

# Certificates
CA_CERT_PATH=certs/ca_cert.pem
SERVER_CERT_PATH=certs/server_cert.pem
SERVER_KEY_PATH=certs/server_key.pem
CLIENT_CERT_PATH=certs/client_cert.pem
CLIENT_KEY_PATH=certs/client_key.pem
```

## Common Issues & Solutions

### Issue: Certificate validation fails
**Solution:** Ensure certificates are signed by the same CA. Regenerate if needed.

### Issue: Database connection error
**Solution:** Check MySQL is running and credentials in `.env` are correct.

### Issue: Module import errors
**Solution:** Activate virtual environment and reinstall dependencies.

### Issue: Port already in use
**Solution:** Change `SERVER_PORT` in `.env` or kill existing process.

## Submission Checklist

- [ ] GitHub repository with 10+ meaningful commits
- [ ] All code files implemented and tested
- [ ] Database dump with schema and sample data
- [ ] README.md with setup and usage instructions
- [ ] Test report with screenshots and evidence
- [ ] Wireshark PCAP files
- [ ] Transcript and receipt examples
- [ ] No secrets committed (check `.gitignore`)

## References

- Assignment specification document
- SEED Security Lab - PKI
- RFC 3526 - Diffie-Hellman parameters
- Python `cryptography` library documentation
- X.509 certificate standards
