# Secure Client-Server Chat System
## Implementation Report

**Student Name:** Salman Ahmed  
**Roll Number:** 22I-0743  
**Course:** CS-3002 Information Security  
**Semester:** Fall 2025  
**Assignment:** #2 - Cryptographic System Implementation  
**Submission Date:** November 2025

**GitHub Repository:** https://github.com/SalmanAh/Info_Sec_2.git

---

## Table of Contents

1. Introduction
2. System Architecture and Design
3. Implementation Details
4. Security Analysis
5. Challenges and Solutions
6. Conclusion
7. References

---

## 1. Introduction

### 1.1 Background

In today's digital world, secure communication is essential. This project demonstrates how fundamental cryptographic primitives can be combined to build a practical secure chat system. Rather than relying on high-level security protocols like TLS, I implemented security at the application layer to understand how these primitives work together.

### 1.2 Project Objectives

The main goal was to build a console-based client-server chat system that achieves four critical security properties:

- **Confidentiality:** Ensuring that only intended recipients can read messages
- **Integrity:** Detecting any tampering with messages
- **Authenticity:** Verifying the identity of communication partners
- **Non-Repudiation:** Providing proof that messages were sent and received

### 1.3 Scope

This project implements a working prototype that demonstrates:
- Public Key Infrastructure (PKI) with a self-built Certificate Authority
- Secure user registration and authentication
- Diffie-Hellman key exchange for session keys
- AES-128 encryption for message confidentiality
- RSA digital signatures for message authenticity
- Replay attack protection using sequence numbers
- Session transcripts with cryptographic receipts for non-repudiation

The system uses plain TCP sockets without TLS, implementing all security mechanisms at the application layer to demonstrate understanding of the underlying cryptographic concepts.

---

## 2. System Architecture and Design

### 2.1 Overall Architecture

The system follows a traditional client-server architecture with security built into every layer. The design separates concerns into distinct modules:

**Core Components:**
- **Client Application:** Handles user interaction, certificate management, and secure communication
- **Server Application:** Manages connections, validates certificates, and processes encrypted messages
- **Cryptographic Layer:** Provides AES encryption, RSA signatures, DH key exchange, and PKI validation
- **Storage Layer:** Manages user credentials in MySQL and maintains session transcripts
- **PKI Infrastructure:** Certificate Authority and certificate management scripts

### 2.2 Protocol Design

The communication protocol is divided into four distinct phases:

**Phase 1: Control Plane (Authentication)**
This phase establishes trust between client and server. Both parties exchange X.509 certificates and validate them against the trusted CA. The certificates prove identity before any sensitive data is exchanged.

**Phase 2: Key Agreement**
After authentication, both parties perform a Diffie-Hellman key exchange to establish a shared session key. This key is never transmitted over the network, providing forward secrecy for the session.

**Phase 3: Data Plane (Encrypted Communication)**
All chat messages are encrypted with AES-128 using the session key. Each message includes a digital signature to prove authenticity and integrity. Sequence numbers prevent replay attacks.

**Phase 4: Teardown (Non-Repudiation)**
When the session ends, both parties generate a cryptographic receipt by signing the hash of the complete session transcript. This provides undeniable proof of the conversation.

### 2.3 Security Model

**Threat Model:**
The system is designed to protect against several types of attackers:
- Passive eavesdroppers who can read network traffic
- Active attackers who can modify or inject messages
- Replay attackers who resend old valid messages
- Impersonators who try to use fake or stolen certificates

**Trust Assumptions:**
- The Certificate Authority's private key is secure
- The client and server protect their private keys
- The MySQL database server is trusted
- The underlying TCP/IP stack is reliable

---

## 3. Implementation Details

### 3.1 PKI Infrastructure

Building a working PKI was the foundation of the entire system. I created two Python scripts to manage certificates:

**Certificate Authority Creation (`gen_ca.py`):**
The CA is self-signed, meaning it signs its own certificate. I generated a 2048-bit RSA key pair and created an X.509 certificate valid for 10 years. This CA acts as the root of trust for the entire system. In a production environment, this would be a well-known trusted authority, but for this project, I created my own.

