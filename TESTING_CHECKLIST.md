# Testing Checklist

**Student:** Salman Ahmed (22I-0743)  
**Assignment:** #2 - Secure Client-Server Chat System

Use this checklist to track your testing progress and ensure you have all required evidence.

## Pre-Testing Setup

- [ ] Virtual environment activated
- [ ] Dependencies installed (`pip install -r requirements.txt`)
- [ ] MySQL running (Docker or local)
- [ ] Database initialized (`python -m app.storage.db --init`)
- [ ] CA certificate generated
- [ ] Server certificate generated
- [ ] Client certificate generated
- [ ] Setup verified (`python verify_setup.py`)

## Test 1: Normal Operation ✅

**Objective:** Verify system works correctly under normal conditions

### Steps
- [ ] Start server in Terminal 1
- [ ] Start client in Terminal 2
- [ ] Register new user
- [ ] Verify registration success message
- [ ] Close client and restart
- [ ] Login with registered credentials
- [ ] Send 5-10 chat messages
- [ ] Type "exit" to end session
- [ ] Verify session receipt generated

### Evidence to Collect
- [ ] Screenshot: Server startup
- [ ] Screenshot: Client registration
- [ ] Screenshot: Client login
- [ ] Screenshot: Chat session
- [ ] Screenshot: Session receipt
- [ ] File: Transcript from `transcripts/` directory

### Expected Results
- [ ] ✓ Certificates validated successfully
- [ ] ✓ Registration successful
- [ ] ✓ Login successful
- [ ] ✓ Messages encrypted and sent
- [ ] ✓ Session receipt with valid signature
- [ ] ✓ Transcript files created

---

## Test 2: Wireshark Traffic Analysis 🔍

**Objective:** Verify all sensitive data is encrypted

### Steps
- [ ] Start Wireshark
- [ ] Select loopback interface (127.0.0.1)
- [ ] Start capture
- [ ] Apply filter: `tcp.port == 9999`
- [ ] Run complete chat session (register/login/chat)
- [ ] Stop capture
- [ ] Save as `.pcap` file

### Analysis
- [ ] Search for "password" in packet data
- [ ] Search for plaintext message content
- [ ] Verify only base64/encrypted data visible
- [ ] Check JSON structure shows `ct` and `sig` fields

### Evidence to Collect
- [ ] File: `normal_traffic.pcap`
- [ ] Screenshot: Wireshark showing encrypted payloads
- [ ] Screenshot: No plaintext passwords visible
- [ ] Screenshot: JSON message structure

