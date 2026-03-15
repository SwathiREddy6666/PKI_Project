"""
Resource A - Endpoint that automatically generates CSR and requests certificate from CA
"""

import requests
import os
import sys
from flask import Flask, jsonify, render_template
from flask_cors import CORS

# Add parent directory to path to import CSR module
sys.path.append(os.path.join(os.path.dirname(__file__), '..', 'CertificateAuthority'))
from CSR import generate_csr

# Import video proxy blueprint
from video import proxy_bp

app = Flask(__name__)

# Enable CORS for React development servers
CORS(app, resources={
    r"/*": {
        "origins": [
            "http://localhost:3000",
            "http://localhost:5173",
            "http://127.0.0.1:3000",
            "http://127.0.0.1:5173"
        ],
        "methods": ["GET", "POST", "PUT", "DELETE", "OPTIONS"],
        "allow_headers": ["Content-Type", "Authorization"],
        "supports_credentials": True
    }
})

# Register video proxy blueprint
app.register_blueprint(proxy_bp, url_prefix='/proxy')

# Configuration
RESOURCE_NAME = "ResourceA"
CA_URL = "http://localhost:5000"
CERT_DIR = os.path.dirname(__file__)
PRIVATE_KEY_FILE = os.path.join(CERT_DIR, "resourcea_private_key.pem")
CERTIFICATE_FILE = os.path.join(CERT_DIR, "resourcea_certificate.pem")
CA_CERT_FILE = os.path.join(CERT_DIR, "ca_certificate.pem")

# Global status
certificate_status = {
    "has_certificate": False,
    "certificate_info": None,
    "error": None
}


def initialize_certificates():
    """Initialize certificates by generating CSR and requesting from CA"""
    global certificate_status
    
    print(f"\n{'='*60}")
    print(f"Initializing {RESOURCE_NAME} Certificates")
    print(f"{'='*60}\n")
    
    try:
        # Check if certificate already exists
        if os.path.exists(CERTIFICATE_FILE) and os.path.exists(PRIVATE_KEY_FILE):
            print(f"✓ Certificate already exists: {CERTIFICATE_FILE}")
            print(f"✓ Private key already exists: {PRIVATE_KEY_FILE}")
            certificate_status["has_certificate"] = True
            certificate_status["certificate_info"] = "Existing certificate loaded"
            return True
        
        # Step 1: Generate CSR and private key
        print("Step 1: Generating private key and CSR...")
        private_key_pem, csr_pem = generate_csr(
            common_name=RESOURCE_NAME,
            organization="Privacy and Security Project",
            country="US",
            state="California",
            locality="San Francisco"
        )
        print("✓ Private key and CSR generated")
        
        # Step 2: Save private key
        print("\nStep 2: Saving private key...")
        with open(PRIVATE_KEY_FILE, 'w') as f:
            f.write(private_key_pem)
        print(f"✓ Private key saved to: {PRIVATE_KEY_FILE}")
        
        # Step 3: Get CA certificate
        print("\nStep 3: Fetching CA certificate...")
        try:
            response = requests.get(f"{CA_URL}/ca/certificate", timeout=5)
            if response.status_code == 200:
                ca_cert = response.json()['certificate']
                with open(CA_CERT_FILE, 'w') as f:
                    f.write(ca_cert)
                print(f"✓ CA certificate saved to: {CA_CERT_FILE}")
            else:
                print(f"⚠ Could not fetch CA certificate: {response.status_code}")
        except requests.exceptions.RequestException as e:
            print(f"⚠ Could not connect to CA: {e}")
            print("  (You may need to start the CA server first)")
        
        # Step 4: Send CSR to CA for signing
        print("\nStep 4: Sending CSR to CA for signing...")
        response = requests.post(
            f"{CA_URL}/ca/sign",
            json={
                "csr": csr_pem,
                "validity_days": 365
            },
            timeout=10
        )
        
        if response.status_code == 200:
            result = response.json()
            certificate_pem = result['data']['certificate']
            
            # Save certificate
            with open(CERTIFICATE_FILE, 'w') as f:
                f.write(certificate_pem)
            
            print(f"✓ Certificate signed by CA")
            print(f"✓ Certificate saved to: {CERTIFICATE_FILE}")
            print(f"\nCertificate Details:")
            print(f"  Serial Number: {result['data']['serial_number']}")
            print(f"  Common Name: {result['data']['common_name']}")
            print(f"  Issued At: {result['data']['issued_at']}")
            print(f"  Expires At: {result['data']['expires_at']}")
            
            certificate_status["has_certificate"] = True
            certificate_status["certificate_info"] = result['data']
            
            print(f"\n{'='*60}")
            print(f"✓ {RESOURCE_NAME} Certificate Initialization Complete!")
            print(f"{'='*60}\n")
            return True
        else:
            error_msg = response.json().get('error', 'Unknown error')
            print(f"✗ Failed to get certificate signed: {error_msg}")
            certificate_status["error"] = error_msg
            return False
            
    except requests.exceptions.ConnectionError:
        error_msg = "Could not connect to CA server. Please ensure CA is running on http://localhost:5000"
        print(f"\n✗ {error_msg}")
        certificate_status["error"] = error_msg
        return False
    except Exception as e:
        error_msg = f"Error during certificate initialization: {str(e)}"
        print(f"\n✗ {error_msg}")
        certificate_status["error"] = error_msg
        return False


