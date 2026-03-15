# System Architecture

## Overview

This CSR (Certificate Signing Request) system implements a Public Key Infrastructure (PKI) with a Certificate Authority that can sign certificates for clients and services.

## Architecture Diagram

```
┌─────────────────────────────────────────────────────────────┐
│                    Certificate Authority (CA)                │
│                     (Port 5000 - Flask)                      │
│                                                               │
│  ┌──────────────┐  ┌──────────────┐  ┌──────────────┐      │
│  │   CSR.py     │  │   app.py     │  │ ca_database  │      │
│  │              │  │              │  │    .json     │      │
│  │ - Generate   │  │ - REST API   │  │              │      │
│  │   CA cert    │  │ - /ca/sign   │  │ - Store all  │      │
│  │ - Sign CSR   │  │ - /ca/cert   │  │   issued     │      │
│  │ - Verify     │  │              │  │   certs      │      │
│  └──────────────┘  └──────────────┘  └──────────────┘      │
│                                                               │
│  Files:                                                       │
│  • ca_private_key.pem    (CA's private key)                 │
│  • ca_certificate.pem    (CA's self-signed cert)            │
└─────────────────────────────────────────────────────────────┘
                            ▲
                            │ HTTPS POST /ca/sign
                            │ (CSR in JSON body)
                            │
          ┌─────────────────┴─────────────────┐
          │                                   │
          │                                   │
┌─────────┴─────────┐              ┌──────────┴────────┐
│   Resource A      │              │     Client        │
│  (Port 5001)      │              │  (CLI Tool)       │
│                   │              │                   │
│ 1. Generate key   │              │ 1. Generate key   │
│ 2. Create CSR     │              │ 2. Create CSR     │
│ 3. Send to CA     │              │ 3. Send to CA     │
│ 4. Save cert      │              │ 4. Save cert      │
│ 5. Start server   │              │                   │
│                   │              │                   │
│ AUTO-RUNS ON      │              │ INTERACTIVE OR    │
│ STARTUP           │              │ AUTO MODE         │
│                   │              │                   │
│ Files:            │              │ Files:            │
│ • private_key.pem │              │ • private_key.pem │
│ • certificate.pem │              │ • certificate.pem │
│ • ca_cert.pem     │              │ • ca_cert.pem     │
└───────────────────┘              └───────────────────┘
```

## Component Details

### Certificate Authority (CA)

**Purpose**: Central authority that validates and signs certificates

**Components**:
1. **CSR.py** - Core certificate operations
   - `CertificateAuthority` class
   - `generate_csr()` function
   - Certificate generation and signing logic
   - Database management

2. **app.py** - Flask REST API
   - Endpoints for CSR submission
   - Certificate retrieval
   - CA certificate distribution

3. **ca_database.json** - Certificate registry
   - Stores all issued certificates
   - Tracks serial numbers
   - Records issuance timestamps

**Key Files**:
- `ca_private_key.pem`: CA's private key (4096-bit RSA)
- `ca_certificate.pem`: CA's self-signed certificate (valid 10 years)

### Resource A

**Purpose**: Example service that needs a certificate to operate securely

**Behavior**: 
- Automatically generates CSR on startup
- Requests certificate from CA
- Stores certificate for future use
- Provides REST API endpoints

**Use Case**: Represents a backend service that needs TLS certificates for secure communication

### Client

**Purpose**: Example client application that requests certificates

**Behavior**:
- Interactive CLI for certificate management
- Can run in auto mode for scripting
- Generates CSR and requests signing
- Stores certificates locally

**Use Case**: Represents an end-user application or service that needs client certificates

## Certificate Hierarchy

```
┌────────────────────────────────────┐
│  Root Certificate Authority (CA)   │
│                                    │
│  • Self-signed certificate         │
│  • 4096-bit RSA key                │
│  • Valid for 10 years              │
│  • Can sign other certificates     │
└────────────────┬───────────────────┘
                 │
                 │ Signs
                 │
       ┌─────────┴──────────┐
       │                    │
       ▼                    ▼
┌──────────────┐    ┌──────────────┐
│  Resource A  │    │   Client     │
│              │    │              │
│ • Signed by  │    │ • Signed by  │
│   CA         │    │   CA         │
│ • 2048-bit   │    │ • 2048-bit   │
│   RSA        │    │   RSA        │
│ • Valid 1yr  │    │ • Valid 1yr  │
└──────────────┘    └──────────────┘
```

## CSR Process Flow

### Step-by-Step

