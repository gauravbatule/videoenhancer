"""
Synthrex Edit — Web Application Server
========================================
Flask server providing REST API for video enhancement
with real-time progress tracking and ETA estimation.
"""

import os
import sys
import uuid
from flask import Flask, request, jsonify, send_file, send_from_directory
from flask_cors import CORS
from werkzeug.utils import secure_filename

from setup_ffmpeg import get_ffmpeg_path, download_ffmpeg
from enhancer import VideoEnhancer, PRESETS, probe_video

# ── App ──
app = Flask(__name__, static_folder="static")
CORS(app)

BASE = os.path.dirname(os.path.abspath(__file__))
UPLOAD = os.path.join(BASE, "uploads")
OUTPUT = os.path.join(BASE, "outputs")
os.makedirs(UPLOAD, exist_ok=True)
os.makedirs(OUTPUT, exist_ok=True)

ALLOWED = {'mp4','avi','mkv','mov','wmv','flv','webm','mpg','mpeg','m4v','3gp','ts','mts'}

enhancer = None

def get_eng():
    global enhancer
    if enhancer is None:
        enhancer = VideoEnhancer()
    return enhancer

def allowed(fn):
    return '.' in fn and fn.rsplit('.',1)[1].lower() in ALLOWED


# ── Static ──
@app.route("/")
def index(): return send_from_directory("static", "index.html")

@app.route("/static/<path:f>")
def static_file(f): return send_from_directory("static", f)


# ── API ──
@app.route("/api/presets")
def api_presets():
    out = {}
    for k, p in PRESETS.items():
        out[k] = {
            "name": p["name"],
            "description": p["description"],
            "tags": p.get("tags", []),
        }
    return jsonify(out)


@app.route("/api/upload", methods=["POST"])
def api_upload():
    if "video" not in request.files:
        return jsonify({"error": "No video file"}), 400
    f = request.files["video"]
    if not f.filename or not allowed(f.filename):
        return jsonify({"error": "Unsupported format"}), 400
    
    jid = str(uuid.uuid4())[:8]
    safe = secure_filename(f.filename)
    inp_name = f"{jid}_{safe}"
    inp_path = os.path.join(UPLOAD, inp_name)
    f.save(inp_path)
    
    try:
        info = probe_video(inp_path)
    except Exception as e:
        os.remove(inp_path)
        return jsonify({"error": str(e)}), 400
    
    return jsonify({"job_id": jid, "filename": safe, "input_path": inp_name, "info": info})


@app.route("/api/enhance", methods=["POST"])
def api_enhance():
    d = request.get_json()
    if not d: return jsonify({"error": "No data"}), 400
    
    jid = d.get("job_id")
    inp_name = d.get("input_path")
    preset = d.get("preset", "cinematic")
    
    if not jid or not inp_name: return jsonify({"error": "Missing params"}), 400
    if preset not in PRESETS: return jsonify({"error": "Unknown preset"}), 400
    
    inp = os.path.join(UPLOAD, inp_name)
    if not os.path.exists(inp): return jsonify({"error": "File not found"}), 404
    
    base = os.path.splitext(inp_name)[0]
    out_name = f"{base}_{preset}.mp4"
    out_path = os.path.join(OUTPUT, out_name)
    
    try:
        eng = get_eng()
        eng.enhance_async(inp, out_path, preset, jid)
    except Exception as e:
        return jsonify({"error": str(e)}), 500
    
    return jsonify({"job_id": jid, "status": "started", "output_filename": out_name})


@app.route("/api/progress/<jid>")
def api_progress(jid):
    return jsonify(get_eng().get_progress(jid))


@app.route("/api/download/<fn>")
def api_download(fn):
    p = os.path.join(OUTPUT, fn)
    if not os.path.exists(p): return jsonify({"error": "Not found"}), 404
    return send_file(p, as_attachment=True, download_name=fn, mimetype="video/mp4")


@app.route("/api/status")
def api_status():
    fp = get_ffmpeg_path()
    return jsonify({"server": "ok", "ffmpeg": fp is not None, "ffmpeg_path": fp, "presets": len(PRESETS)})


# ── Main ──
if __name__ == "__main__":
    print()
    print("  ╔════════════════════════════════════════╗")
    print("  ║   Synthrex Edit — Video Enhancement    ║")
    print("  ╚════════════════════════════════════════╝")
    
    fp = get_ffmpeg_path()
    if not fp:
        print("  ⚠ FFmpeg not found, downloading...")
        fp = download_ffmpeg()
        if not fp:
            print("  ✗ FFmpeg setup failed."); sys.exit(1)
    
    print(f"  FFmpeg:  {fp}")
    print(f"  Presets: {len(PRESETS)}")
    print(f"  Server:  http://localhost:5000")
    print()
    
    app.run(host="0.0.0.0", port=5000, debug=False)