**Certificate Issuance (`gen_cert.py`):**
This script generates certificates for both the server and client. Each certificate includes:
- A unique serial number
- Subject information (Common Name)
- Validity period (1 year)
- Subject Alternative Names for hostname verification
- The CA's digital signature

The validation logic in `pki.py` checks three critical things:
1. The certificate is signed by our trusted CA
2. The certificate hasn't expired
3. The Common Name matches the expected identity

If any check fails, the connection is immediately rejected. This prevents man-in-the-middle attacks where an attacker tries to impersonate either party.

### 3.2 User Registration and Authentication

**Registration Process:**
When a new user registers, security is maintained throughout:

1. The client generates a random 16-byte salt
2. The password is hashed using SHA-256 with the salt: `hash = SHA256(salt || password)`
3. A temporary Diffie-Hellman exchange creates an encryption key
4. The registration data (email, username, hash, salt) is sent to the server
5. The server stores the salt and hash in MySQL, never the plaintext password

Using a unique salt for each user is crucial. Even if two users choose the same password, their stored hashes will be completely different. This prevents rainbow table attacks and makes it much harder for an attacker who gains database access to crack passwords.

**Login Process:**
During login, the server needs to verify the password without storing it in plaintext:

1. The client sends the email and plaintext password (encrypted with a temporary key)
2. The server retrieves the stored salt for that user
3. The server computes `hash = SHA256(salt || password)` using the provided password
4. The server compares this hash with the stored hash using constant-time comparison
5. If they match, login succeeds

The constant-time comparison prevents timing attacks where an attacker could learn information about the password by measuring how long the comparison takes.

### 3.3 Diffie-Hellman Key Exchange

The DH key exchange is elegant in its simplicity. Both parties can arrive at the same shared secret without ever transmitting it:

**Key Exchange Steps:**
1. Client chooses a random private key `a` and computes `A = g^a mod p`
2. Client sends `A` to the server (along with public parameters `g` and `p`)
3. Server chooses a random private key `b` and computes `B = g^b mod p`
4. Server sends `B` to the client
5. Client computes shared secret: `Ks = B^a mod p`
6. Server computes shared secret: `Ks = A^b mod p`
7. Both derive the AES key: `K = first 16 bytes of SHA256(Ks)`

The beauty of this is that even if an attacker captures both `A` and `B`, they cannot compute `Ks` without knowing either `a` or `b`. This is the discrete logarithm problem, which is computationally infeasible for large numbers.

I used the 2048-bit MODP Group 14 from RFC 3526, which provides strong security. The shared secret is then hashed with SHA-256 and truncated to 16 bytes to create the AES-128 key.

### 3.4 Message Encryption and Signing

Every message goes through multiple layers of protection:

**Encryption Process:**
1. The plaintext message is padded using PKCS#7 to a multiple of 16 bytes
2. AES-128 in ECB mode encrypts the padded message
3. The ciphertext is base64-encoded for transmission

**Signing Process:**
1. A hash is computed: `h = SHA256(seqno || timestamp || ciphertext)`
2. This hash is signed with the sender's RSA private key
3. The signature is base64-encoded

**Message Structure:**
```json
{
  "type": "msg",
  "seqno": 1,
  "ts": 1763314415559,
  "ct": "base64_ciphertext",
  "sig": "base64_signature"
}
```

The sequence number starts at 1 and increments with each message. The server tracks the expected sequence number and rejects any message that doesn't match. This prevents replay attacks where an attacker resends an old valid message.

### 3.5 Replay Protection

Replay attacks are a real threat in any communication system. An attacker might capture a valid encrypted message and resend it later. Even though they can't read the message, replaying it could cause problems.

My implementation prevents this in two ways:

**Sequence Numbers:**
Each message has a strictly increasing sequence number. The server remembers the last sequence number it received and only accepts the next number in sequence. If a message arrives with an old sequence number, it's immediately rejected.

