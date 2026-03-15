"""
Certificate Verification Module
Verifies that certificates were signed by the CA and are valid
"""

from cryptography import x509
from cryptography.hazmat.backends import default_backend
from cryptography.exceptions import InvalidSignature
import datetime
import json
import os


def verify_certificate(ca_cert, cert_pem, ca_database_file=None):
    """
    Verify that a certificate was signed by this CA and is valid.

    Args:
        ca_cert: CA certificate object
        cert_pem (str): PEM-encoded certificate
        ca_database_file (str, optional): Path to CA database file for database lookup

    Returns:
        dict: verification result
    """
    # Load CA public key
    ca_public_key = ca_cert.public_key()

    # Load certificate to verify
    cert = x509.load_pem_x509_certificate(cert_pem.encode(), default_backend())

    # 1. Check that issuer matches CA subject
    issuer_matches = cert.issuer == ca_cert.subject

    # 2. Check that the cert is within its validity period
    now = datetime.datetime.utcnow()
    time_valid = cert.not_valid_before <= now <= cert.not_valid_after

    # 3. Verify the CA signature on the certificate
    try:
        ca_public_key.verify(
            cert.signature,
            cert.tbs_certificate_bytes,
            cert.signature_hash_algorithm
        )
        signature_valid = True
    except InvalidSignature:
        signature_valid = False
    except Exception as e:
        signature_valid = False

    # 4. Check if certificate exists in CA database (if database file provided)
    in_database = False
    database_info = None
    
    if ca_database_file and os.path.exists(ca_database_file):
        try:
            with open(ca_database_file, 'r') as f:
                db = json.load(f)
            
            serial_number = str(cert.serial_number)
            
            # Search for certificate in database
            for db_cert in db.get('certificates', []):
                if db_cert.get('serial_number') == serial_number:
                    in_database = True
                    database_info = {
                        "common_name": db_cert.get('common_name'),
                        "issued_at": db_cert.get('issued_at'),
                        "found_in_database": True
                    }
                    break
            
            if not in_database:
                database_info = {
                    "found_in_database": False,
                    "message": "Certificate not found in CA database"
                }
        except Exception as e:
            database_info = {
                "found_in_database": False,
                "error": f"Could not check database: {str(e)}"
            }
    else:
        database_info = {
            "found_in_database": None,
            "message": "Database check skipped"
        }

    # Overall validity: all cryptographic checks pass AND (in database OR database check skipped)
    crypto_valid = all([issuer_matches, time_valid, signature_valid])
    overall_valid = crypto_valid and (in_database if ca_database_file else True)

    result = {
        "issuer_matches": issuer_matches,
        "time_valid": time_valid,
        "signature_valid": signature_valid,
        "in_database": in_database if ca_database_file else None,
        "is_valid": overall_valid,
        "cryptographically_valid": crypto_valid,
        "subject": cert.subject.rfc4514_string(),
        "issuer": cert.issuer.rfc4514_string(),
        "not_valid_before": cert.not_valid_before.isoformat(),
        "not_valid_after": cert.not_valid_after.isoformat(),
        "serial_number": str(cert.serial_number)
    }
    
    if database_info:
        result["database_check"] = database_info
    
    return result


if __name__ == "__main__":
    # Test verification
    from CSR import CertificateAuthority
    
    ca = CertificateAuthority()
    ca_cert = ca.load_ca_certificate()
    
    print("Certificate verification module loaded successfully!")
    print(f"CA Subject: {ca_cert.subject.rfc4514_string()}")

