# Manual Test Scenarios

## Test 1: Normal Operation (Baseline)

**Objective:** Verify that the system works correctly under normal conditions.

**Steps:**
1. Start server: `python -m app.server`
2. Start client: `python -m app.client`
3. Register a new user
4. Login with the registered user
5. Send several messages
6. Type "exit" to end session

**Expected Results:**
- ✓ Certificates validated successfully
- ✓ Registration successful
- ✓ Login successful
- ✓ Messages sent and received
- ✓ Session receipt generated
- ✓ Transcript files created in `transcripts/` directory

**Evidence:**
- Screenshot of successful chat session
- Wireshark capture showing encrypted traffic (no plaintext visible)

---

## Test 2: Invalid Certificate Rejection

**Objective:** Verify that invalid/self-signed/expired certificates are rejected.

### Test 2a: Self-Signed Certificate

**Steps:**
1. Create a self-signed certificate (not signed by CA):
   ```bash
   openssl req -x509 -newkey rsa:2048 -keyout fake_key.pem -out fake_cert.pem -days 365 -nodes
   ```
2. Replace `certs/client_cert.pem` with `fake_cert.pem`
3. Try to connect with client

**Expected Results:**
- ✗ Server rejects connection with `BAD_CERT` error
- ✓ Error message logged on both sides

### Test 2b: Expired Certificate

**Steps:**
1. Generate a certificate with past expiry date
2. Try to connect with client

**Expected Results:**
- ✗ Certificate validation fails
- ✓ Error: "Certificate expired"

---

## Test 3: Message Tampering Detection

**Objective:** Verify that tampered messages are detected via signature verification.

**Setup:**
You'll need to modify the client code temporarily to flip a bit in the ciphertext.

**Steps:**
1. In `app/client.py`, after encrypting message, add:
   ```python
   # Tamper with ciphertext (flip a bit)
   ct_bytes = bytearray(ciphertext)
   ct_bytes[0] ^= 0x01  # Flip first bit
   ciphertext = bytes(ct_bytes)
   ```
2. Send a message
3. Observe server response

**Expected Results:**
- ✗ Server detects signature mismatch
- ✓ Server responds with `SIG_FAIL`
- ✓ Message rejected, not displayed

**Evidence:**
- Screenshot showing `SIG_FAIL` error
- Server logs showing signature verification failure

---

## Test 4: Replay Attack Detection

**Objective:** Verify that replayed messages are detected via sequence numbers.

**Setup:**
You'll need to capture and resend a message.

**Steps:**
1. Send a message normally (seqno=1)
2. Capture the JSON message
3. Send the same message again (without incrementing seqno)
4. Observe server response

**Alternative (simpler):**
1. In `app/client.py`, comment out the line `self.seqno += 1`
2. Send two messages
3. Second message will have same seqno as first

**Expected Results:**
- ✗ Server detects sequence number mismatch
- ✓ Server responds with `REPLAY` error
- ✓ Message rejected

**Evidence:**
- Screenshot showing `REPLAY` error
- Server logs showing sequence number mismatch

---

## Test 5: Wireshark Traffic Analysis

**Objective:** Verify that all sensitive data is encrypted on the wire.

**Steps:**
1. Start Wireshark and begin capture on loopback interface
2. Filter: `tcp.port == 9999`
3. Run a complete chat session (register/login/chat)
4. Stop capture
5. Analyze packets

**Expected Results:**
- ✓ No plaintext passwords visible
- ✓ No plaintext messages visible
- ✓ Only base64-encoded ciphertext in JSON payloads
- ✓ Certificates visible (expected - they're public)

**Display Filters to Use:**
```
tcp.port == 9999
tcp.port == 9999 && frame contains "password"
tcp.port == 9999 && frame contains "Hello"
```

**Evidence:**
- PCAP file saved
- Screenshots showing:
  - Encrypted message payloads
  - No plaintext credentials
  - JSON structure with `ct` (ciphertext) and `sig` (signature) fields

---

## Test 6: Non-Repudiation Verification

**Objective:** Verify that session receipts can be validated offline.

**Steps:**
1. Complete a chat session
2. Note the transcript hash from session receipt
3. Locate transcript file in `transcripts/` directory
4. Manually verify:
   ```python
   from app.storage.transcript import TranscriptManager
   from app.crypto.sign import verify_signature
   from app.common.utils import b64d
   
   # Load transcript
   tm = TranscriptManager("transcripts/client_XXXXX.txt")
   
   # Compute hash
   actual_hash = tm.compute_transcript_hash()
   print(f"Computed hash: {actual_hash}")
   
   # Compare with receipt hash
   # Verify signature using server's certificate
   ```

**Expected Results:**
- ✓ Transcript hash matches receipt
- ✓ Signature verification succeeds
- ✓ Any modification to transcript invalidates hash

**Evidence:**
- Transcript file contents
- Receipt JSON
- Verification script output

---

## Test 7: Database Security

**Objective:** Verify that passwords are stored securely.

**Steps:**
1. Register a user with password "TestPassword123"
2. Connect to MySQL:
   ```bash
   docker exec -it securechat-db mysql -u scuser -pscpass securechat
   ```
3. Query users table:
   ```sql
   SELECT email, username, HEX(salt), pwd_hash FROM users;
   ```

**Expected Results:**
- ✓ Password NOT stored in plaintext
- ✓ Each user has unique random salt (16 bytes)
- ✓ pwd_hash is 64-character hex string (SHA-256)
- ✓ Same password with different salt produces different hash

**Evidence:**
- Screenshot of database query results
- SQL dump showing schema and sample data

---

## Test 8: Certificate Inspection

**Objective:** Document certificate properties.

**Steps:**
1. Inspect CA certificate:
   ```bash
   openssl x509 -in certs/ca_cert.pem -text -noout
   ```
2. Inspect server certificate:
   ```bash
   openssl x509 -in certs/server_cert.pem -text -noout
   ```
3. Verify signature chain:
   ```bash
   openssl verify -CAfile certs/ca_cert.pem certs/server_cert.pem
   ```

**Expected Results:**
- ✓ CA certificate is self-signed
- ✓ Server/client certificates signed by CA
- ✓ Validity periods correct
- ✓ Subject Alternative Names present
- ✓ Signature verification succeeds

**Evidence:**
- Output of openssl commands
- Certificate details in report

---

## Summary Checklist

- [ ] Test 1: Normal operation works
- [ ] Test 2: Invalid certificates rejected
- [ ] Test 3: Tampering detected (SIG_FAIL)
- [ ] Test 4: Replay attacks detected (REPLAY)
- [ ] Test 5: Wireshark shows encrypted traffic
- [ ] Test 6: Non-repudiation verified
- [ ] Test 7: Passwords stored securely
- [ ] Test 8: Certificates properly structured

---

## Notes for Test Report

Include in your test report:
1. Screenshots for each test
2. Wireshark PCAP files
3. Transcript files
4. Database dumps
5. Certificate inspection outputs
6. Any errors encountered and how you resolved them
