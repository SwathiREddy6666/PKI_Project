# CORS Configuration for Flask Servers

Both Flask servers (Certificate Authority and Resource A) now have CORS enabled to allow requests from React development servers.

## ✅ Configured Servers

### 1. Certificate Authority (Port 5000)
- **File**: `CertificateAuthority/app.py`
- **Allows**: Requests from React frontends

### 2. Resource A (Port 5001)
- **File**: `ResourceA/resourcea.py`
- **Allows**: Requests from React frontends + video streaming

## 🌐 Allowed Origins

Both servers accept requests from:
- `http://localhost:3000` (Create React App default)
- `http://localhost:5173` (Vite default)
- `http://127.0.0.1:3000` (Alternative localhost)
- `http://127.0.0.1:5173` (Alternative localhost)

## 🔧 Configuration Details

### Allowed Methods
- `GET` - Retrieve data
- `POST` - Submit data (CSR, verification)
- `PUT` - Update resources
- `DELETE` - Delete resources
- `OPTIONS` - Preflight requests

### Allowed Headers
- `Content-Type` - For JSON requests
- `Authorization` - For authentication tokens

### Credentials
- `supports_credentials: True` - Allows cookies and authentication

## 📦 Installation

The `flask-cors` package is required:

```bash
pip install -r requirements.txt
```

Or install directly:
```bash
pip install flask-cors==4.0.0
```

## 💻 Code Implementation

### Certificate Authority (app.py)

```python
from flask_cors import CORS

app = Flask(__name__)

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
```

### Resource A (resourcea.py)

```python
from flask_cors import CORS

app = Flask(__name__)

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
```

## 🧪 Testing CORS

### From React Frontend

```javascript
// Fetch from Certificate Authority
fetch('http://localhost:5000/ca/certificate')
  .then(response => response.json())
  .then(data => console.log(data))
  .catch(error => console.error('Error:', error));

// Fetch from Resource A
fetch('http://localhost:5001/status')
  .then(response => response.json())
  .then(data => console.log(data))
  .catch(error => console.error('Error:', error));
```

### Using Axios

```javascript
import axios from 'axios';

// Certificate Authority
axios.get('http://localhost:5000/ca/certificate')
  .then(response => console.log(response.data))
  .catch(error => console.error('Error:', error));

// Resource A
axios.get('http://localhost:5001/status')
  .then(response => console.log(response.data))
  .catch(error => console.error('Error:', error));
```

### POST Request Example

```javascript
// Sign CSR
fetch('http://localhost:5000/ca/sign', {
  method: 'POST',
  headers: {
    'Content-Type': 'application/json',
  },
  body: JSON.stringify({
    csr: csrPemString,
    validity_days: 365
  })
})
  .then(response => response.json())
  .then(data => console.log(data))
  .catch(error => console.error('Error:', error));
```

## 🔍 Verify CORS is Working

### 1. Check Browser Console

Open Developer Tools → Console. You should NOT see errors like:
```
❌ Access to fetch at 'http://localhost:5000/...' from origin 'http://localhost:3000' 
   has been blocked by CORS policy
```

Instead, you should see successful requests:
```
✅ GET http://localhost:5000/ca/certificate 200 OK
```

### 2. Check Network Tab

- Open Developer Tools → Network
- Make a request to the Flask server
- Check the response headers for:
  - `Access-Control-Allow-Origin: http://localhost:3000`
  - `Access-Control-Allow-Methods: GET, POST, PUT, DELETE, OPTIONS`
  - `Access-Control-Allow-Headers: Content-Type, Authorization`

### 3. Test with curl

```bash
# Test preflight request (OPTIONS)
curl -X OPTIONS http://localhost:5000/ca/certificate \
  -H "Origin: http://localhost:3000" \
  -H "Access-Control-Request-Method: GET" \
  -v

# Test actual request
curl http://localhost:5000/ca/certificate \
  -H "Origin: http://localhost:3000" \
  -v
```

## 🔐 Production Considerations

### Current Setup (Development)
- ✅ Allows specific localhost origins
- ✅ Supports all common methods
- ✅ Allows credentials
- ⚠️ **Not suitable for production as-is**

