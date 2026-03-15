"""
Test script for certificate verification endpoint
"""

import requests
import json

CA_URL = "http://localhost:5000"

def test_verification_with_example():
    """Test verification with the example certificate provided"""
    
    # Your example certificate
    certificate_info = {
        "certificate": "-----BEGIN CERTIFICATE-----\nMIIEpzCCAo+gAwIBAgIUaGBqzd3VY0xziaEgbNQ2tvfwz6AwDQYJKoZIhvcNAQEL\nBQAwgYMxCzAJBgNVBAYTAlVTMRMwEQYDVQQIDApDYWxpZm9ybmlhMRYwFAYDVQQH\nDA1TYW4gRnJhbmNpc2NvMSAwHgYDVQQKDBdQcml2YWN5IGFuZCBTZWN1cml0eSBD\nQTElMCMGA1UEAwwcUHJpdmFjeSBhbmQgU2VjdXJpdHkgUm9vdCBDQTAeFw0yNTEw\nMTIxNzIyMjhaFw0yNjEwMTIxNzIyMjhaMHUxCzAJBgNVBAYTAlVTMRMwEQYDVQQI\nDApDYWxpZm9ybmlhMRYwFAYDVQQHDA1TYW4gRnJhbmNpc2NvMSUwIwYDVQQKDBxQ\ncml2YWN5IGFuZCBTZWN1cml0eSBQcm9qZWN0MRIwEAYDVQQDDAlSZXNvdXJjZUEw\nggEiMA0GCSqGSIb3DQEBAQUAA4IBDwAwggEKAoIBAQCmMnlz7ZdiVz06P6cZk9oI\nHFBzXOFzhwM44ShIWiLG8xKXW9+bqRwHkDbBzirugs+aWvY15A4bIzc36RAys14R\nmDEU16BPWz2/XXRMVj1UINV11pCW7eCMtHrgmYZ9wbKZ8Iv8MaCBBDOxYVNVHeVW\nTqf9UupJ7oUQ+STKrLk3PhyWXAphtMieV3enf846TqHG64ZhzQAKx8dNEDg4Hw9P\nrlinkDSdXyLsq6AvEAqpBYtAX9Q6a3aL3PcIkluH4IPzHsXcik3qXp4ScQNaCx5a\nrv0u3zr6MWu74pSnjjh2FfhBOsQQs9Fu/4/qEdXMpOZyHOd1tODeBD8IStZIZjmF\nAgMBAAGjIDAeMAwGA1UdEwEB/wQCMAAwDgYDVR0PAQH/BAQDAgWgMA0GCSqGSIb3\nDQEBCwUAA4ICAQAOwxVhjWAE9lcsFPVmk6Mhb/Q2uQrLuQgZhTzYX4wUnhk0RPWK\nh8ByWho40Sr+XcerYeXGjWAWRUyYSOJc4cTLYmJgMHgFRYxJgCZtDNmGzPH81N4P\nbZeXDdtNu+wxMomQurqazAwzzGydQkF2dAl9NWY2jSGzgJ76ts4sPkQjUf6lT7oc\nhoN8lHlB7cyR/E1RMeS4LyijJZemnXwF3FKESiLz9HVCNll1q+Q04Q+I4fEtvWA3\nUyOfRBuz9kH17LvefXzHZxZkRf0otLDTvTORRxD0Q3t/WTc83nQCdXJDVWF0XiYA\nzA3QlV4gNyZimZm5FqXIBj+rkWAZtp+dMtb8vRUqFMtGXW7tlp4fBMkUCf5fEiFv\n+/enN5lIIZ/6T630G677qnbxAYHx1R3+thBPTiQgHAEaV+aJSDeWWewX4fKKJwjw\nEvb4wBLkOcwRg9LHIb9yfd9wBkslpETIXOepruQSuh1OsT9NvzrW9q8ZtNxBy63u\nM2upQEMKRM0fkSlms+FCC3lp29IW6J5XdEB2ZTvcocaeOMLr1NPFaFIbfJ69KWJz\nKBRE3H5xWf9IuDdG4AoSUC65ikQZsfSYDla33+6KiU6SWLxJ3fv2egeItZxzKHaC\n/7yrBgx41WGvmGZ/j/ZsK/Q4Kdol26Z7q3urbBSJg9/UduWnrOOuSrNFSg==\n-----END CERTIFICATE-----\n",
        "common_name": "ResourceA",
        "expires_at": "2026-10-12T17:22:28.639896",
        "issued_at": "2025-10-12T17:22:28.639896",
        "serial_number": "595885215659799596035346543032269387824263909280"
    }
    
    print("=" * 60)
    print("Testing Certificate Verification")
    print("=" * 60)
    print("\nVerifying certificate for: ResourceA")
    print("Serial Number:", certificate_info["serial_number"])
    
    try:
        # Test with certificate_info wrapper
        response = requests.post(
            f"{CA_URL}/ca/verify",
            json={"certificate_info": certificate_info},
            timeout=10
        )
        
        print(f"\nResponse Status: {response.status_code}")
        result = response.json()
        
        if result.get("success"):
            verification = result["verification"]
            print("\n✓ Verification completed!")
            print("\nResults:")
            print(f"  Valid: {'✓ YES' if verification['is_valid'] else '✗ NO'}")
            print(f"  Issuer Matches: {'✓' if verification['issuer_matches'] else '✗'}")
            print(f"  Time Valid: {'✓' if verification['time_valid'] else '✗'}")
            print(f"  Signature Valid: {'✓' if verification['signature_valid'] else '✗'}")
            print(f"\nCertificate Details:")
            print(f"  Subject: {verification['subject']}")
            print(f"  Issuer: {verification['issuer']}")
            print(f"  Valid From: {verification['not_valid_before']}")
            print(f"  Valid Until: {verification['not_valid_after']}")
            print(f"  Serial Number: {verification['serial_number']}")
        else:
            print(f"\n✗ Verification failed: {result.get('error')}")
        
        return result
        
    except requests.exceptions.ConnectionError:
        print("\n✗ Could not connect to CA server")
        print(f"   Please ensure CA is running on {CA_URL}")
        return None
    except Exception as e:
        print(f"\n✗ Error: {e}")
        return None


