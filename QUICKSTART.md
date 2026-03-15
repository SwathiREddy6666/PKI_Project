# Quick Start Guide

Get the CSR system up and running in 3 easy steps!

## Prerequisites

```bash
pip install -r requirements.txt
```

## Quick Test (3 Steps)

### Option 1: Automated Testing

#### Step 1: Start Certificate Authority
```bash
cd CertificateAuthority
python app.py
```

#### Step 2: Start Resource A (in a new terminal)
```bash
cd ResourceA
python resourcea.py
```
Resource A will automatically generate CSR and request a certificate from the CA!

#### Step 3: Test the Client (in a new terminal)
```bash
cd Client
python client.py --auto
```

### Option 2: Use Demo Script (Windows)

```bash
python start_demo.py
```
This will start both CA and Resource A automatically in separate console windows.

## Verify Everything Works

Run the test script:
```bash
python test_system.py
```

## What Just Happened?

1. **Certificate Authority (CA)** started and generated its own self-signed certificate
2. **Resource A** automatically:
   - Generated a private key
   - Created a CSR (Certificate Signing Request)
   - Sent the CSR to the CA
   - Received a signed certificate
   - Saved all files in `ResourceA/` folder
3. **Client** did the same as Resource A

## View Results

### Check CA Database
```bash
# View all issued certificates
curl http://localhost:5000/ca/certificates
```

### Check Resource A Status
```bash
curl http://localhost:5001/status
```

### View Generated Files

**Certificate Authority:**
- `CertificateAuthority/ca_private_key.pem` - CA's private key
- `CertificateAuthority/ca_certificate.pem` - CA's self-signed certificate
- `CertificateAuthority/ca_database.json` - Database of issued certificates

**Resource A:**
- `ResourceA/resourcea_private_key.pem` - Resource A's private key
- `ResourceA/resourcea_certificate.pem` - Signed certificate from CA
- `ResourceA/ca_certificate.pem` - Copy of CA certificate

**Client:**
- `Client/client_private_key.pem` - Client's private key
- `Client/client_certificate.pem` - Signed certificate from CA
- `Client/ca_certificate.pem` - Copy of CA certificate

## API Endpoints

### Certificate Authority (Port 5000)

```bash
# Get CA certificate
curl http://localhost:5000/ca/certificate

# List all issued certificates
curl http://localhost:5000/ca/certificates

# Sign a CSR (requires CSR in PEM format)
curl -X POST http://localhost:5000/ca/sign \
  -H "Content-Type: application/json" \
  -d '{"csr": "<CSR_PEM>", "validity_days": 365}'
```

### Resource A (Port 5001)

```bash
# Get service info and certificate status
curl http://localhost:5001/

# Get detailed status
curl http://localhost:5001/status

# Renew certificate
curl -X POST http://localhost:5001/renew
```

## Interactive Client Mode

```bash
cd Client
python client.py
```

This will show a menu:
1. Request new certificate
2. Verify existing certificates
3. Exit

## Understanding the CSR Process

1. **Private Key Generation**: Each entity generates its own RSA private key (never shared)
2. **CSR Creation**: Entity creates a CSR containing its public key and identity info
3. **CSR Submission**: CSR is sent to the CA
4. **CA Validation**: CA verifies the CSR signature
5. **Certificate Signing**: CA signs the certificate with its private key
6. **Certificate Delivery**: Signed certificate is returned to the requester
7. **Storage**: Certificate and private key are saved locally

## Next Steps

- Read `README.md` for detailed documentation
- Modify the code to add more features
- Implement certificate revocation
- Add authentication to CA endpoints
- Use HTTPS for secure communication

## Troubleshooting

**Port already in use:**
- Change the port in the respective `app.py` or `.py` file

**CA connection refused:**
- Make sure the CA is running first before starting Resource A or Client

**Import errors:**
- Make sure you installed dependencies: `pip install -r requirements.txt`

## Clean Up

To start fresh, delete all generated files:

```bash
# Windows
del CertificateAuthority\*.pem
del CertificateAuthority\ca_database.json
del ResourceA\*.pem
del Client\*.pem

# Linux/Mac
rm CertificateAuthority/*.pem
rm CertificateAuthority/ca_database.json
rm ResourceA/*.pem
rm Client/*.pem
```

Then restart the services to regenerate everything.