```
┌──────────┐
│  Entity  │ (Resource A or Client)
└────┬─────┘
     │
     │ 1. Generate RSA Key Pair
     ▼
┌────────────────────────┐
│  Private Key (local)   │  ← Never transmitted
│  Public Key            │
└────┬───────────────────┘
     │
     │ 2. Create CSR
     ▼
┌─────────────────────────────┐
│  Certificate Signing        │
│  Request (CSR)              │
│                             │
│  Contains:                  │
│  • Public key               │
│  • Identity info (CN, etc)  │
│  • Digital signature        │
└────┬────────────────────────┘
     │
     │ 3. Send CSR to CA via HTTP POST
     ▼
┌──────────────────────────────┐
│  Certificate Authority       │
│                              │
│  • Verify CSR signature      │
│  • Validate identity         │
│  • Check policy              │
└────┬─────────────────────────┘
     │
     │ 4. Sign Certificate
     ▼
┌──────────────────────────────┐
│  Signed Certificate          │
│                              │
│  Contains:                   │
│  • Subject's public key      │
│  • Subject identity          │
│  • Validity period           │
│  • CA's signature            │
│  • Serial number             │
└────┬─────────────────────────┘
     │
     │ 5. Return to requester
     ▼
┌──────────────────────────────┐
│  Entity stores:              │
│  • Signed certificate        │
│  • Private key (already had) │
│  • CA certificate            │
└──────────────────────────────┘
```

## API Communication

### CA Endpoints

```
GET /
└─> Service information

GET /ca/certificate
└─> Returns CA's public certificate
    Response: { "certificate": "-----BEGIN CERTIFICATE-----..." }

POST /ca/sign
├─> Input: { "csr": "...", "validity_days": 365 }
└─> Returns signed certificate
    Response: {
      "certificate": "-----BEGIN CERTIFICATE-----...",
      "serial_number": "...",
      "common_name": "...",
      "issued_at": "...",
      "expires_at": "..."
    }

GET /ca/certificates
└─> Lists all issued certificates
    Response: {
      "count": 2,
      "certificates": [...]
    }
```

### Resource A Endpoints

```
GET /
└─> Service info and certificate status

GET /status
└─> Detailed certificate status
    Response: {
      "certificate_status": {...},
      "files": {...}
    }

POST /renew
└─> Renews certificate
    - Generates new private key
    - Creates new CSR
    - Requests new certificate
```

## Security Features

### Cryptographic Details

1. **CA Certificate**
   - Algorithm: RSA 4096-bit
   - Hash: SHA-256
   - Type: Self-signed
   - Validity: 10 years
   - Key Usage: Certificate Signing, CRL Signing

2. **Entity Certificates**
   - Algorithm: RSA 2048-bit
   - Hash: SHA-256
   - Type: Signed by CA
   - Validity: 1 year (configurable)
   - Key Usage: Digital Signature, Key Encipherment

### Security Model

1. **Private Key Protection**
   - Private keys never leave the entity that generated them
   - Stored locally in PEM format
   - No encryption (development only - add encryption in production)

2. **CSR Validation**
   - CA verifies CSR signature before signing
   - Ensures requester possesses private key
   - Validates CSR structure and format

3. **Certificate Verification Chain**
   - All certificates can be verified against CA certificate
   - Public keys in certificates match private keys held by entities

4. **Audit Trail**
   - All issued certificates logged in `ca_database.json`
   - Serial numbers track each certificate
   - Issuance timestamps recorded

## Data Storage

### CA Database Schema (JSON)

```json
{
  "certificates": [
    {
      "serial_number": "123456789",
      "common_name": "ResourceA",
      "certificate": "-----BEGIN CERTIFICATE-----...",
      "issued_at": "2024-01-01T00:00:00"
    }
  ]
}
```

### File Locations

```
CertificateAuthority/
├── ca_private_key.pem        ← CA's private key
├── ca_certificate.pem        ← CA's certificate
└── ca_database.json          ← Certificate registry

ResourceA/
├── resourcea_private_key.pem ← Resource A's private key
├── resourcea_certificate.pem ← Signed certificate
└── ca_certificate.pem        ← CA cert for verification

Client/
├── client_private_key.pem    ← Client's private key
├── client_certificate.pem    ← Signed certificate
└── ca_certificate.pem        ← CA cert for verification
```

## Extending the System

### Adding New Components

1. Create new directory (e.g., `ResourceB/`)
2. Use `generate_csr()` from `CSR.py`
3. Submit CSR to CA via POST to `/ca/sign`
4. Save returned certificate and CA certificate

### Adding Features

**Certificate Revocation**:
- Add revocation list to CA database
- Implement CRL (Certificate Revocation List)
- Add `/ca/revoke` endpoint

**Authentication**:
- Add API keys for CA endpoints
- Implement mutual TLS
- Add user authentication

**Certificate Renewal**:
- Automatic renewal before expiration
- Renewal notifications
- Grace period handling

**Monitoring**:
- Certificate expiration tracking
- Audit log analysis
- Usage statistics

## Production Considerations

1. **Security**:
   - Encrypt private keys at rest
   - Use HSM for CA private key
   - Implement access controls
   - Use HTTPS for all communication

2. **Reliability**:
   - Use proper database (PostgreSQL, MySQL)
   - Implement backup and recovery
   - Add redundancy for CA
   - Monitor certificate status

3. **Scalability**:
   - Load balance CA requests
   - Cache CA certificate
   - Optimize database queries
   - Implement rate limiting

4. **Compliance**:
   - Follow industry standards (X.509, RFC 5280)
   - Implement audit logging
   - Meet regulatory requirements
   - Document procedures

## Dependencies

- **Flask**: Web framework for REST API
- **cryptography**: Certificate generation and signing
- **requests**: HTTP client for CSR submission

See `requirements.txt` for specific versions.