**Timestamps:**
Each message includes a Unix timestamp in milliseconds. While I don't enforce strict timestamp checking in this implementation, the timestamp is included in the signed hash. This means an attacker can't modify the timestamp without invalidating the signature.

### 3.6 Session Transcripts and Non-Repudiation

Non-repudiation means that neither party can later deny participating in the conversation. This is achieved through session transcripts:

**Transcript Format:**
Each line in the transcript contains:
```
seqno|timestamp|ciphertext|signature|peer_certificate_fingerprint
```

**Receipt Generation:**
At the end of the session:
1. The complete transcript is hashed: `transcript_hash = SHA256(all_lines)`
2. This hash is signed with the party's private key
3. A receipt is created containing the hash and signature

**Verification:**
Anyone with the transcript, receipt, and public certificate can verify:
1. Recompute the transcript hash
2. Verify the signature on the hash using the public key
3. Confirm that the transcript hasn't been modified

If even a single character in the transcript is changed, the hash won't match and verification will fail. This provides cryptographic proof of what was said during the session.

### 3.7 Database Security

The MySQL database stores user credentials, but security was a primary concern:

**Schema Design:**
```sql
CREATE TABLE users (
    id INT AUTO_INCREMENT PRIMARY KEY,
    email VARCHAR(255) UNIQUE NOT NULL,
    username VARCHAR(100) UNIQUE NOT NULL,
    salt VARBINARY(16) NOT NULL,
    pwd_hash CHAR(64) NOT NULL
);
```

**Security Measures:**
- Passwords are never stored in plaintext
- Each user has a unique random salt
- The salt is stored as binary data (16 bytes)
- The password hash is stored as a 64-character hex string (SHA-256 output)
- Chat messages are never written to the database (only kept in transcript files)

The database only stores authentication credentials. All chat content exists only in memory during the session and in the local transcript files afterward. This limits the damage if the database is compromised.

---

## 4. Security Analysis

### 4.1 Confidentiality

**How It's Achieved:**
Confidentiality is maintained through multiple mechanisms working together:

1. **AES-128 Encryption:** All message content is encrypted before transmission. Even if an attacker captures the network traffic, they see only random-looking ciphertext.

2. **Diffie-Hellman Key Exchange:** The encryption key is never transmitted over the network. It's independently computed by both parties using the DH algorithm.

3. **Temporary Keys for Authentication:** Even during registration and login, credentials are encrypted using a temporary DH-derived key.

**Strength:**
AES-128 is considered secure against all known attacks when used properly. The 128-bit key space (2^128 possible keys) makes brute force attacks computationally infeasible. The DH key exchange with a 2048-bit modulus provides equivalent security to a 112-bit symmetric key, which is more than sufficient for this application.

**Limitations:**
I used ECB mode for AES as specified in the assignment. In a production system, I would use CBC or GCM mode, which provide better security properties. ECB mode can leak information if the same plaintext block is encrypted multiple times, but for short chat messages, this is not a significant concern.

### 4.2 Integrity

**How It's Achieved:**
Message integrity is ensured through cryptographic hashing and digital signatures:

1. **SHA-256 Hashing:** For each message, a hash is computed over the sequence number, timestamp, and ciphertext. This creates a unique fingerprint of the message.

2. **RSA Signatures:** The hash is signed with the sender's private key. Only someone with the private key can create a valid signature.

3. **Signature Verification:** The receiver verifies the signature using the sender's public key (from their certificate). If the message was modified in transit, the signature verification fails.

**Attack Resistance:**
If an attacker modifies even a single bit of the ciphertext, the hash will be completely different. Since the attacker doesn't have the sender's private key, they can't create a new valid signature. The receiver will detect the tampering and reject the message.

### 4.3 Authenticity

**How It's Achieved:**
Authenticity is established at multiple levels:

1. **Certificate-Based Authentication:** Before any communication begins, both parties prove their identity by presenting certificates signed by the trusted CA.

