# Video Proxy Integration with Resource A

Resource A now includes a video streaming proxy that allows you to stream DroidCam video feeds through a secure, certificate-protected endpoint.

## 🎯 Features

- **DroidCam Proxy**: Stream video from DroidCam app on your phone
- **Custom URLs**: Support for any video stream URL
- **Web Viewer**: Beautiful HTML interface for viewing streams
- **Certificate Protection**: Secured with CA-signed certificates
- **Blueprint Architecture**: Modular design using Flask Blueprints

## 📁 Files

```
ResourceA/
├── resourcea.py                    # Main Flask app (integrated)
├── video.py                        # Video proxy blueprint
└── templates/
    └── video_viewer.html           # Video viewer interface
```

## 🔗 Endpoints

### Certificate & Service Endpoints

- `GET /` - Service information (includes video endpoints)
- `GET /status` - Certificate and service status
- `POST /renew` - Renew certificate

### Video Endpoints

- `GET /viewer` - Video viewer web page (HTML)
- `GET /proxy/` - Video proxy information
- `GET /proxy/video` - Video stream proxy

## 🚀 Usage

### Quick Start

1. **Start Resource A**:
   ```bash
   cd ResourceA
   python resourcea.py
   ```

2. **Open Video Viewer**:
   - Go to: `http://localhost:5001/viewer`
   - Or visit: `http://localhost:5001/proxy/video` for raw stream

### Using DroidCam

#### Setup DroidCam

1. Install DroidCam app on your phone
2. Start the app
3. Note the IP address shown (e.g., `192.168.1.10`)
4. The default port is `4747`

#### Configure Default URL

Edit `video.py`:
```python
# Default DroidCam stream (change to your phone's IP)
DEFAULT_DROIDCAM_URL = "http://192.168.1.10:4747/video"
```

#### Use Custom URL

**Via Web Interface**:
- Open `http://localhost:5001/viewer`
- Enter custom URL in the input field
- Click "Load Stream"

**Via URL Parameter**:
```
http://localhost:5001/proxy/video?url=http://192.168.1.12:4747/video
```

## 🌐 API Examples

### Get Video Stream (Default)

```bash
curl http://localhost:5001/proxy/video
```

### Get Video Stream (Custom URL)

```bash
curl "http://localhost:5001/proxy/video?url=http://192.168.1.10:4747/video"
```

### Check Service Status

```bash
curl http://localhost:5001/
```

Response:
```json
{
  "service": "ResourceA",
  "status": "running",
  "certificate_status": { ... },
  "endpoints": {
    "GET /": "Service information",
    "GET /status": "Certificate status",
    "POST /renew": "Renew certificate",
    "GET /viewer": "Video viewer (HTML page)",
    "GET /proxy/": "Video proxy info",
    "GET /proxy/video": "Stream video (DroidCam proxy)"
  }
}
```

## 🎨 Video Viewer Features

The web viewer at `/viewer` provides:

- **Live Video Stream**: Real-time video display
- **Custom URL Input**: Enter any video stream URL
- **Stream Controls**:
  - Load Stream: Load custom URL
  - Use Default: Switch to default DroidCam URL
  - Refresh: Reload current stream
- **Certificate Status**: Shows current certificate information
- **Connection Status**: Live connection feedback
- **Responsive Design**: Works on desktop and mobile

## 🔧 Configuration

### Change Default DroidCam URL

Edit `ResourceA/video.py`:
```python
DEFAULT_DROIDCAM_URL = "http://YOUR_PHONE_IP:4747/video"
```

### Change Resource A Port

Edit `ResourceA/resourcea.py`:
```python
app.run(host='0.0.0.0', port=5001, debug=True, use_reloader=False)
```

### Adjust Stream Timeout

Edit `ResourceA/video.py`:
```python
with requests.get(source_url, stream=True, timeout=5) as r:
    # Change timeout value (in seconds)
```

## 🏗️ Architecture

### Flask Blueprint Integration

```python
# video.py - Blueprint definition
proxy_bp = Blueprint("proxy", __name__)

# resourcea.py - Blueprint registration
from video import proxy_bp
app.register_blueprint(proxy_bp, url_prefix='/proxy')
```

### URL Structure

