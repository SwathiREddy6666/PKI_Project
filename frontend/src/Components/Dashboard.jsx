import React, { useEffect, useState } from "react";

/**
 * WILL VIDEO STREAMING WORK?
 * 
 * Out of the box, <video src="http://localhost:5001/video" /> will NOT work as intended for a DroidCam stream.
 * The DroidCam proxy endpoint at /proxy/video (see backend) returns an MJPEG stream
 * ('multipart/x-mixed-replace'), but the HTML5 <video> element does NOT support MJPEG streams directly.
 *
 * Solution: To actually show the streaming video, use an <img> tag with the MJPEG stream as its src,
 * or use a specialized video player that can handle MJPEG, or leverage a <canvas> and draw frames from MJPEG.
 * 
 * For demonstration, we will show an <img> for MJPEG streaming, which works with the DroidCam proxy!
 */

export default function Dashboard() {
  const [certs, setCerts] = useState([]);
  const [loading, setLoading] = useState(false);
  const [error, setError] = useState(null);
  const [verifyStatus, setVerifyStatus] = useState(null);
  const [videoUrl, setVideoUrl] = useState(null);
  const [streamActive, setStreamActive] = useState(false);

  useEffect(() => {
    fetchCertificates();
  }, []);

  async function fetchCertificates() {
    setLoading(true);
    setError(null);
    try {
      const res = await fetch("http://localhost:5000/ca/certificates");
      if (!res.ok) throw new Error("Failed to fetch certificates");
      const data = await res.json();
      setCerts(data.certificates);
    } catch (err) {
      setError(err.message);
    }
    setLoading(false);
  }

  async function verifyCertificates() {
    if (!certs[0]) return;
    setError(null);
    setVerifyStatus("verifying");

    try {
      const res = await fetch("http://localhost:5000/ca/verify", {
        method: "POST",
        headers: { "Content-Type": "application/json" },
        body: JSON.stringify({ certificate: certs[0].certificate }),
      });

      if (res.ok) {
        setVerifyStatus("success");
        setStreamActive(true);
        // Use proper proxy path for the MJPEG stream for <img>
        const videoSrc = await fetch("http://localhost:5001/proxy/videosrc");
        const videoSrcData = await videoSrc.json();
        console.log(videoSrcData);
        setVideoUrl(videoSrcData.url);
      } else {
        setVerifyStatus("failed");
        setError("Verification failed");
      }
    } catch (err) {
      setError(err.message);
      setVerifyStatus("failed");
    }
  }

  return (
    <div className="min-h-screen bg-gray-50 p-4 sm:p-6 md:p-10 font-sans">
      <h1 className="text-2xl sm:text-3xl font-semibold text-gray-900 mb-6 text-center sm:text-left">
        Certificate Authority Dashboard
      </h1>

      {/* Buttons */}
      <div className="flex flex-col sm:flex-row gap-3 mb-6 justify-center sm:justify-start">
        <button
          className="px-4 py-2 bg-blue-600 text-white rounded shadow hover:bg-blue-700 transition disabled:opacity-50"
          onClick={fetchCertificates}
          disabled={loading}
        >
          {loading ? "Refreshing..." : "Refresh Certificates"}
        </button>
        <button
          className="px-4 py-2 bg-green-600 text-white rounded shadow hover:bg-green-700 transition"
          onClick={verifyCertificates}
        >
          Verify CA
        </button>

        
      </div>

      {/* Status / Error */}
      {error && (
        <div className="bg-red-100 text-red-800 p-3 rounded mb-4 text-center sm:text-left">
          {error}
        </div>
      )}
      {verifyStatus === "verifying" && (
        <div className="text-blue-600 mb-3 text-center sm:text-left">
          Verifying certificates...
        </div>
      )}
      {verifyStatus === "success" && (
        <div className="text-green-600 mb-3 text-center sm:text-left">
          Verification successful! Streaming video below.
        </div>
      )}
      {verifyStatus === "failed" && (
        <div className="text-red-600 mb-3 text-center sm:text-left">
          Verification failed.
        </div>
      )}

      {/* Certificates Table */}
      <div className="bg-white shadow rounded overflow-x-auto mb-6">
        <table className="min-w-full text-sm divide-y divide-gray-200">
          <thead className="bg-gray-100">
            <tr>
              <th className="px-4 py-2 text-left font-medium text-gray-700">Common Name</th>
              <th className="px-4 py-2 text-left font-medium text-gray-700">ID</th>
              <th className="px-4 py-2 text-left font-medium text-gray-700">Issued</th>
            </tr>
          </thead>
          <tbody className="divide-y divide-gray-100">
            {certs.length === 0 ? (
              <tr>
                <td colSpan="4" className="p-4 text-gray-400 text-center">
                  No certificates found
                </td>
              </tr>
            ) : (
              certs.map((c) => (
                <tr key={c.serial_number || c.id} className="hover:bg-gray-50">
                  <td className="px-4 py-2">{c.common_name}</td>
                  <td className="px-4 py-2">{c.serial_number || c.id}</td>
                  <td className="px-4 py-2">{c.issued_at}</td>
                </tr>
              ))
            )}
          </tbody>
        </table>
      </div>

      {/* Video Stream */}
      {streamActive && videoUrl && (
        <div className="bg-black rounded shadow overflow-hidden">
          <h2 className="text-white bg-gray-800 px-2 py-2 text-lg font-medium">
            Live Video Stream
          </h2>
          <img src={videoUrl} alt="DroidCam Feed" />

        </div>
      )}
    </div>
  );
}
