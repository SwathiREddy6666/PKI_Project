"""
Certificate Authority CSR Handler
Handles Certificate Signing Requests and certificate generation
"""

from cryptography import x509
from cryptography.x509.oid import NameOID, ExtensionOID
from cryptography.hazmat.primitives import hashes, serialization
from cryptography.hazmat.primitives.asymmetric import rsa
from cryptography.hazmat.backends import default_backend
import datetime
import json
import os


class CertificateAuthority:
    """Certificate Authority for handling CSR and certificate generation"""
    
    def __init__(self, ca_dir=None):
        # If no directory specified, use current directory
        if ca_dir is None:
            ca_dir = os.path.dirname(os.path.abspath(__file__))
        self.ca_dir = ca_dir
        self.ca_private_key_file = os.path.join(ca_dir, "ca_private_key.pem")
        self.ca_cert_file = os.path.join(ca_dir, "ca_certificate.pem")
        self.ca_database_file = os.path.join(ca_dir, "ca_database.json")
        
        # Initialize CA
        self._initialize_ca()
        
    def _initialize_ca(self):
        """Initialize CA with its own certificate and private key if they don't exist"""
        if not os.path.exists(self.ca_private_key_file) or not os.path.exists(self.ca_cert_file):
            print("Initializing Certificate Authority...")
            self._generate_ca_certificate()
        else:
            print("Certificate Authority already initialized")
            
        # Initialize database
        if not os.path.exists(self.ca_database_file):
            with open(self.ca_database_file, 'w') as f:
                json.dump({"certificates": []}, f, indent=2)
    
    def _generate_ca_certificate(self):
        """Generate CA's own self-signed certificate"""
        # Generate private key
        private_key = rsa.generate_private_key(
            public_exponent=65537,
            key_size=4096,
            backend=default_backend()
        )
        
        # Create self-signed certificate
        subject = issuer = x509.Name([
            x509.NameAttribute(NameOID.COUNTRY_NAME, u"US"),
            x509.NameAttribute(NameOID.STATE_OR_PROVINCE_NAME, u"California"),
            x509.NameAttribute(NameOID.LOCALITY_NAME, u"San Francisco"),
            x509.NameAttribute(NameOID.ORGANIZATION_NAME, u"Privacy and Security CA"),
            x509.NameAttribute(NameOID.COMMON_NAME, u"Privacy and Security Root CA"),
        ])
        
        cert = x509.CertificateBuilder().subject_name(
            subject
        ).issuer_name(
            issuer
        ).public_key(
            private_key.public_key()
        ).serial_number(
            x509.random_serial_number()
        ).not_valid_before(
            datetime.datetime.utcnow()
        ).not_valid_after(
            datetime.datetime.utcnow() + datetime.timedelta(days=3650)  # 10 years
        ).add_extension(
            x509.BasicConstraints(ca=True, path_length=None),
            critical=True,
        ).add_extension(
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
        ).sign(private_key, hashes.SHA256(), default_backend())
        
        # Save private key
        with open(self.ca_private_key_file, "wb") as f:
            f.write(private_key.private_bytes(
                encoding=serialization.Encoding.PEM,
                format=serialization.PrivateFormat.TraditionalOpenSSL,
                encryption_algorithm=serialization.NoEncryption()
            ))
        
        # Save certificate
        with open(self.ca_cert_file, "wb") as f:
            f.write(cert.public_bytes(serialization.Encoding.PEM))
        
        print(f"CA certificate generated and saved to {self.ca_cert_file}")
        print(f"CA private key saved to {self.ca_private_key_file}")
    
    def load_ca_private_key(self):
        """Load CA's private key"""
        with open(self.ca_private_key_file, "rb") as f:
            private_key = serialization.load_pem_private_key(
                f.read(),
                password=None,
                backend=default_backend()
            )
        return private_key
    
    def load_ca_certificate(self):
        """Load CA's certificate"""
        with open(self.ca_cert_file, "rb") as f:
            cert = x509.load_pem_x509_certificate(f.read(), default_backend())
        return cert
    
    def process_csr(self, csr_pem, validity_days=365):
        """
        Process a Certificate Signing Request and return a signed certificate
        
        Args:
            csr_pem: PEM-encoded CSR
            validity_days: Number of days the certificate should be valid
            
        Returns:
            dict: Contains signed certificate and metadata
        """
        # Parse CSR
        csr = x509.load_pem_x509_csr(csr_pem.encode(), default_backend())
        
        # Verify CSR signature
        if not csr.is_signature_valid:
            raise ValueError("Invalid CSR signature")
        
        # Load CA key and certificate
        ca_private_key = self.load_ca_private_key()
        ca_cert = self.load_ca_certificate()
        
        # Generate serial number
        serial_number = x509.random_serial_number()
        
        # Create certificate
        cert = x509.CertificateBuilder().subject_name(
            csr.subject
        ).issuer_name(
            ca_cert.subject
        ).public_key(
            csr.public_key()
        ).serial_number(
            serial_number
        ).not_valid_before(
            datetime.datetime.utcnow()
        ).not_valid_after(
            datetime.datetime.utcnow() + datetime.timedelta(days=validity_days)
        ).add_extension(
            x509.BasicConstraints(ca=False, path_length=None),
            critical=True,
        ).add_extension(
            x509.KeyUsage(
                digital_signature=True,
                key_encipherment=True,
                content_commitment=False,
                data_encipherment=False,
                key_agreement=False,
                encipher_only=False,
                decipher_only=False,
                key_cert_sign=False,
                crl_sign=False,
            ),
            critical=True,
        )
        
        # Add Subject Alternative Name if present in CSR
        try:
            san_extension = csr.extensions.get_extension_for_oid(ExtensionOID.SUBJECT_ALTERNATIVE_NAME)
            cert = cert.add_extension(san_extension.value, critical=False)
        except x509.ExtensionNotFound:
            pass
        
        # Sign the certificate
        signed_cert = cert.sign(ca_private_key, hashes.SHA256(), default_backend())
        
        # Convert to PEM
        cert_pem = signed_cert.public_bytes(serialization.Encoding.PEM).decode()
        
        # Extract common name
        common_name = csr.subject.get_attributes_for_oid(NameOID.COMMON_NAME)[0].value
        
        # Store in database
        self._store_certificate(serial_number, common_name, cert_pem)
        
        return {
            "certificate": cert_pem,
            "serial_number": str(serial_number),
            "common_name": common_name,
            "issued_at": datetime.datetime.utcnow().isoformat(),
            "expires_at": (datetime.datetime.utcnow() + datetime.timedelta(days=validity_days)).isoformat()
        }
    
    def _store_certificate(self, serial_number, common_name, cert_pem):
        """Store issued certificate in database"""
        with open(self.ca_database_file, 'r') as f:
            db = json.load(f)
        
        db["certificates"].append({
            "serial_number": str(serial_number),
            "common_name": common_name,
            "certificate": cert_pem,
            "issued_at": datetime.datetime.utcnow().isoformat()
        })
        
        with open(self.ca_database_file, 'w') as f:
            json.dump(db, f, indent=2)
    
    def get_ca_certificate(self):
        """Return CA certificate in PEM format"""
        with open(self.ca_cert_file, "rb") as f:
            return f.read().decode()
    
    def list_certificates(self):
        """List all issued certificates"""
        with open(self.ca_database_file, 'r') as f:
            db = json.load(f)
        return db["certificates"]