def test_verification_simple_format():
    """Test verification with simple certificate format"""
    
    print("\n\n" + "=" * 60)
    print("Testing Simple Certificate Format")
    print("=" * 60)
    
    # Get a certificate from the CA's issued certificates
    try:
        response = requests.get(f"{CA_URL}/ca/certificates", timeout=5)
        if response.status_code == 200:
            certs = response.json()
            if certs['count'] > 0:
                # Get the first certificate
                first_cert = certs['certificates'][0]
                cert_pem = first_cert['certificate']
                
                print(f"\nVerifying certificate for: {first_cert['common_name']}")
                
                # Test with simple certificate format
                response = requests.post(
                    f"{CA_URL}/ca/verify",
                    json={"certificate": cert_pem},
                    timeout=10
                )
                
                print(f"\nResponse Status: {response.status_code}")
                result = response.json()
                
                if result.get("success"):
                    verification = result["verification"]
                    print("\n✓ Verification completed!")
                    print(f"  Valid: {'✓ YES' if verification['is_valid'] else '✗ NO'}")
                    print(f"  Subject: {verification['subject']}")
                else:
                    print(f"\n✗ Verification failed: {result.get('error')}")
            else:
                print("\n⚠ No certificates issued yet")
        else:
            print(f"\n✗ Failed to get certificates: {response.status_code}")
    
    except requests.exceptions.ConnectionError:
        print("\n✗ Could not connect to CA server")
        print(f"   Please ensure CA is running on {CA_URL}")
    except Exception as e:
        print(f"\n✗ Error: {e}")


if __name__ == "__main__":
    print("\n" + "#" * 60)
    print("# Certificate Verification Test Suite")
    print("#" * 60)
    print("\nEnsure the CA server is running on http://localhost:5000")
    
    input("\nPress Enter to start testing...")
    
    # Test with the example certificate
    test_verification_with_example()
    
    # Test with simple format using actual issued certificates
    test_verification_simple_format()
    
    print("\n\n" + "=" * 60)
    print("Testing Complete!")
    print("=" * 60)

