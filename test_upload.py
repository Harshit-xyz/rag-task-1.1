"""Quick test script to upload a PDF and see the actual error."""
import sys
sys.stdout.reconfigure(encoding='utf-8')

import urllib.request
import urllib.error

boundary = "----TestBoundary123"

with open("test_document.pdf", "rb") as f:
    file_data = f.read()

body = b""
body += ("--" + boundary + "\r\n").encode()
body += b'Content-Disposition: form-data; name="file"; filename="test_document.pdf"\r\n'
body += b"Content-Type: application/pdf\r\n\r\n"
body += file_data
body += ("\r\n--" + boundary + "--\r\n").encode()

req = urllib.request.Request(
    "http://localhost:8000/api/v1/sources/upload",
    data=body,
    method="POST",
)
req.add_header("Content-Type", f"multipart/form-data; boundary={boundary}")

try:
    resp = urllib.request.urlopen(req)
    print("Status:", resp.status)
    print("Body:", resp.read().decode())
except urllib.error.HTTPError as e:
    print("Status:", e.code)
    print("Body:", e.read().decode())
