# SecureChat Quick Start Guide

**Student:** Salman Ahmed (22I-0743)

## 5-Minute Setup

### Step 1: Install Dependencies (1 min)

```bash
# Windows
python -m venv .venv
.venv\Scripts\activate
pip install -r requirements.txt
copy .env.example .env

# Linux/Mac
python3 -m venv .venv
source .venv/bin/activate
pip install -r requirements.txt
cp .env.example .env
```

### Step 2: Start MySQL (1 min)

```bash
docker run -d --name securechat-db \
  -e MYSQL_ROOT_PASSWORD=rootpass \
  -e MYSQL_DATABASE=securechat \
  -e MYSQL_USER=scuser \
  -e MYSQL_PASSWORD=scpass \
  -p 3306:3306 mysql:8
```

Wait 10 seconds for MySQL to start, then:

```bash
python -m app.storage.db --init
```

### Step 3: Generate Certificates (2 min)

```bash
# Generate Root CA
python scripts/gen_ca.py --name "FAST-NU Root CA"

# Generate server certificate
python scripts/gen_cert.py --cn server.local --out certs/server

# Generate client certificate
python scripts/gen_cert.py --cn client.local --out certs/client
```

### Step 4: Verify Setup (30 sec)

```bash
python verify_setup.py
```

Should show all green checkmarks ✓

### Step 5: Run! (30 sec)

**Terminal 1 (Server):**
```bash
python -m app.server
```

**Terminal 2 (Client):**
```bash
python -m app.client
```

## First Run

1. Choose "1" for Registration
2. Enter:
   - Email: `test@example.com`
   - Username: `testuser`
   - Password: `SecurePass123`
3. After registration, session key is established
4. Type messages in the chat
5. Type `exit` to end session

## What You Should See

### Server Output:
```
[+] Server initialized
    Listening on: localhost:9999
[*] Waiting for connections...
[*] New connection from ('127.0.0.1', 54321)
[*] Received HELLO from client
[+] Client certificate validated
    CN: client.local
[+] Sent SERVER_HELLO
[*] Registration request: testuser (test@example.com)
[+] User registered: testuser
[+] Session key established
[1] Client: Hello, this is secure!
```

### Client Output:
```
[+] Client initialized
[*] Connecting to localhost:9999...
[+] Connected to server
[+] Server certificate validated
    CN: server.local

1. Register
2. Login
Choose (1/2): 1

=== REGISTRATION ===
Email: test@example.com
Username: testuser
Password: ********
[+] Registration successful

[+] Session key established

=== SECURE CHAT ===
Type your messages (type 'exit' to quit)
--------------------------------------------------
You: Hello, this is secure!
```

## Quick Tests

### Test 1: Wireshark Capture
```bash
# Start Wireshark
# Filter: tcp.port == 9999
# Run a chat session
# Verify: No plaintext visible, only encrypted JSON
```

### Test 2: Database Check
```bash
docker exec -it securechat-db mysql -u scuser -pscpass securechat
```
```sql
SELECT email, username, HEX(salt), pwd_hash FROM users;
```
Should show salted hashes, no plaintext passwords.

### Test 3: Certificate Validation
```bash
openssl x509 -in certs/server_cert.pem -text -noout
openssl verify -CAfile certs/ca_cert.pem certs/server_cert.pem
```

### Test 4: Transcript Verification
After a chat session:
```bash
ls transcripts/
# You should see client_*.txt and server_*.txt files
```

## Troubleshooting

### "Connection refused"
- Make sure server is running first
- Check `SERVER_PORT` in `.env`

### "BAD_CERT"
- Regenerate certificates
- Ensure all certs signed by same CA

### "Database connection failed"
- Check MySQL is running: `docker ps`
- Verify credentials in `.env`

### "Module not found"
- Activate virtual environment
- Run `pip install -r requirements.txt`

## Next Steps

1. **Run all tests** from `tests/manual/test_scenarios.md`
2. **Capture Wireshark** traffic for evidence
3. **Export database** dump: `python scripts/dump_db.py`
4. **Document everything** in your test report
5. **Take screenshots** of each test scenario

## Useful Commands

```bash
# Verify setup
python verify_setup.py

# Dump database
python scripts/dump_db.py database_dump.sql

# Inspect certificate
openssl x509 -in certs/server_cert.pem -text -noout

# Verify certificate chain
openssl verify -CAfile certs/ca_cert.pem certs/server_cert.pem

# Check MySQL
docker exec -it securechat-db mysql -u scuser -pscpass securechat

# Stop MySQL
docker stop securechat-db

# Remove MySQL (clean slate)
docker rm securechat-db
```

## File Locations

- **Certificates:** `certs/`
- **Transcripts:** `transcripts/`
- **Database dump:** `database_dump.sql` (after running dump script)
- **Logs:** Console output (redirect to file if needed)

## For Submission

1. Run `python scripts/dump_db.py` to export database
2. Save Wireshark captures as `.pcap` files
3. Copy sample transcript files
4. Take screenshots of all test scenarios
5. Zip everything for GCR submission

## Tips

- **Keep server running** while testing multiple clients
- **Use different terminals** for server and client
- **Save Wireshark captures** before closing
- **Document errors** you encounter (good for report)
- **Test invalid scenarios** (bad certs, tampering, replay)

## Need Help?

Check these files:
- `README.md` - Full documentation
- `PROJECT_STRUCTURE.md` - Architecture details
- `tests/manual/test_scenarios.md` - Detailed test procedures
- `.env.example` - Configuration options

Good luck! 🚀