def generate_csr(common_name, organization="MyOrg", country="US", state="CA", locality="City"):
    """
    Generate a Certificate Signing Request along with private key
    
    Args:
        common_name: Common Name (CN) for the certificate
        organization: Organization name
        country: Country code
        state: State or province
        locality: City/locality
        
    Returns:
        tuple: (private_key_pem, csr_pem)
    """
    # Generate private key
    private_key = rsa.generate_private_key(
        public_exponent=65537,
        key_size=2048,
        backend=default_backend()
    )
    
    # Create CSR
    csr = x509.CertificateSigningRequestBuilder().subject_name(x509.Name([
        x509.NameAttribute(NameOID.COUNTRY_NAME, country),
        x509.NameAttribute(NameOID.STATE_OR_PROVINCE_NAME, state),
        x509.NameAttribute(NameOID.LOCALITY_NAME, locality),
        x509.NameAttribute(NameOID.ORGANIZATION_NAME, organization),
        x509.NameAttribute(NameOID.COMMON_NAME, common_name),
    ])).sign(private_key, hashes.SHA256(), default_backend())
    
    # Convert to PEM format
    private_key_pem = private_key.private_bytes(
        encoding=serialization.Encoding.PEM,
        format=serialization.PrivateFormat.TraditionalOpenSSL,
        encryption_algorithm=serialization.NoEncryption()
    ).decode()
    
    csr_pem = csr.public_bytes(serialization.Encoding.PEM).decode()
    
    return private_key_pem, csr_pem




if __name__ == "__main__":
    # Test CA initialization
    ca = CertificateAuthority()
    print("\nCA initialized successfully!")
    print(f"CA certificate: {ca.ca_cert_file}")
    print(f"CA private key: {ca.ca_private_key_file}")
    print(f"CA database: {ca.ca_database_file}")

