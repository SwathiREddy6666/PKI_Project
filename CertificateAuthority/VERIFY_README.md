# Certificate Verification Endpoint

The CA now includes a certificate verification endpoint that validates certificates signed by the CA.

## Endpoint

```
POST /ca/verify
```

## Request Body Formats

### Format 1: Simple (Direct Certificate)

```json
{
  "certificate": "-----BEGIN CERTIFICATE-----\n...\n-----END CERTIFICATE-----\n"
}
```

### Format 2: Certificate Info Object

```json
{
  "certificate_info": {
    "certificate": "-----BEGIN CERTIFICATE-----\n...\n-----END CERTIFICATE-----\n",
    "common_name": "ResourceA",
    "expires_at": "2026-10-12T17:22:28.639896",
    "issued_at": "2025-10-12T17:22:28.639896",
    "serial_number": "595885215659799596035346543032269387824263909280"
  }
}
```

**Note**: Additional fields in `certificate_info` are optional and ignored. Only the `certificate` field is used for verification.

## Response

### Success Response (200)

```json
{
  "success": true,
  "verification": {
    "issuer_matches": true,
    "time_valid": true,
    "signature_valid": true,
    "in_database": true,
    "is_valid": true,
    "cryptographically_valid": true,
    "subject": "CN=ResourceA,O=Privacy and Security Project,L=San Francisco,ST=California,C=US",
    "issuer": "CN=Privacy and Security Root CA,O=Privacy and Security CA,L=San Francisco,ST=California,C=US",
    "not_valid_before": "2025-10-12T17:22:28",
    "not_valid_after": "2026-10-12T17:22:28",
    "serial_number": "595885215659799596035346543032269387824263909280",
    "database_check": {
      "common_name": "ResourceA",
      "issued_at": "2025-10-12T17:22:28.639896",
      "found_in_database": true
    }
  }
}
```

### Verification Fields

- **`issuer_matches`**: Certificate issuer matches CA subject (true/false)
- **`time_valid`**: Certificate is within validity period (true/false)
- **`signature_valid`**: CA signature on certificate is valid (true/false)
- **`in_database`**: Certificate found in CA database (true/false/null)
- **`is_valid`**: Overall validity (all checks must pass)
- **`cryptographically_valid`**: Cryptographic checks only (issuer, time, signature)
- **`subject`**: Certificate subject (who the certificate is for)
- **`issuer`**: Certificate issuer (who signed it)
- **`not_valid_before`**: Start of validity period
- **`not_valid_after`**: End of validity period
- **`serial_number`**: Certificate serial number
- **`database_check`**: Database lookup details (object)

### Error Response (400/500)

```json
{
  "success": false,
  "error": "Error message"
}
```

## Usage Examples

### Using curl

```bash
# Verify a certificate
curl -X POST http://localhost:5000/ca/verify \
  -H "Content-Type: application/json" \
  -d '{
    "certificate": "-----BEGIN CERTIFICATE-----\n...\n-----END CERTIFICATE-----\n"
  }'
```

### Using Python

```python
import requests

# Read certificate from file
with open('resourcea_certificate.pem', 'r') as f:
    cert = f.read()

# Verify the certificate
response = requests.post(
    'http://localhost:5000/ca/verify',
    json={'certificate': cert}
)

result = response.json()
if result['success']:
    verification = result['verification']
    if verification['is_valid']:
        print("✓ Certificate is valid!")
        print(f"  Subject: {verification['subject']}")
        print(f"  Valid until: {verification['not_valid_after']}")
    else:
        print("✗ Certificate is NOT valid")
        print(f"  Issuer matches: {verification['issuer_matches']}")
        print(f"  Time valid: {verification['time_valid']}")
        print(f"  Signature valid: {verification['signature_valid']}")
```

## Testing

Run the included test script:

```bash
cd CertificateAuthority
python test_verify.py
```

This will:
1. Test verification with an example certificate
2. Verify certificates issued by the CA
3. Test both request body formats

## Verification Logic

The verification performs **four checks**:

1. **Issuer Check**: Verifies the certificate's issuer matches the CA's subject
2. **Time Check**: Verifies the current time is within the certificate's validity period
3. **Signature Check**: Cryptographically verifies the CA's signature on the certificate
4. **Database Check**: Verifies the certificate exists in the CA's database (confirms the CA actually issued it)

**All four checks must pass** for the certificate to be considered fully valid.

### Validation Levels

- **`cryptographically_valid`**: Passes checks 1-3 (crypto checks only)
- **`is_valid`**: Passes all checks 1-4 (including database)

A certificate can be cryptographically valid but not issued by this CA (forged with stolen CA key, or issued before database tracking).

## Common Use Cases

### Verify a Certificate from Resource A

```python
import requests

# Get Resource A's certificate
with open('../ResourceA/resourcea_certificate.pem', 'r') as f:
    cert = f.read()

# Verify it
response = requests.post(
    'http://localhost:5000/ca/verify',
    json={'certificate': cert}
)

print(response.json())
```

### Verify Before Trusting

```python
def verify_before_trust(cert_pem):
    """Verify a certificate before using it"""
    response = requests.post(
        'http://localhost:5000/ca/verify',
        json={'certificate': cert_pem}
    )
    
    if response.status_code == 200:
        result = response.json()
        if result['success'] and result['verification']['is_valid']:
            return True
    return False

# Use it
cert = get_certificate_from_somewhere()
if verify_before_trust(cert):
    # Safe to use the certificate
    establish_connection(cert)
else:
    # Don't trust this certificate
    reject_connection()
```

## Integration with Resource A

Resource A can verify its own certificate:

```python
import requests

with open('resourcea_certificate.pem', 'r') as f:
    my_cert = f.read()

response = requests.post(
    'http://localhost:5000/ca/verify',
    json={'certificate': my_cert}
)

verification = response.json()['verification']
if not verification['is_valid']:
    print("My certificate is invalid! Need to renew.")
    # Trigger certificate renewal
```

## Notes

- Certificates must be in PEM format
- The verification only checks if the certificate was signed by THIS CA
- Expired certificates will fail the time_valid check
- Tampered certificates will fail the signature_valid check
- Certificates from other CAs will fail the issuer_matches check