```
http://localhost:5001/
├── /                      # Main service info
├── /status               # Certificate status
├── /renew                # Certificate renewal
├── /viewer               # Video viewer page
└── /proxy/               # Video proxy blueprint
    ├── /                 # Proxy info
    └── /video            # Video stream
        └── ?url=...      # Custom URL parameter
```

## 🔐 Security Features

- **Certificate Authentication**: All requests protected by CA-signed certificates
- **Request Validation**: Stream URLs validated before proxying
- **Error Handling**: Graceful handling of connection failures
- **Timeout Protection**: Prevents hanging connections

## 🧪 Testing

### Test Video Proxy

```bash
# Test default stream
curl http://localhost:5001/proxy/video

# Test custom stream
curl "http://localhost:5001/proxy/video?url=http://192.168.1.10:4747/video"

# Test proxy info page
curl http://localhost:5001/proxy/
```

### Test Web Viewer

Open in browser:
```
http://localhost:5001/viewer
```

### Test with Certificate Verification

```bash
# Verify Resource A's certificate
curl -X POST http://localhost:5000/ca/verify \
  -H "Content-Type: application/json" \
  -d @- << EOF
{
  "certificate": "$(cat ResourceA/resourcea_certificate.pem)"
}
EOF
```

## 🐛 Troubleshooting

### Video Stream Not Loading

**Problem**: Video viewer shows error message

**Solutions**:
1. Check DroidCam is running on your phone
2. Verify phone and computer are on same network
3. Confirm IP address in `DEFAULT_DROIDCAM_URL`
4. Check firewall settings
5. Try accessing DroidCam directly: `http://PHONE_IP:4747`

### Connection Timeout

**Problem**: Stream times out after 5 seconds

**Solution**: Increase timeout in `video.py`:
```python
with requests.get(source_url, stream=True, timeout=10) as r:
```

### Template Not Found

**Problem**: `/viewer` returns 404

**Solution**: Ensure `templates/` directory exists with `video_viewer.html`

### Blueprint Import Error

**Problem**: `ImportError: cannot import name 'proxy_bp'`

**Solution**: Verify `video.py` is in the same directory as `resourcea.py`

## 📊 Comparison: Before vs After

| Feature | Before | After |
|---------|--------|-------|
| Video Streaming | ❌ No | ✅ Yes |
| Web Viewer | ❌ No | ✅ Yes |
| DroidCam Support | ❌ No | ✅ Yes |
| Custom URLs | ❌ No | ✅ Yes |
| Modular Design | ⚠️ Monolithic | ✅ Blueprints |
| Certificate Protection | ✅ Yes | ✅ Yes |

## 🔄 How It Works

### Request Flow

```
User Browser
    ↓
GET /viewer
    ↓
Resource A (Flask)
    ↓
video_viewer.html
    ↓
<img src="/proxy/video">
    ↓
Video Proxy Blueprint
    ↓
DroidCam on Phone
    ↓
Video Stream → User
```

### Streaming Process

1. User requests `/proxy/video`
2. Blueprint extracts URL parameter (or uses default)
3. Opens connection to DroidCam
4. Streams data in chunks (4096 bytes)
5. Proxies data to user's browser
6. Stream continues until closed

## 🎓 Advanced Usage

### Embed in HTML

```html
<img src="http://localhost:5001/proxy/video" alt="Live Stream">
```

### Use in Video Player

```html
<video controls>
  <source src="http://localhost:5001/proxy/video" type="video/mp4">
</video>
```

### Stream Multiple Sources

```html
<!-- Camera 1 -->
<img src="/proxy/video?url=http://192.168.1.10:4747/video">

<!-- Camera 2 -->
<img src="/proxy/video?url=http://192.168.1.11:4747/video">
```

## 📝 Notes

- Video streams are not stored/recorded
- Stream quality depends on DroidCam settings
- Network latency affects stream performance
- Supports MJPEG and other streaming formats
- Certificate must be valid for streaming to work

## 🚀 Future Enhancements

- [ ] Multi-camera support
- [ ] Stream recording capability
- [ ] Motion detection
- [ ] Authentication per stream
- [ ] WebRTC support
- [ ] Stream quality controls
- [ ] Bandwidth monitoring

