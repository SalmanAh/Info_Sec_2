# Git Commit Guide

**Student:** Salman Ahmed (22I-0743)

## Why Meaningful Commits Matter

The assignment requires **10+ meaningful commits** showing progressive development. This demonstrates:
- Your development process
- Understanding of the system
- Incremental implementation
- Problem-solving approach

## Suggested Commit Sequence

### Commit 1: Initial Setup
```bash
git add .gitignore .env.example requirements.txt README.md
git commit -m "Initial project setup with dependencies and configuration"
```

### Commit 2: Utility Functions
```bash
git add app/common/utils.py app/common/protocol.py
git commit -m "Implement utility functions and protocol message models"
```
**What:** Base64 encoding, SHA-256, timestamps, Pydantic models  
**Why:** Foundation for all other components

### Commit 3: AES Encryption
```bash
git add app/crypto/aes.py
git commit -m "Implement AES-128 ECB encryption with PKCS#7 padding"
```
**What:** Encryption/decryption functions  
**Why:** Message confidentiality

### Commit 4: Diffie-Hellman
```bash
git add app/crypto/dh.py
git commit -m "Implement Diffie-Hellman key exchange and derivation"
```
**What:** DH keypair generation, shared secret, AES key derivation  
**Why:** Secure key agreement

### Commit 5: RSA Signatures
```bash
git add app/crypto/sign.py
git commit -m "Implement RSA signing and verification for message authenticity"
```
**What:** Sign/verify functions using RSA PKCS#1 v1.5  
**Why:** Message authenticity and integrity

### Commit 6: PKI Infrastructure
```bash
git add app/crypto/pki.py scripts/gen_ca.py scripts/gen_cert.py
git commit -m "Implement PKI: CA generation, certificate issuance, and validation"
```
**What:** Certificate generation and validation logic  
**Why:** Authentication via X.509 certificates

### Commit 7: Database Layer
```bash
git add app/storage/db.py
git commit -m "Implement MySQL user management with salted password hashing"
```
**What:** User registration, login, salted SHA-256 hashing  
**Why:** Secure credential storage

### Commit 8: Transcript Management
```bash
git add app/storage/transcript.py
git commit -m "Implement append-only transcript logging for non-repudiation"
```
**What:** Transcript logging, hash computation, verification  
**Why:** Non-repudiation evidence

### Commit 9: Server Implementation
```bash
git add app/server.py
git commit -m "Implement secure chat server with full protocol support"
```
**What:** Certificate exchange, auth, key agreement, encrypted chat  
**Why:** Server-side protocol implementation

### Commit 10: Client Implementation
```bash
git add app/client.py
git commit -m "Implement secure chat client with registration and login"
```
**What:** Client workflow, message encryption, signature generation  
**Why:** Client-side protocol implementation

### Commit 11: Testing Infrastructure
```bash
git add tests/ scripts/verify_receipt.py scripts/dump_db.py verify_setup.py
git commit -m "Add testing scripts and verification tools"
```
**What:** Test procedures, verification scripts, database dump  
**Why:** Testing and evidence collection

### Commit 12: Documentation
```bash
git add QUICKSTART.md PROJECT_STRUCTURE.md IMPLEMENTATION_SUMMARY.md
git commit -m "Add comprehensive documentation and guides"
```
**What:** Setup guides, architecture docs, implementation summary  
**Why:** Clear documentation for evaluation

### Commit 13: Setup Scripts
```bash
git add setup.sh setup.bat
git commit -m "Add automated setup scripts for Windows and Linux"
```
**What:** Automated environment setup  
**Why:** Easy reproducibility

### Additional Commits (Bug Fixes, Improvements)

As you test and find issues:

```bash
git commit -m "Fix: Correct sequence number validation in server"
git commit -m "Fix: Handle edge case in PKCS#7 padding"
git commit -m "Improve: Add better error messages for certificate validation"
git commit -m "Test: Add replay attack detection test"
git commit -m "Docs: Update README with troubleshooting section"
```

## Commit Message Best Practices

### Good Commit Messages ✅
```
"Implement AES-128 encryption with PKCS#7 padding"
"Add certificate validation with expiry checking"
"Fix replay protection sequence number bug"
"Improve error handling in DH key exchange"
```

### Bad Commit Messages ❌
```
"Update files"
"Fix bug"
"Changes"
"asdf"
"Final version"
```

## Commit Message Format

```
<type>: <short description>

[Optional longer description]
[Why this change was needed]
```

