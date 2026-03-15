"""
System Test Script
Tests the CSR system by making API calls
"""

import requests
import time
import json

CA_URL = "http://localhost:5000"
RESOURCEA_URL = "http://localhost:5001"

def print_section(title):
    print(f"\n{'='*60}")
    print(f"{title}")
    print(f"{'='*60}\n")

def test_ca():
    """Test Certificate Authority endpoints"""
    print_section("Testing Certificate Authority")
    
    # Test root endpoint
    print("1. Testing CA root endpoint...")
    try:
        response = requests.get(f"{CA_URL}/")
        print(f"   Status: {response.status_code}")
        print(f"   Response: {json.dumps(response.json(), indent=2)}")
    except Exception as e:
        print(f"   ✗ Error: {e}")
        return False
    
    # Test CA certificate endpoint
    print("\n2. Testing CA certificate endpoint...")
    try:
        response = requests.get(f"{CA_URL}/ca/certificate")
        print(f"   Status: {response.status_code}")
        if response.status_code == 200:
            cert = response.json()['certificate']
            print(f"   ✓ CA Certificate retrieved (length: {len(cert)} bytes)")
    except Exception as e:
        print(f"   ✗ Error: {e}")
        return False
    
    # Test certificates list
    print("\n3. Testing certificates list endpoint...")
    try:
        response = requests.get(f"{CA_URL}/ca/certificates")
        print(f"   Status: {response.status_code}")
        if response.status_code == 200:
            data = response.json()
            print(f"   ✓ Issued certificates: {data['count']}")
            for cert in data['certificates']:
                print(f"      - {cert['common_name']} (Serial: {cert['serial_number']})")
    except Exception as e:
        print(f"   ✗ Error: {e}")
        return False
    
    # Test certificate verification endpoint
    print("\n4. Testing certificate verification endpoint...")
    try:
        # First check if there are any issued certificates
        response = requests.get(f"{CA_URL}/ca/certificates")
        if response.status_code == 200:
            data = response.json()
            if data['count'] > 0:
                # Verify the first certificate
                cert = data['certificates'][0]
                verify_response = requests.post(
                    f"{CA_URL}/ca/verify",
                    json={"certificate": cert['certificate']},
                    timeout=10
                )
                print(f"   Status: {verify_response.status_code}")
                if verify_response.status_code == 200:
                    verify_data = verify_response.json()
                    if verify_data['success']:
                        verification = verify_data['verification']
                        print(f"   ✓ Certificate verified: {verification['is_valid']}")
                        print(f"      - Subject: {verification['subject']}")
                    else:
                        print(f"   ✗ Verification failed: {verify_data.get('error')}")
            else:
                print(f"   ⚠ No certificates to verify yet")
    except Exception as e:
        print(f"   ✗ Error: {e}")
        return False
    
    print("\n✓ CA tests completed successfully!")
    return True

def test_resourcea():
    """Test Resource A endpoints"""
    print_section("Testing Resource A")
    
    # Test root endpoint
    print("1. Testing Resource A root endpoint...")
    try:
        response = requests.get(f"{RESOURCEA_URL}/")
        print(f"   Status: {response.status_code}")
        data = response.json()
        print(f"   Service: {data['service']}")
        print(f"   Certificate Status: {data['certificate_status']}")
    except Exception as e:
        print(f"   ✗ Error: {e}")
        return False
    
    # Test status endpoint
    print("\n2. Testing Resource A status endpoint...")
    try:
        response = requests.get(f"{RESOURCEA_URL}/status")
        print(f"   Status: {response.status_code}")
        if response.status_code == 200:
            data = response.json()
            print(f"   Certificate Status:")
            print(f"      - Has Certificate: {data['certificate_status']['has_certificate']}")
            print(f"   Files:")
            for file_name, exists in data['files'].items():
                status = "✓" if exists else "✗"
                print(f"      {status} {file_name}")
    except Exception as e:
        print(f"   ✗ Error: {e}")
        return False
    
    print("\n✓ Resource A tests completed successfully!")
    return True

def main():
    print("\n" + "="*60)
    print("Privacy and Security - CSR System Test")
    print("="*60)
    
    print("\nEnsure the following services are running:")
    print("  - Certificate Authority on http://localhost:5000")
    print("  - Resource A on http://localhost:5001")
    
    input("\nPress Enter to start testing...")
    
    # Wait a moment for services to be ready
    time.sleep(1)
    
    # Run tests
    ca_success = test_ca()
    time.sleep(1)
    resourcea_success = test_resourcea()
    
    # Summary
    print_section("Test Summary")
    print(f"Certificate Authority: {'✓ PASSED' if ca_success else '✗ FAILED'}")
    print(f"Resource A: {'✓ PASSED' if resourcea_success else '✗ FAILED'}")
    
    if ca_success and resourcea_success:
        print("\n✓ All tests passed!")
        return 0
    else:
        print("\n✗ Some tests failed!")
        return 1

if __name__ == '__main__':
    exit(main())

