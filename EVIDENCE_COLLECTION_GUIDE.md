# Evidence Collection Guide for Assignment #2

**Student:** Salman Ahmed (22I-0743)  
**Assignment:** Secure Client-Server Chat System  
**Course:** CS-3002 Information Security, Fall 2025

---

## 📸 Screenshot Checklist

This guide tells you EXACTLY when and what to capture for your submission.

---

## Part 1: Setup Evidence (5 screenshots)

### Screenshot 1: Environment Setup
**When:** After running `python verify_setup.py`  
**What to capture:** Full terminal output showing all green checkmarks  
**File name:** `01_setup_verification.png`  
**Purpose:** Proves your environment is correctly configured

### Screenshot 2: Certificate Generation - CA
**When:** After running `python scripts/gen_ca.py --name "FAST-NU Root CA"`  
**What to capture:** Terminal output showing CA creation success  
**File name:** `02_ca_generation.png`  
**Purpose:** Shows you created your own root CA

### Screenshot 3: Certificate Inspection
**When:** After running certificate inspection command  
**Command:**
```bash
openssl x509 -in certs/ca_cert.pem -text -noout
```
**What to capture:** Output showing Subject, Issuer (self-signed), validity dates  
**File name:** `03_ca_inspection.png`  
**Purpose:** Proves CA is self-signed and valid

### Screenshot 4: Server Certificate Verification
**Command:**
```bash
openssl verify -CAfile certs/ca_cert.pem certs/server_cert.pem
```
**What to capture:** Output showing "OK" verification  
**File name:** `04_cert_chain_verification.png`  
**Purpose:** Proves certificate chain is valid

### Screenshot 5: Database Initialization
**When:** After running `python -m app.storage.db --init`  
**What to capture:** Success message  
**File name:** `05_database_init.png`  
**Purpose:** Shows database is ready

---

## Part 2: Normal Operation (6 screenshots)

### Screenshot 6: Server Startup
**When:** Start server with `python -m app.server`  
**What to capture:** Server listening message with host:port  
**File name:** `06_server_startup.png`  
**Purpose:** Shows server is running

### Screenshot 7: Client Registration
**When:** Client connects and chooses option 1 (Register)  
**What to capture:** 
- Certificate validation messages
- Registration form input
- Success message
**File name:** `07_client_registration.png`  
**Purpose:** Shows secure registration flow

### Screenshot 8: Server Receives Registration
**When:** Same time as Screenshot 7  
**What to capture:** Server terminal showing:
- Client certificate validated
- Registration successful message
**File name:** `08_server_registration.png`  
**Purpose:** Shows server-side processing

### Screenshot 9: Client Login
**When:** Restart client and choose option 2 (Login)  
**What to capture:**
- Login form
- Success message
- "Session key established" message
**File name:** `09_client_login.png`  
**Purpose:** Shows authentication works

### Screenshot 10: Chat Session
**When:** During active chat  
**What to capture:**
- Multiple messages sent and received
- Sequence numbers visible
- Clean message flow
**File name:** `10_chat_session.png`  
**Purpose:** Shows encrypted messaging works

### Screenshot 11: Session Receipt
**When:** After typing "exit" in client  
**What to capture:**
- Receipt received message
- Transcript hash shown
- Signature valid message
**File name:** `11_session_receipt.png`  
**Purpose:** Shows non-repudiation mechanism

---

## Part 3: Wireshark Evidence (4 screenshots)

### Screenshot 12: Wireshark Setup
**When:** Before starting capture  
**What to capture:** Wireshark with filter `tcp.port == 9999` applied  
**File name:** `12_wireshark_filter.png`  
**Purpose:** Shows your capture setup

### Screenshot 13: Encrypted Traffic
**When:** During chat session  
**What to capture:** 
- Packet list showing TCP traffic
- Packet details showing JSON with "ct" and "sig" fields
- NO plaintext messages visible
**File name:** `13_encrypted_traffic.png`  
**Purpose:** CRITICAL - Proves confidentiality

### Screenshot 14: Certificate Exchange
**When:** During initial handshake  
**What to capture:**
- Packet containing "hello" message
- Certificate data visible (this is OK - certs are public)
**File name:** `14_certificate_exchange.png`  
**Purpose:** Shows mutual authentication