### Types:
- **Implement:** New feature/component
- **Fix:** Bug fix
- **Improve:** Enhancement to existing code
- **Test:** Adding tests
- **Docs:** Documentation changes
- **Refactor:** Code restructuring (no behavior change)

## Example Workflow

```bash
# 1. Make changes to a component
# Edit app/crypto/aes.py

# 2. Test it works
python -c "from app.crypto.aes import aes_encrypt, aes_decrypt; print('OK')"

# 3. Stage the file
git add app/crypto/aes.py

# 4. Commit with meaningful message
git commit -m "Implement AES-128 ECB encryption with PKCS#7 padding

- Add pkcs7_pad() and pkcs7_unpad() functions
- Implement aes_encrypt() and aes_decrypt()
- Use cryptography library for AES operations
- Validates 16-byte key requirement"

# 5. Push to GitHub
git push origin main
```

## Showing Progressive Development

### Strategy 1: Component-by-Component
Build one module at a time, commit each:
1. Utils → 2. Protocol → 3. AES → 4. DH → 5. RSA → 6. PKI → 7. DB → 8. Transcript → 9. Server → 10. Client

### Strategy 2: Feature-by-Feature
Build complete features, commit each:
1. Setup → 2. Crypto primitives → 3. PKI → 4. Storage → 5. Server → 6. Client → 7. Testing

### Strategy 3: Protocol Phase-by-Phase
Follow protocol phases:
1. Foundation → 2. Control plane → 3. Key agreement → 4. Data plane → 5. Non-repudiation

## What NOT to Commit

❌ **Never commit:**
- `.env` (contains secrets)
- `certs/*.pem` (private keys)
- `transcripts/*.txt` (session data)
- `__pycache__/` (Python cache)
- `.venv/` (virtual environment)
- `*.pyc` (compiled Python)

✅ **Always commit:**
- `.env.example` (template)
- `.gitignore` (security)
- Source code (`.py` files)
- Documentation (`.md` files)
- Requirements (`requirements.txt`)
- Scripts (`scripts/*.py`)

## Checking Your Commits

```bash
# View commit history
git log --oneline

# Should show 10+ commits like:
# abc1234 Add comprehensive documentation and guides
# def5678 Implement secure chat client with registration
# ghi9012 Implement secure chat server with full protocol
# ...

# Count commits
git rev-list --count HEAD

# Should be >= 10
```

## Before Final Submission

```bash
# 1. Check no secrets committed
git log --all --full-history -- "*.pem"
# Should return nothing

# 2. Verify .gitignore working
git status
# Should not show certs/, .env, transcripts/

# 3. Check commit count
git rev-list --count HEAD
# Should be >= 10

# 4. Review commit messages
git log --oneline
# Should be meaningful and descriptive

# 5. Push everything
git push origin main
```

## Common Mistakes to Avoid

### Mistake 1: One Giant Commit
❌ Don't do this:
```bash
git add .
git commit -m "Complete implementation"
```

✅ Do this instead:
```bash
# Commit each component separately
git add app/crypto/aes.py
git commit -m "Implement AES-128 encryption"

git add app/crypto/dh.py
git commit -m "Implement Diffie-Hellman key exchange"
# ... etc
```

### Mistake 2: Committing Secrets
❌ Don't commit:
- Private keys (`.pem`, `.key`)
- Environment files (`.env`)
- Database credentials

✅ Use `.gitignore` to prevent this

### Mistake 3: Vague Messages
❌ Bad:
```bash
git commit -m "Update"
git commit -m "Fix"
git commit -m "Changes"
```

✅ Good:
```bash
git commit -m "Fix sequence number validation in replay protection"
git commit -m "Add certificate expiry checking to PKI validation"
```

## Quick Reference

```bash
# Initialize repo (if not done)
git init
git remote add origin <your-fork-url>

# Stage files
git add <file>
git add .  # All files (be careful!)

# Commit
git commit -m "Message"

# Push
git push origin main

# Check status
git status

# View history
git log --oneline

# Undo last commit (keep changes)
git reset --soft HEAD~1

# Undo last commit (discard changes)
git reset --hard HEAD~1
```

## Timeline Suggestion

**Day 1:** Commits 1-6 (Foundation + Crypto)  
**Day 2:** Commits 7-10 (Storage + Server + Client)  
**Day 3:** Commits 11-13 (Testing + Docs)  
**Day 4:** Bug fixes and improvements (2-3 more commits)  
**Day 5:** Final testing and submission prep

---

**Remember:** The goal is to show your development process, not just the final result. Make commits as you build, not all at once at the end!