2. **Certificate Validation:** Each party validates the other's certificate by:
   - Verifying the CA's signature
   - Checking the validity period
   - Confirming the Common Name matches expectations

3. **Per-Message Signatures:** Every message is signed with the sender's private key, proving that it came from the legitimate party.

**Attack Resistance:**
An attacker cannot impersonate either party without a valid certificate signed by the CA. Since the CA's private key is kept secure, attackers cannot create fake certificates. Even if an attacker steals a certificate, they still need the corresponding private key to sign messages.

### 4.4 Non-Repudiation

**How It's Achieved:**
Non-repudiation is the strongest form of proof that a communication occurred:

1. **Signed Messages:** Every message is digitally signed. The signature can only be created by someone with the private key.

2. **Session Transcripts:** A complete record of all messages is maintained, including sequence numbers, timestamps, ciphertext, and signatures.

3. **Signed Receipts:** At session end, both parties sign the hash of the complete transcript. This creates undeniable proof of the conversation.

**Legal Standing:**
In principle, these signed transcripts could be used as evidence. A third party (like a judge or auditor) could:
- Verify each message signature using the sender's public certificate
- Verify the receipt signature
- Confirm that the transcript hasn't been altered

The sender cannot later claim they didn't send a message, because only they could have created the signature.

### 4.5 Threat Model Coverage

**Passive Eavesdropping:** ✓ Protected
- All messages are encrypted with AES-128
- Wireshark analysis confirms no plaintext is visible
- Encryption keys are never transmitted

**Active Tampering:** ✓ Protected
- Digital signatures detect any modification
- Testing confirmed that bit-flipping is immediately detected
- Modified messages are rejected

**Replay Attacks:** ✓ Protected
- Sequence numbers prevent message replay
- Testing confirmed that duplicate sequence numbers are rejected
- Each message can only be accepted once

**Impersonation:** ✓ Protected
- Certificate validation prevents fake identities
- Testing confirmed that self-signed certificates are rejected
- Both parties must have CA-signed certificates

**Password Attacks:** ✓ Protected
- Salted hashing prevents rainbow table attacks
- Unique salts mean identical passwords have different hashes
- Passwords are never stored or transmitted in plaintext

---

## 5. Challenges and Solutions

### 5.1 Password Hashing Bug

**Challenge:**
During testing, I discovered that login was failing even with correct credentials. The issue was subtle: during registration, the client was hashing the password and sending the hash to the server. The server was then hashing it again before storing it. During login, the server only hashed once, so the hashes never matched.

**Solution:**
I modified the server's registration handler to accept the pre-hashed password along with the salt, and store them directly without additional hashing. This required careful coordination between client and server to ensure both were using the same hashing scheme.

**Lesson Learned:**
When implementing cryptographic protocols, it's crucial to clearly document which party is responsible for each operation. A simple mismatch in who does the hashing can break the entire authentication system.

### 5.2 Certificate Validation

**Challenge:**
Implementing proper certificate validation was more complex than expected. I needed to verify not just the signature, but also the validity period and the Common Name. The cryptography library's validation functions required careful use to avoid security holes.

**Solution:**
I created a dedicated validation function that performs all checks in sequence:
1. Load the CA certificate
2. Verify the certificate signature using the CA's public key
3. Check that the current time is within the validity period
4. Verify that the Common Name or Subject Alternative Name matches expectations

**Lesson Learned:**
Certificate validation is not just about checking signatures. A complete validation must verify multiple properties to prevent various attacks.

### 5.3 Pydantic Deprecation Warnings

**Challenge:**
The code generated numerous warnings about using deprecated Pydantic methods (`.dict()` instead of `.model_dump()`). While these didn't affect functionality, they cluttered the output and could confuse users.

**Solution:**
These warnings are cosmetic and don't affect security or functionality. In a production system, I would update to the newer Pydantic API. For this assignment, I left them as-is since the focus was on cryptographic implementation rather than library updates.

### 5.4 Sequence Number Management

