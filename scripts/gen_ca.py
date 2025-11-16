"""Create Root CA (RSA + self-signed X.509) using cryptography."""

import argparse
from pathlib import Path
from datetime import datetime, timedelta, timezone
from cryptography import x509
from cryptography.x509.oid import NameOID
from cryptography.hazmat.primitives import hashes, serialization
from cryptography.hazmat.primitives.asymmetric import rsa
from cryptography.hazmat.backends import default_backend

def generate_root_ca(ca_name: str, output_dir: Path):
    """
    Generate a self-signed Root CA certificate.
    
    Args:
        ca_name: Common Name for the CA
        output_dir: Directory to save CA cert and key
    """
    print(f"[*] Generating Root CA: {ca_name}")
    
    # 1. Generate RSA private key (2048 bits)
    print("[*] Generating RSA private key (2048 bits)...")
    private_key = rsa.generate_private_key(
        public_exponent=65537,
        key_size=2048,
        backend=default_backend()
    )
    
    # 2. Create self-signed certificate
    print("[*] Creating self-signed certificate...")
    subject = issuer = x509.Name([
        x509.NameAttribute(NameOID.COUNTRY_NAME, "PK"),
        x509.NameAttribute(NameOID.STATE_OR_PROVINCE_NAME, "Islamabad"),
        x509.NameAttribute(NameOID.ORGANIZATION_NAME, "FAST-NUCES"),
        x509.NameAttribute(NameOID.COMMON_NAME, ca_name),
    ])
    
    cert = (
        x509.CertificateBuilder()
        .subject_name(subject)
        .issuer_name(issuer)
        .public_key(private_key.public_key())
        .serial_number(x509.random_serial_number())
        .not_valid_before(datetime.now(timezone.utc))
        .not_valid_after(datetime.now(timezone.utc) + timedelta(days=3650))  # 10 years
        .add_extension(
            x509.BasicConstraints(ca=True, path_length=None),
            critical=True,
        )
        .add_extension(
            x509.KeyUsage(
                digital_signature=True,
                key_cert_sign=True,
                crl_sign=True,
                key_encipherment=False,
                content_commitment=False,
                data_encipherment=False,
                key_agreement=False,
                encipher_only=False,
                decipher_only=False,
            ),
            critical=True,
        )
        .sign(private_key, hashes.SHA256(), default_backend())
    )
    
    # 3. Save private key
    output_dir.mkdir(parents=True, exist_ok=True)
    key_path = output_dir / "ca_key.pem"
    with open(key_path, "wb") as f:
        f.write(private_key.private_bytes(
            encoding=serialization.Encoding.PEM,
            format=serialization.PrivateFormat.PKCS8,
            encryption_algorithm=serialization.NoEncryption()
        ))
    print(f"[+] CA private key saved: {key_path}")
    
    # 4. Save certificate
    cert_path = output_dir / "ca_cert.pem"
    with open(cert_path, "wb") as f:
        f.write(cert.public_bytes(serialization.Encoding.PEM))
    print(f"[+] CA certificate saved: {cert_path}")
    
    print(f"\n[✓] Root CA created successfully!")
    print(f"    Subject: {ca_name}")
    print(f"    Valid: {cert.not_valid_before_utc} to {cert.not_valid_after_utc}")
    print(f"    Serial: {cert.serial_number}")

def main():
    parser = argparse.ArgumentParser(description="Generate Root CA")
    parser.add_argument("--name", default="FAST-NU Root CA", help="CA Common Name")
    parser.add_argument("--out", default="certs", help="Output directory")
    
    args = parser.parse_args()
    
    output_dir = Path(args.out)
    generate_root_ca(args.name, output_dir)

if __name__ == "__main__":
    main()