### Screenshot 15: No Plaintext Passwords
**When:** During registration/login  
**What to capture:**
- Search for "password" in packet bytes (Ctrl+F in Wireshark)
- Result: "String not found" or only encrypted data
**File name:** `15_no_plaintext_passwords.png`  
**Purpose:** CRITICAL - Proves credential protection

**SAVE PCAP FILE:** `normal_traffic.pcap`

---

## Part 4: Security Tests (8 screenshots)

### Test 1: Invalid Certificate Rejection

#### Screenshot 16: Generate Fake Certificate
**Command:**
```bash
openssl req -x509 -newkey rsa:2048 -keyout fake_key.pem -out fake_cert.pem -days 365 -nodes -subj "/CN=fake.local"
```
**What to capture:** Command execution  
**File name:** `16_fake_cert_generation.png`

#### Screenshot 17: Server Rejects Invalid Cert
**When:** After replacing client cert with fake cert and trying to connect  
**What to capture:** Server terminal showing "BAD_CERT" error  
**File name:** `17_invalid_cert_rejected.png`  
**Purpose:** CRITICAL - Proves authentication enforcement

### Test 2: Message Tampering Detection

#### Screenshot 18: Tamper Code
**What to capture:** Modified client.py showing bit flip code:
```python
# After encryption
ct_bytes = bytearray(ciphertext)
ct_bytes[0] ^= 0x01  # Flip first bit
ciphertext = bytes(ct_bytes)
```
**File name:** `18_tamper_code.png`

#### Screenshot 19: Signature Verification Failure
**When:** Server receives tampered message  
**What to capture:** 
- Server log showing "SIG_FAIL" or signature verification error
- Client receiving error response
**File name:** `19_tamper_detected.png`  
**Purpose:** CRITICAL - Proves integrity protection

### Test 3: Replay Attack Detection

#### Screenshot 20: Replay Code
**What to capture:** Modified client.py with commented out seqno increment:
```python
# self.seqno += 1  # COMMENTED FOR REPLAY TEST
```
**File name:** `20_replay_code.png`

#### Screenshot 21: Replay Rejected
**When:** Sending second message with same seqno  
**What to capture:**
- Server detecting sequence number mismatch
- "REPLAY" error message
**File name:** `21_replay_detected.png`  
**Purpose:** CRITICAL - Proves freshness protection

### Test 4: Database Security

#### Screenshot 22: Database Query
**Command:**
```bash
docker exec -it securechat-db mysql -u scuser -pscpass securechat -e "SELECT email, username, HEX(salt), pwd_hash FROM users;"
```
**What to capture:**
- Table showing users
- Salt values (different for each user)
- Password hashes (64 hex chars)
- NO plaintext passwords
**File name:** `22_database_security.png`  
**Purpose:** CRITICAL - Proves secure storage

#### Screenshot 23: Different Salts Same Password
**When:** After registering 2 users with same password  
**What to capture:** Query showing different hashes for same password  
**File name:** `23_salt_uniqueness.png`  
**Purpose:** Proves proper salting

---

## Part 5: Non-Repudiation (3 screenshots)

### Screenshot 24: Transcript File
**What to capture:** Content of transcript file from `transcripts/` folder  
**File name:** `24_transcript_content.png`  
**Purpose:** Shows append-only log structure

### Screenshot 25: Receipt Verification Success
**Command:**
```bash
python scripts/verify_receipt.py transcripts/client_XXX.txt receipt.json certs/server_cert.pem
```
**What to capture:** Verification success message  
**File name:** `25_receipt_verification_success.png`  
**Purpose:** Proves non-repudiation works

### Screenshot 26: Tampered Transcript Detection
**When:** After modifying one character in transcript and re-verifying  
**What to capture:** Verification failure with hash mismatch  
**File name:** `26_tampered_transcript_detected.png`  
**Purpose:** CRITICAL - Proves transcript integrity

---

## Part 6: Additional Evidence (3 screenshots)

### Screenshot 27: Multiple Users
**What to capture:** Database query showing 3+ registered users  
**File name:** `27_multiple_users.png`  
**Purpose:** Shows system handles multiple users

### Screenshot 28: Long Message
**What to capture:** Chat with message > 500 characters successfully sent  
**File name:** `28_long_message.png`  
**Purpose:** Shows padding works correctly