**Challenge:**
Implementing replay protection required careful management of sequence numbers. I needed to ensure that:
- The client increments the sequence number after each message
- The server tracks the expected sequence number
- Out-of-order messages are rejected

**Solution:**
I used a simple counter that starts at 1 and increments after each message is sent. The server maintains the expected sequence number and rejects any message that doesn't match. This simple approach is effective for a single-threaded client-server model.

**Lesson Learned:**
Replay protection is essential but must be implemented carefully. In a more complex system with multiple concurrent sessions, I would need more sophisticated sequence number management.

---

## 6. Conclusion

### 6.1 Achievements

This project successfully demonstrates how fundamental cryptographic primitives can be combined to build a secure communication system. I implemented:

- A working PKI with certificate generation and validation
- Secure user registration with salted password hashing
- Diffie-Hellman key exchange for session keys
- AES-128 encryption for message confidentiality
- RSA digital signatures for authenticity and integrity
- Replay protection using sequence numbers
- Non-repudiation through signed session transcripts

All security properties (Confidentiality, Integrity, Authenticity, Non-Repudiation) were verified through comprehensive testing, including Wireshark analysis and attack simulations.

### 6.2 Learning Outcomes

This project deepened my understanding of several key concepts:

**Cryptographic Primitives:**
I learned how AES, RSA, and DH work together in a real system. Each primitive serves a specific purpose, and they must be carefully coordinated.

**PKI and Trust:**
Building my own CA helped me understand how certificate chains work and why certificate validation is so important. The trust model in PKI is elegant but requires careful implementation.

**Protocol Design:**
Designing a secure protocol is about more than just encryption. I had to consider authentication, key exchange, replay protection, and non-repudiation. Each phase of the protocol builds on the previous one.

**Security Testing:**
Testing security properties requires thinking like an attacker. I learned to test not just that the system works, but that it fails safely when attacked.

### 6.3 Future Improvements

If I were to extend this project, I would consider:

**Better AES Mode:**
Using CBC or GCM mode instead of ECB would provide better security properties and authenticated encryption.

**Perfect Forward Secrecy:**
Using ephemeral Diffie-Hellman (where new keys are generated for each session) would provide perfect forward secrecy. If a private key is compromised, past sessions would remain secure.

**Multi-Client Support:**
The current server handles one client at a time. Adding threading or async I/O would allow multiple concurrent sessions.

**Certificate Revocation:**
Implementing a Certificate Revocation List (CRL) or OCSP would allow certificates to be revoked if compromised.

**GUI Interface:**
A graphical interface would make the system more user-friendly, though the console interface was appropriate for demonstrating the cryptographic concepts.

### 6.4 Final Thoughts

This project was challenging but rewarding. Implementing security at the application layer, rather than relying on TLS, gave me a deep appreciation for how much work goes into secure communication. Every detail matters in cryptography—a small mistake can compromise the entire system.

The most important lesson is that security is not a single feature but a property that emerges from careful design and implementation at every level. Encryption alone is not enough; you need authentication, integrity checking, replay protection, and more. All these pieces must work together correctly.

I'm confident that this implementation demonstrates a solid understanding of cryptographic principles and their practical application in building secure systems.

---

## 7. References

1. **Cryptography Library Documentation**
   - Python cryptography library: https://cryptography.io/

2. **RFC Standards**
   - RFC 3526: More Modular Exponential (MODP) Diffie-Hellman groups for IKE
   - RFC 5280: Internet X.509 Public Key Infrastructure Certificate

3. **Course Materials**
   - CS-3002 Information Security Lecture Notes
   - SEED Security Labs - Public Key Infrastructure Lab

4. **Assignment Specification**
   - Assignment #2 Specification Document
   - GitHub Repository: https://github.com/maadilrehman/securechat-skeleton

5. **Additional Resources**
   - Applied Cryptography by Bruce Schneier
   - Cryptography Engineering by Ferguson, Schneier, and Kohno

---

**End of Report**

*This report documents the implementation of a secure client-server chat system for Assignment #2 of CS-3002 Information Security. All code is available in the GitHub repository linked above.*
