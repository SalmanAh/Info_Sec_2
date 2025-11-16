"""Issue server/client cert signed by Root CA (SAN=DNSName(CN))."""

import argparse
from pathlib import Path
from datetime import datetime, timedelta, timezone
from cryptography import x509
from cryptography.x509.oid import NameOID, ExtensionOID
from cryptography.hazmat.primitives import hashes, serialization
from cryptography.hazmat.primitives.asymmetric import rsa
from cryptography.hazmat.backends import default_backend

def issue_certificate(common_name: str, ca_cert_path: Path, ca_key_path: Path, output_prefix: Path):
    """
    Issue a certificate signed by the Root CA.
    
    Args:
        common_name: CN for the certificate (e.g., "server.local", "client.local")
        ca_cert_path: Path to CA certificate
        ca_key_path: Path to CA private key
        output_prefix: Output path prefix (e.g., "certs/server" -> server_cert.pem, server_key.pem)
    """
    print(f"[*] Issuing certificate for: {common_name}")
    
    # 1. Load CA certificate and private key
    print("[*] Loading CA certificate and key...")
    with open(ca_cert_path, "rb") as f:
        ca_cert = x509.load_pem_x509_certificate(f.read(), default_backend())
    
    with open(ca_key_path, "rb") as f:
        ca_private_key = serialization.load_pem_private_key(
            f.read(),
            password=None,
            backend=default_backend()
        )
    
    # 2. Generate new RSA key pair for this certificate
    print("[*] Generating RSA key pair (2048 bits)...")
    private_key = rsa.generate_private_key(
        public_exponent=65537,
        key_size=2048,
        backend=default_backend()
    )
    
    # 3. Create certificate signed by CA
    print("[*] Creating certificate signed by CA...")
    subject = x509.Name([
        x509.NameAttribute(NameOID.COUNTRY_NAME, "PK"),
        x509.NameAttribute(NameOID.STATE_OR_PROVINCE_NAME, "Islamabad"),
        x509.NameAttribute(NameOID.ORGANIZATION_NAME, "FAST-NUCES"),
        x509.NameAttribute(NameOID.COMMON_NAME, common_name),
    ])
    
    cert = (
        x509.CertificateBuilder()
        .subject_name(subject)
        .issuer_name(ca_cert.subject)
        .public_key(private_key.public_key())
        .serial_number(x509.random_serial_number())
        .not_valid_before(datetime.now(timezone.utc))
        .not_valid_after(datetime.now(timezone.utc) + timedelta(days=365))  # 1 year
        .add_extension(
            x509.SubjectAlternativeName([
                x509.DNSName(common_name),
            ]),
            critical=False,
        )
        .add_extension(
            x509.BasicConstraints(ca=False, path_length=None),
            critical=True,
        )
        .add_extension(
            x509.KeyUsage(
                digital_signature=True,
                key_encipherment=True,
                content_commitment=False,
                data_encipherment=False,
                key_agreement=False,
                key_cert_sign=False,
                crl_sign=False,
                encipher_only=False,
                decipher_only=False,
            ),
            critical=True,
        )
        .sign(ca_private_key, hashes.SHA256(), default_backend())
    )
    
    # 4. Save private key
    output_prefix.parent.mkdir(parents=True, exist_ok=True)
    key_path = Path(str(output_prefix) + "_key.pem")
    with open(key_path, "wb") as f:
        f.write(private_key.private_bytes(
            encoding=serialization.Encoding.PEM,
            format=serialization.PrivateFormat.PKCS8,
            encryption_algorithm=serialization.NoEncryption()
        ))
    print(f"[+] Private key saved: {key_path}")
    
    # 5. Save certificate
    cert_path = Path(str(output_prefix) + "_cert.pem")
    with open(cert_path, "wb") as f:
        f.write(cert.public_bytes(serialization.Encoding.PEM))
    print(f"[+] Certificate saved: {cert_path}")
    
    print(f"\n[✓] Certificate issued successfully!")
    print(f"    Subject CN: {common_name}")
    print(f"    Issuer: {ca_cert.subject.get_attributes_for_oid(NameOID.COMMON_NAME)[0].value}")
    print(f"    Valid: {cert.not_valid_before_utc} to {cert.not_valid_after_utc}")
    print(f"    Serial: {cert.serial_number}")

def main():
    parser = argparse.ArgumentParser(description="Issue certificate signed by Root CA")
    parser.add_argument("--cn", required=True, help="Common Name (e.g., server.local, client.local)")
    parser.add_argument("--ca-cert", default="certs/ca_cert.pem", help="Path to CA certificate")
    parser.add_argument("--ca-key", default="certs/ca_key.pem", help="Path to CA private key")
    parser.add_argument("--out", required=True, help="Output prefix (e.g., certs/server)")
    
    args = parser.parse_args()
    
    ca_cert_path = Path(args.ca_cert)
    ca_key_path = Path(args.ca_key)
    output_prefix = Path(args.out)
    
    if not ca_cert_path.exists():
        print(f"[!] Error: CA certificate not found at {ca_cert_path}")
        print("[!] Run gen_ca.py first to create the Root CA")
        return
    
    if not ca_key_path.exists():
        print(f"[!] Error: CA private key not found at {ca_key_path}")
        return
    
    issue_certificate(args.cn, ca_cert_path, ca_key_path, output_prefix)

if __name__ == "__main__":
    main()