### Screenshot 29: Special Characters
**What to capture:** Messages with emojis, quotes, special chars  
**File name:** `29_special_characters.png`  
**Purpose:** Shows proper encoding

---

## Files to Save (Not Screenshots)

### 1. Wireshark Capture
**File:** `normal_traffic.pcap`  
**How:** Wireshark → File → Save As

### 2. Database Dump
**Command:**
```bash
python scripts/dump_db.py
```
**File:** `database_dump.sql`

### 3. Sample Transcript
**Location:** `transcripts/client_*.txt`  
**Copy:** At least 2 transcript files (client and server)

### 4. Sample Receipt
**Save:** Receipt JSON from session end  
**File:** `sample_receipt.json`

### 5. Certificate Inspection Outputs
**Commands:**
```bash
openssl x509 -in certs/ca_cert.pem -text -noout > ca_inspection.txt
openssl x509 -in certs/server_cert.pem -text -noout > server_inspection.txt
openssl x509 -in certs/client_cert.pem -text -noout > client_inspection.txt
```

---

## Screenshot Organization

Create folder structure:
```
evidence/
├── 01_setup/
│   ├── 01_setup_verification.png
│   ├── 02_ca_generation.png
│   ├── 03_ca_inspection.png
│   ├── 04_cert_chain_verification.png
│   └── 05_database_init.png
├── 02_normal_operation/
│   ├── 06_server_startup.png
│   ├── 07_client_registration.png
│   ├── 08_server_registration.png
│   ├── 09_client_login.png
│   ├── 10_chat_session.png
│   └── 11_session_receipt.png
├── 03_wireshark/
│   ├── 12_wireshark_filter.png
│   ├── 13_encrypted_traffic.png
│   ├── 14_certificate_exchange.png
│   ├── 15_no_plaintext_passwords.png
│   └── normal_traffic.pcap
├── 04_security_tests/
│   ├── 16_fake_cert_generation.png
│   ├── 17_invalid_cert_rejected.png
│   ├── 18_tamper_code.png
│   ├── 19_tamper_detected.png
│   ├── 20_replay_code.png
│   ├── 21_replay_detected.png
│   ├── 22_database_security.png
│   └── 23_salt_uniqueness.png
├── 05_non_repudiation/
│   ├── 24_transcript_content.png
│   ├── 25_receipt_verification_success.png
│   └── 26_tampered_transcript_detected.png
└── 06_additional/
    ├── 27_multiple_users.png
    ├── 28_long_message.png
    └── 29_special_characters.png
```

---

## Quick Screenshot Tips

### Windows Screenshot Tools:
- **Snipping Tool:** Win + Shift + S (recommended)
- **Full screen:** PrtScn
- **Active window:** Alt + PrtScn

### What Makes a Good Screenshot:
✅ Clear, readable text  
✅ Full terminal output visible  
✅ Timestamp visible (if relevant)  
✅ No sensitive info (real passwords, personal data)  
✅ Proper window title showing what's running  

### What to Avoid:
❌ Blurry or small text  
❌ Cut-off important information  
❌ Multiple unrelated windows  
❌ Desktop clutter  

---

## Testing Order (Recommended)

1. **Day 1:** Setup + Normal Operation (Screenshots 1-11)
2. **Day 2:** Wireshark + Security Tests (Screenshots 12-23)
3. **Day 3:** Non-Repudiation + Additional (Screenshots 24-29)
4. **Day 4:** Organize evidence + Start reports
5. **Day 5:** Finish reports + Prepare submission

---

## Critical Screenshots for Grading

These screenshots directly map to grading rubric:

| Rubric Item | Critical Screenshots |
|-------------|---------------------|
| PKI Setup (20%) | 2, 3, 4, 17 |
| Registration/Login (20%) | 7, 8, 9, 15, 22 |
| Encrypted Chat (20%) | 10, 13, 28 |
| Integrity/Auth/NR (10%) | 19, 21, 25, 26 |
| Testing Evidence (10%) | 13, 17, 19, 21, 22, 26 |

---

## Next Steps

1. ✅ Setup complete
2. ⏳ Run Test 1: Normal Operation
3. ⏳ Capture Screenshots 6-11
4. ⏳ Install Wireshark
5. ⏳ Continue with remaining tests

**Start with:** Open 2 terminals and run normal operation test!