### For Production

1. **Restrict Origins**:
   ```python
   "origins": [
       "https://yourdomain.com",
       "https://www.yourdomain.com"
   ]
   ```

2. **Use Environment Variables**:
   ```python
   import os
   
   ALLOWED_ORIGINS = os.getenv('ALLOWED_ORIGINS', 'http://localhost:3000').split(',')
   
   CORS(app, resources={
       r"/*": {
           "origins": ALLOWED_ORIGINS,
           ...
       }
   })
   ```

3. **Restrict Methods** (if needed):
   ```python
   "methods": ["GET", "POST"]  # Only allow specific methods
   ```

4. **Add Origin Validation**:
   ```python
   def validate_origin(origin):
       allowed = ['https://yourdomain.com']
       return origin in allowed
   
   CORS(app, origins=validate_origin)
   ```

## 🐛 Troubleshooting

### Still Getting CORS Errors?

1. **Restart Flask Servers**:
   ```bash
   # Stop servers (Ctrl+C)
   # Restart them
   python CertificateAuthority/app.py
   python ResourceA/resourcea.py
   ```

2. **Clear Browser Cache**:
   - Open DevTools
   - Right-click Refresh button
   - Select "Empty Cache and Hard Reload"

3. **Check Port Numbers**:
   - React dev server: `3000` or `5173`
   - Certificate Authority: `5000`
   - Resource A: `5001`

4. **Verify flask-cors is Installed**:
   ```bash
   pip list | grep -i flask-cors
   ```
   Should show: `flask-cors 4.0.0`

5. **Check Flask Output**:
   Look for CORS-related logs when making requests

### Common Errors

**Error**: `No 'Access-Control-Allow-Origin' header is present`
**Solution**: Server not restarted after adding CORS

**Error**: `The value of the 'Access-Control-Allow-Origin' header must not be '*'`
**Solution**: Use specific origins (already configured)

**Error**: `CORS policy: credentials mode is 'include'`
**Solution**: Set `supports_credentials: True` (already configured)

## 📊 Affected Endpoints

### Certificate Authority (Port 5000)

All endpoints now support CORS:
- `GET /` - Service information
- `GET /ca/certificate` - Get CA certificate
- `POST /ca/sign` - Sign CSR
- `POST /ca/verify` - Verify certificate
- `GET /ca/certificates` - List certificates
- `GET /health` - Health check

### Resource A (Port 5001)

All endpoints now support CORS:
- `GET /` - Service information
- `GET /status` - Certificate status
- `POST /renew` - Renew certificate
- `GET /viewer` - Video viewer
- `GET /proxy/` - Proxy info
- `GET /proxy/video` - Video stream

## 🔄 Dynamic Origin Configuration

For more flexibility, you can use environment variables:

### .env file
```env
ALLOWED_ORIGINS=http://localhost:3000,http://localhost:5173,https://yourdomain.com
```

### Load in Flask
```python
from dotenv import load_dotenv
import os

load_dotenv()

origins = os.getenv('ALLOWED_ORIGINS', 'http://localhost:3000').split(',')

CORS(app, resources={
    r"/*": {
        "origins": origins,
        "methods": ["GET", "POST", "PUT", "DELETE", "OPTIONS"],
        "allow_headers": ["Content-Type", "Authorization"],
        "supports_credentials": True
    }
})
```

## ✅ Verification Checklist

- [x] `flask-cors` installed
- [x] CORS configured in Certificate Authority
- [x] CORS configured in Resource A
- [x] Allows `localhost:3000` (Create React App)
- [x] Allows `localhost:5173` (Vite)
- [x] Allows POST requests for CSR submission
- [x] Allows credentials
- [x] Allows necessary headers

## 📚 Additional Resources

- [Flask-CORS Documentation](https://flask-cors.readthedocs.io/)
- [MDN CORS Guide](https://developer.mozilla.org/en-US/docs/Web/HTTP/CORS)
- [CORS Policy Explanation](https://web.dev/cross-origin-resource-sharing/)

---

**Your Flask servers are now configured to work with React frontends!** 🎉

