from flask import Blueprint, Response, request, stream_with_context
import requests

proxy_bp = Blueprint("proxy", __name__)

# Default DroidCam stream (change to your phone's IP)
DEFAULT_DROIDCAM_URL = "http://192.168.29.240:4747/video?640x480"

@proxy_bp.route('/video')
def proxy_video():
    """
    Streams the DroidCam video feed through Flask proxy.
    Usage:
        /video
        /video?url=http://192.168.29.240:4747/video?640x480
    """
    source_url = request.args.get("url", DEFAULT_DROIDCAM_URL)

    try:
        # Stream from DroidCam
        with requests.get(source_url, stream=True, timeout=5) as r:
            if r.status_code != 200:
                return f"Error: Unable to fetch from {source_url}", 502

            content_type = r.headers.get("Content-Type", "multipart/x-mixed-replace; boundary=--frame")
            print(content_type)

            # Proxy the stream directly
            return Response(
                stream_with_context(r.iter_content(chunk_size=4096)),
                content_type=content_type
            )

    except requests.RequestException as e:
        return f"Proxy error: {str(e)}", 500


@proxy_bp.route('/videosrc')
def proxy_video_src():
    from flask import jsonify
    return jsonify({"url": DEFAULT_DROIDCAM_URL})

@proxy_bp.route('/')
def proxy_index():
    return '''
    <h2>DroidCam Proxy</h2>
    <p>Use <a href="/video">/video</a> to view the stream.</p>
    <p>Or specify a custom URL: <code>/video?url=http://192.168.1.10:4747/video</code></p>
    '''