@app.route('/')
def index():
    """Root endpoint"""
    return jsonify({
        "service": RESOURCE_NAME,
        "status": "running",
        "certificate_status": certificate_status,
        "endpoints": {
            "GET /": "Service information",
            "GET /status": "Certificate status",
            "POST /renew": "Renew certificate",
            "GET /viewer": "Video viewer (HTML page)",
            "GET /proxy/": "Video proxy info",
            "GET /proxy/video": "Stream video (DroidCam proxy)"
        }
    })


@app.route('/status')
def status():
    """Get certificate status"""
    return jsonify({
        "service": RESOURCE_NAME,
        "certificate_status": certificate_status,
        "files": {
            "private_key": os.path.exists(PRIVATE_KEY_FILE),
            "certificate": os.path.exists(CERTIFICATE_FILE),
            "ca_certificate": os.path.exists(CA_CERT_FILE)
        }
    })


@app.route('/renew', methods=['POST'])
def renew_certificate():
    """Renew certificate by generating new CSR"""
    # Remove existing files
    if os.path.exists(CERTIFICATE_FILE):
        os.remove(CERTIFICATE_FILE)
    if os.path.exists(PRIVATE_KEY_FILE):
        os.remove(PRIVATE_KEY_FILE)
    
    # Re-initialize
    success = initialize_certificates()
    
    return jsonify({
        "success": success,
        "certificate_status": certificate_status
    }), 200 if success else 500


@app.route('/viewer')
def video_viewer():
    """Video stream viewer page"""
    return render_template('video_viewer.html')


if __name__ == '__main__':
    # Initialize certificates on startup
    initialize_certificates()
    
    print(f"\nStarting {RESOURCE_NAME} Server...")
    print(f"Server running on http://localhost:5001")
    print("\nAvailable endpoints:")
    print("  GET  /             - Service information")
    print("  GET  /status       - Certificate status")
    print("  POST /renew        - Renew certificate")
    print("  GET  /viewer       - Video viewer (HTML page)")
    print("  GET  /proxy/       - Video proxy info")
    print("  GET  /proxy/video  - Stream video (DroidCam proxy)")
    print("\nVideo streaming:")
    print("  Viewer:  http://localhost:5001/viewer")
    print("  Stream:  http://localhost:5001/proxy/video")
    print("  Custom:  http://localhost:5001/proxy/video?url=http://IP:PORT/video")
    
    app.run(host='0.0.0.0', port=5001, debug=True, use_reloader=False)

