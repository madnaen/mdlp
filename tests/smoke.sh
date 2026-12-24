#!/bin/sh
set -eu

TMPD=$(mktemp -d /tmp/mdlp_smoke_XXXXXX)
trap 'rm -rf "$TMPD"' EXIT

./mdlp --version | grep -q "mdlp 0.3.0"
./mdlp --help | grep -q "list-formats"

python3 - "$TMPD" <<'PY'
import os, json, subprocess, threading
from http.server import HTTPServer, SimpleHTTPRequestHandler
import sys

root = sys.argv[1]
www = os.path.join(root, "www")
os.makedirs(www, exist_ok=True)
payload = b"MDLP_MP4_DATA_" * 10000
with open(os.path.join(www, "clip.mp4"), "wb") as f:
    f.write(payload)
with open(os.path.join(www, "photo.jpg"), "wb") as f:
    f.write(b"\xff\xd8\xff\xe0" + b"JPEG" * 500)
with open(os.path.join(www, "video.html"), "w") as f:
    f.write('<html><head><meta property="og:title" content="Sample Video" /><meta property="og:video" content="http://127.0.0.1:18931/clip.mp4" /></head></html>')
with open(os.path.join(www, "photo.html"), "w") as f:
    f.write('<html><head><meta property="og:title" content="Sample Photo" /><meta property="og:image" content="http://127.0.0.1:18931/photo.jpg" /></head></html>')

class Quiet(SimpleHTTPRequestHandler):
    def __init__(self, *a, **kw):
        super().__init__(*a, directory=www, **kw)
    def log_message(self, *a): pass

srv = HTTPServer(("127.0.0.1", 18931), Quiet)
threading.Thread(target=srv.serve_forever, daemon=True).start()

mdlp = "./mdlp"

# 1. Direct -j metadata
d = json.loads(subprocess.check_output([mdlp, "http://127.0.0.1:18931/clip.mp4", "-j"], text=True))
assert d["platform"] == "direct" and d["output"] == "clip.mp4", d

# 2. Direct -F list formats
fmts = subprocess.check_output([mdlp, "http://127.0.0.1:18931/clip.mp4", "-F"], text=True)
assert "best" in fmts and "audio" in fmts, fmts

# 3. Direct download
out_mp4 = os.path.join(root, "out.mp4")
subprocess.check_call([mdlp, "http://127.0.0.1:18931/clip.mp4", "-o", out_mp4], stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL)
assert os.path.getsize(out_mp4) == len(payload)

# 4. Webpage og:video extraction
pg = json.loads(subprocess.check_output([mdlp, "http://127.0.0.1:18931/video.html", "-j"], text=True))
assert pg["title"] == "Sample Video" and pg["video"].endswith("/clip.mp4"), pg

# 5. Webpage og:image download (photo post fallback)
out_jpg = os.path.join(root, "out.jpg")
subprocess.check_call([mdlp, "http://127.0.0.1:18931/photo.html", "-o", out_jpg], stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL)
assert os.path.getsize(out_jpg) == 2004

srv.shutdown()
print("All 5 mdlp smoke tests passed!")
PY
