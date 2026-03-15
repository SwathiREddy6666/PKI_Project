"""
Certificate Authority Flask Server
Provides REST API endpoints for CSR processing
"""

from flask import Flask, request, jsonify
from flask_cors import CORS
from CSR import CertificateAuthority
from verify import verify_certificate
import os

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

# Initialize Certificate Authority
ca = CertificateAuthority()

@app.route('/')
def index():
    """Root endpoint"""
    return jsonify({
        "service": "Certificate Authority",
        "status": "running",
        "endpoints": {
            "GET /": "Service information",
            "GET /ca/certificate": "Get CA certificate",
            "POST /ca/sign": "Submit CSR for signing",
            "GET /ca/certificates": "List all issued certificates",
            "POST /ca/verify": "Verify certificate"
        }
    })

@app.route('/ca/certificate', methods=['GET'])
def get_ca_certificate():
    """Return the CA's certificate"""
    try:
        ca_cert = ca.get_ca_certificate()
        return jsonify({
            "success": True,
            "certificate": ca_cert
        }), 200
    except Exception as e:
        return jsonify({
            "success": False,
            "error": str(e)
        }), 500

@app.route('/ca/sign', methods=['POST'])
def sign_csr():
    """
    Sign a Certificate Signing Request
    
    Expected JSON body:
    {
        "csr": "PEM-encoded CSR",
        "validity_days": 365 (optional)
    }
    """
    try:
        data = request.get_json()
        
        if not data or 'csr' not in data:
            return jsonify({
                "success": False,
                "error": "CSR is required in request body"
            }), 400
        
        csr_pem = data['csr']
        validity_days = data.get('validity_days', 365)
        
        # Process CSR and sign certificate
        result = ca.process_csr(csr_pem, validity_days)
        
        return jsonify({
            "success": True,
            "message": "Certificate signed successfully",
            "data": result
        }), 200
        
    except ValueError as e:
        return jsonify({
            "success": False,
            "error": f"Invalid CSR: {str(e)}"
        }), 400
    except Exception as e:
        return jsonify({
            "success": False,
            "error": str(e)
        }), 500

@app.route('/ca/certificates', methods=['GET'])
def list_certificates():
    """List all issued certificates"""
    try:
        certificates = ca.list_certificates()
        return jsonify({
            "success": True,
            "count": len(certificates),
            "certificates": certificates
        }), 200
    except Exception as e:
        return jsonify({
            "success": False,
            "error": str(e)
        }), 500

@app.route('/ca/verify', methods=['POST'])
def verify_cert():
    """
    Verify a certificate
    
    Expected JSON body:
    {
        "certificate": "PEM-encoded certificate"
    }
    
    OR
    
    {
        "certificate_info": {
            "certificate": "PEM-encoded certificate",
            ...other fields (optional)
        }
    }
    """
    try:
        data = request.get_json()
        
        if not data:
            return jsonify({
                "success": False,
                "error": "Request body is required"
            }), 400
        
        # Handle both formats: direct certificate or certificate_info object
        if 'certificate_info' in data:
            cert_pem = data['certificate_info'].get('certificate')
        else:
            cert_pem = data.get('certificate')
        
        if not cert_pem:
            return jsonify({
                "success": False,
                "error": "Certificate is required in request body"
            }), 400
        
        # Load CA certificate
        ca_cert = ca.load_ca_certificate()
        
        # Verify the certificate (with database check)
        verification_result = verify_certificate(ca_cert, cert_pem, ca.ca_database_file)
        
        return jsonify({
            "success": True,
            "verification": verification_result
        }), 200
        
    except ValueError as e:
        return jsonify({
            "success": False,
            "error": f"Invalid certificate: {str(e)}"
        }), 400
    except Exception as e:
        return jsonify({
            "success": False,
            "error": str(e)
        }), 500

@app.route('/health', methods=['GET'])
def health_check():
    """Health check endpoint"""
    return jsonify({
        "status": "healthy",
        "ca_initialized": os.path.exists(ca.ca_cert_file)
    }), 200


if __name__ == '__main__':
    print("Starting Certificate Authority Server...")
    print(f"CA Certificate: {ca.ca_cert_file}")
    print(f"CA Database: {ca.ca_database_file}")
    print("\nAvailable endpoints:")
    print("  GET  /                  - Service information")
    print("  GET  /ca/certificate    - Get CA certificate")
    print("  POST /ca/sign           - Sign CSR")
    print("  POST /ca/verify         - Verify certificate")
    print("  GET  /ca/certificates   - List issued certificates")
    print("  GET  /health            - Health check")
    print("\nServer running on http://localhost:5000")
    
    app.run(host='0.0.0.0', port=5000, debug=True)

