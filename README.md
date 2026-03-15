# Privacy and Security - Certificate Authority System

A complete implementation of a Certificate Authority (CA) system with Certificate Signing Request (CSR) functionality for Privacy and Security projects.

## System Components

### 1. Certificate Authority (CA)
- **Location**: `CertificateAuthority/`
- **Purpose**: Central authority that signs and issues certificates
- **Components**:
  - `CSR.py`: Core certificate generation and signing logic
  - `app.py`: Flask REST API server
  - `ca_database.json`: Database of issued certificates (auto-generated)
  - `ca_private_key.pem`: CA's private key (auto-generated)
  - `ca_certificate.pem`: CA's self-signed certificate (auto-generated)

### 2. Resource A
- **Location**: `ResourceA/`
- **Purpose**: Example service that automatically requests certificates on startup
- **Components**:
  - `resourcea.py`: Flask server that auto-generates CSR and requests certificate
  - `resourcea_private_key.pem`: Resource A's private key (auto-generated)
  - `resourcea_certificate.pem`: Signed certificate from CA (auto-generated)
  - `ca_certificate.pem`: Copy of CA certificate for verification (auto-generated)

### 3. Client
- **Location**: `Client/`
- **Purpose**: Example client application that can request certificates
- **Components**:
  - `client.py`: Interactive CLI for certificate management
  - `client_private_key.pem`: Client's private key (auto-generated)
  - `client_certificate.pem`: Signed certificate from CA (auto-generated)
  - `ca_certificate.pem`: Copy of CA certificate for verification (auto-generated)

## Installation

1. Install Python dependencies:
```bash
pip install -r requirements.txt
```

## Usage

### Step 1: Start the Certificate Authority

```bash
cd CertificateAuthority
python app.py
```

The CA will:
- Generate its own self-signed certificate (first run only)
- Initialize the certificate database
- Start the Flask server on `http://localhost:5000`

**CA Endpoints**:
- `GET /` - Service information
- `GET /ca/certificate` - Get CA's certificate
- `POST /ca/sign` - Submit CSR for signing
- `GET /ca/certificates` - List all issued certificates
- `GET /health` - Health check

### Step 2: Start Resource A (Automatic CSR)

In a new terminal:

```bash
cd ResourceA
python resourcea.py
```

Resource A will **automatically**:
1. Generate a private key
2. Create a CSR
3. Fetch the CA certificate
4. Submit CSR to CA for signing
5. Save the signed certificate
6. Start the Flask server on `http://localhost:5001`

**Resource A Endpoints**:
- `GET /` - Service information and certificate status
- `GET /status` - Detailed certificate status
- `POST /renew` - Renew certificate

### Step 3: Run Client (Interactive CSR)

In a new terminal:

```bash
cd Client
python client.py
```

**Interactive Mode** (default):
- Shows a menu to request new certificate or verify existing ones

**Auto Mode**:
```bash
python client.py --auto
```
Automatically requests a certificate without prompts.

**Verify Mode**:
```bash
python client.py --verify
```
Verifies that all certificate files exist.

## How CSR Works

### Certificate Signing Request Flow

1. **Key Generation**:
   - Client/Resource generates an RSA private key (2048-bit)
   - Private key is saved locally and never transmitted

2. **CSR Creation**:
   - Client/Resource creates a CSR containing:
     - Public key (derived from private key)
     - Identity information (Common Name, Organization, etc.)
     - Digital signature proving ownership of private key

3. **CSR Submission**:
   - CSR is sent to CA via POST request to `/ca/sign`
   - CSR is transmitted in PEM format

4. **CA Processing**:
   - CA validates CSR signature
   - CA signs the certificate using its private key
   - CA stores certificate in database with metadata

5. **Certificate Issuance**:
   - Signed certificate is returned to requester
   - Certificate contains:
     - Subject's public key
     - CA's signature
     - Validity period
     - Serial number

6. **Certificate Storage**:
   - Client/Resource saves the signed certificate
   - Also saves CA certificate for verification

## File Structure

```
PrivacyAndSecurity/
├── CertificateAuthority/
│   ├── CSR.py                    # Core CA logic
│   ├── app.py                    # Flask API server
│   ├── ca_private_key.pem        # CA private key (auto-generated)
│   ├── ca_certificate.pem        # CA certificate (auto-generated)
│   └── ca_database.json          # Certificate database (auto-generated)
│
├── ResourceA/
│   ├── resourcea.py              # Resource A server
│   ├── resourcea_private_key.pem # Private key (auto-generated)
│   ├── resourcea_certificate.pem # Certificate (auto-generated)
│   └── ca_certificate.pem        # CA cert copy (auto-generated)
│
├── Client/
│   ├── client.py                 # Client application
│   ├── client_private_key.pem    # Private key (auto-generated)
│   ├── client_certificate.pem    # Certificate (auto-generated)
│   └── ca_certificate.pem        # CA cert copy (auto-generated)
│
├── requirements.txt              # Python dependencies
└── README.md                     # This file
```

## API Examples

### Get CA Certificate

```bash
curl http://localhost:5000/ca/certificate
```

### Submit CSR for Signing

```bash
curl -X POST http://localhost:5000/ca/sign \
  -H "Content-Type: application/json" \
  -d '{
    "csr": "-----BEGIN CERTIFICATE REQUEST-----\n...\n-----END CERTIFICATE REQUEST-----",
    "validity_days": 365
  }'
```

### List All Issued Certificates

```bash
curl http://localhost:5000/ca/certificates
```

### Check Resource A Status

```bash
curl http://localhost:5001/status
```

## Security Features

1. **Private Key Security**:
   - Private keys are generated locally and never transmitted
   - Keys are stored in PEM format without encryption (for development)

2. **CSR Validation**:
   - CA verifies CSR signature before signing
   - Ensures requester owns the private key

3. **Certificate Database**:
   - All issued certificates are logged with metadata
   - Serial numbers are randomly generated
   - Timestamps track issuance

4. **Certificate Hierarchy**:
   - CA uses self-signed certificate
   - All issued certificates are signed by CA
   - Chain of trust can be verified

## Development Notes

- The CA uses a JSON file as a database for simplicity
- Private keys are stored unencrypted (suitable for development only)
- In production, consider:
  - Using a proper database (PostgreSQL, MySQL)
  - Encrypting private keys
  - Implementing certificate revocation (CRL/OCSP)
  - Adding authentication for CA endpoints
  - Using HTTPS for all communications

## Testing the System

1. Start the CA server
2. Start Resource A (should auto-request certificate)
3. Check Resource A status at `http://localhost:5001/status`
4. Run the client to request another certificate
5. View all issued certificates at `http://localhost:5000/ca/certificates`

## Certificate Renewal

### Resource A
```bash
curl -X POST http://localhost:5001/renew
```

### Client
```bash
python client.py --auto
# Choose to renew when prompted
```

## Troubleshooting

**CA won't start**:
- Ensure port 5000 is not in use
- Check that Python dependencies are installed

**Resource A can't connect to CA**:
- Ensure CA is running on `http://localhost:5000`
- Check firewall settings

**Client certificate request fails**:
- Verify CA is running
- Check network connectivity
- Ensure CSR generation was successful

## License

This is a development/educational project for Privacy and Security coursework.