### Expected Results
- [ ] ✓ No plaintext passwords visible
- [ ] ✓ No plaintext messages visible
- [ ] ✓ Only encrypted ciphertext in payloads
- [ ] ✓ Certificates visible (expected - they're public)

---

## Test 3: Invalid Certificate Rejection 🚫

**Objective:** Verify invalid certificates are rejected

### Test 3a: Self-Signed Certificate

#### Steps
- [ ] Generate self-signed cert:
  ```bash
  openssl req -x509 -newkey rsa:2048 -keyout fake_key.pem -out fake_cert.pem -days 365 -nodes -subj "/CN=fake.local"
  ```
- [ ] Backup original: `copy certs\client_cert.pem certs\client_cert.pem.bak`
- [ ] Replace: `copy fake_cert.pem certs\client_cert.pem`
- [ ] Try to connect with client
- [ ] Observe error message
- [ ] Restore original: `copy certs\client_cert.pem.bak certs\client_cert.pem`

#### Evidence to Collect
- [ ] Screenshot: `BAD_CERT` error on server
- [ ] Screenshot: Connection rejection on client
- [ ] Server log showing validation failure

#### Expected Results
- [ ] ✗ Server rejects connection
- [ ] ✓ Error message: "BAD_CERT: Invalid signature"
- [ ] ✓ Client cannot proceed

### Test 3b: Expired Certificate

#### Steps
- [ ] Generate expired cert (modify `gen_cert.py` to use past dates)
- [ ] Or wait for cert to expire (not practical)
- [ ] Or manually test expiry checking logic

#### Evidence to Collect
- [ ] Screenshot: Expiry error message
- [ ] Code showing expiry validation

#### Expected Results
- [ ] ✗ Certificate validation fails
- [ ] ✓ Error: "Certificate expired"

---

## Test 4: Message Tampering Detection 🔨

**Objective:** Verify tampered messages are detected

### Steps
- [ ] Modify `app/client.py` temporarily:
  ```python
  # After line: ciphertext = aes_encrypt(...)
  # Add:
  ct_bytes = bytearray(ciphertext)
  ct_bytes[0] ^= 0x01  # Flip first bit
  ciphertext = bytes(ct_bytes)
  ```
- [ ] Start server
- [ ] Start modified client
- [ ] Complete login
- [ ] Send a message
- [ ] Observe server response
- [ ] Restore original `client.py`

### Evidence to Collect
- [ ] Screenshot: `SIG_FAIL` error on client
- [ ] Screenshot: Server log showing signature verification failure
- [ ] Code snippet showing tampering

### Expected Results
- [ ] ✗ Server detects signature mismatch
- [ ] ✓ Server responds with `SIG_FAIL`
- [ ] ✓ Message rejected, not displayed
- [ ] ✓ Error logged

---

## Test 5: Replay Attack Detection 🔁

**Objective:** Verify replayed messages are detected

### Steps
- [ ] Modify `app/client.py` temporarily:
  ```python
  # Comment out line:
  # self.seqno += 1
  ```
- [ ] Start server
- [ ] Start modified client
- [ ] Complete login
- [ ] Send first message (seqno=1)
- [ ] Send second message (also seqno=1)
- [ ] Observe server response
- [ ] Restore original `client.py`

### Evidence to Collect
- [ ] Screenshot: `REPLAY` error on client
- [ ] Screenshot: Server log showing sequence mismatch
- [ ] Code snippet showing replay test

### Expected Results
- [ ] ✗ Server detects sequence number mismatch
- [ ] ✓ Server responds with `REPLAY`
- [ ] ✓ Second message rejected
- [ ] ✓ Expected seqno logged

---

## Test 6: Database Security 🔐

**Objective:** Verify passwords stored securely

### Steps
- [ ] Register user with password "TestPassword123"
- [ ] Connect to MySQL:
  ```bash
  docker exec -it securechat-db mysql -u scuser -pscpass securechat
  ```
- [ ] Query users:
  ```sql
  SELECT email, username, HEX(salt), pwd_hash FROM users;
  ```
- [ ] Verify no plaintext passwords
- [ ] Register another user with same password
- [ ] Verify different hash (different salt)

### Evidence to Collect
- [ ] Screenshot: MySQL query results
- [ ] Screenshot: Different hashes for same password
- [ ] File: `database_dump.sql` (run `python scripts/dump_db.py`)

### Expected Results
- [ ] ✓ No plaintext passwords
- [ ] ✓ Each user has unique 16-byte salt
- [ ] ✓ pwd_hash is 64-char hex (SHA-256)
- [ ] ✓ Same password → different hash (different salt)

---

## Test 7: Certificate Inspection 📜

**Objective:** Document certificate properties

### Steps
- [ ] Inspect CA certificate:
  ```bash
  openssl x509 -in certs/ca_cert.pem -text -noout
  ```
- [ ] Inspect server certificate:
  ```bash
  openssl x509 -in certs/server_cert.pem -text -noout
  ```
- [ ] Verify signature chain:
  ```bash
  openssl verify -CAfile certs/ca_cert.pem certs/server_cert.pem
  ```
- [ ] Check client certificate similarly

### Evidence to Collect
- [ ] File: `ca_cert_inspection.txt` (save output)
- [ ] File: `server_cert_inspection.txt`
- [ ] Screenshot: Signature verification success

### Expected Results
- [ ] ✓ CA is self-signed (Issuer = Subject)
- [ ] ✓ Server cert signed by CA
- [ ] ✓ Validity periods correct
- [ ] ✓ Subject Alternative Names present
- [ ] ✓ Signature verification succeeds

---

## Test 8: Non-Repudiation Verification ✍️

**Objective:** Verify session receipts offline

### Steps
- [ ] Complete a chat session
- [ ] Note transcript hash from receipt
- [ ] Locate transcript file in `transcripts/`
- [ ] Save receipt JSON to file
- [ ] Run verification:
  ```bash
  python scripts/verify_receipt.py transcripts/client_XXX.txt receipt.json certs/server_cert.pem
  ```
- [ ] Verify success
- [ ] Modify transcript file (change one character)
- [ ] Run verification again
- [ ] Verify failure

### Evidence to Collect
- [ ] File: Transcript file
- [ ] File: Receipt JSON
- [ ] Screenshot: Successful verification
- [ ] Screenshot: Failed verification after tampering

### Expected Results
- [ ] ✓ Original transcript verifies successfully
- [ ] ✓ Transcript hash matches receipt
- [ ] ✓ Signature verification succeeds
- [ ] ✗ Modified transcript fails verification
- [ ] ✓ Hash mismatch detected

---

## Additional Tests (Bonus)

### Test 9: Multiple Users
- [ ] Register 3 different users
- [ ] Login with each
- [ ] Verify separate sessions
- [ ] Check database has all 3 users

### Test 10: Long Messages
- [ ] Send message > 1000 characters
- [ ] Verify encryption/decryption works
- [ ] Check padding handled correctly

### Test 11: Special Characters
- [ ] Send message with emojis: "Hello 🔒🔐"
- [ ] Send message with quotes: 'Test "quotes"'
- [ ] Verify proper encoding/decoding

---

## Evidence Collection Summary

### Screenshots Needed (Minimum)
- [ ] 1. Server startup
- [ ] 2. Client registration
- [ ] 3. Client login
- [ ] 4. Chat session
- [ ] 5. Session receipt
- [ ] 6. Wireshark encrypted traffic
- [ ] 7. BAD_CERT error
- [ ] 8. SIG_FAIL error
- [ ] 9. REPLAY error
- [ ] 10. Database query results
- [ ] 11. Certificate inspection
- [ ] 12. Non-repudiation verification

### Files Needed
- [ ] `normal_traffic.pcap` - Wireshark capture
- [ ] `database_dump.sql` - Database export
- [ ] Sample transcript files
- [ ] Receipt JSON files
- [ ] Certificate inspection outputs
- [ ] Test logs

---

## Test Report Sections

Your test report should include:

### 1. Introduction
- [ ] Assignment overview
- [ ] Testing objectives
- [ ] Test environment details

### 2. Test Procedures
- [ ] Detailed steps for each test
- [ ] Commands used
- [ ] Configuration details

### 3. Test Results
- [ ] Each test with pass/fail
- [ ] Screenshots as evidence
- [ ] Observations and findings

### 4. Security Analysis
- [ ] How CIANR is achieved
- [ ] Threat model coverage
- [ ] Security properties demonstrated

### 5. Wireshark Analysis
- [ ] Traffic patterns
- [ ] Encryption verification
- [ ] Protocol flow

### 6. Non-Repudiation
- [ ] Transcript structure
- [ ] Receipt verification
- [ ] Offline validation

### 7. Conclusion
- [ ] Summary of findings
- [ ] Security assessment
- [ ] Lessons learned

---

## Final Checklist

### Before Submission
- [ ] All tests completed
- [ ] All evidence collected
- [ ] Screenshots organized
- [ ] Files saved and named properly
- [ ] Test report written
- [ ] Main report written
- [ ] Database dumped
- [ ] Repository cleaned (no secrets)
- [ ] 10+ meaningful commits
- [ ] README updated
- [ ] Everything zipped for submission

### Submission Package Contents
- [ ] GitHub repository ZIP
- [ ] `database_dump.sql`
- [ ] `22I-0743-SalmanAhmed-Report-A02.docx`
- [ ] `22I-0743-SalmanAhmed-TestReport-A02.docx`
- [ ] Evidence folder with:
  - [ ] Screenshots
  - [ ] PCAP files
  - [ ] Transcript samples
  - [ ] Certificate inspections

---

## Time Tracking

| Test | Estimated Time | Actual Time | Status |
|------|---------------|-------------|--------|
| Test 1: Normal Operation | 30 min | | ⬜ |
| Test 2: Wireshark | 30 min | | ⬜ |
| Test 3: Invalid Certs | 20 min | | ⬜ |
| Test 4: Tampering | 20 min | | ⬜ |
| Test 5: Replay | 20 min | | ⬜ |
| Test 6: Database | 15 min | | ⬜ |
| Test 7: Certificates | 15 min | | ⬜ |
| Test 8: Non-Repudiation | 30 min | | ⬜ |
| Evidence Organization | 30 min | | ⬜ |
| **Total** | **3.5 hours** | | |

---

**Good luck with your testing!** 🚀

Remember: Thorough testing and clear documentation are just as important as the implementation itself.
