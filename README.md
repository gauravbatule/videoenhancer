# Synthrex Edit — Professional Video Enhancement

Synthrex Edit is a web-based video enhancement application that transforms any video into cinema-grade quality using FFmpeg. It offers professional color grading, noise reduction, and multiple processing presets through a clean browser interface.

---

## Features

- **Browser-based interface** — upload, configure, and download entirely in the browser; no desktop software required.
- **7 enhancement presets** — from intelligent auto-analysis to master-grade archival encoding (see [Presets](#presets)).
- **Real-time progress tracking** — live percentage, stage labels, and ETA during processing.
- **Advanced FFmpeg pipeline** — deband, temporal noise reduction, three-way color grading, tone-mapping curves, per-channel gamma, detail enhancement, unsharp-mask sharpening, vignette, and film grain.
- **Broadcast-legal signal clamping** — optional EBU/SMPTE level enforcement for the *Broadcast Studio* preset.
- **High-quality audio re-encoding** — loudness normalization (EBU R128, −16 LUFS) via `aac` at 256 kbps.
- **Automatic FFmpeg setup** — downloads a static Windows FFmpeg build on first run if FFmpeg is not already available.

---

## Project Structure

```
videoenhancer/
├── app.py            # Flask server — REST API and static file serving
├── enhancer.py       # Enhancement engine — presets, filter builder, VideoEnhancer class
├── setup_ffmpeg.py   # FFmpeg auto-download and path detection
├── requirements.txt  # Python dependencies
└── static/
    ├── index.html    # Single-page frontend
    ├── style.css     # UI styles
    └── app.js        # Frontend logic (upload, polling, download)
```

---

## Presets

| Key | Name | Description |
|-----|------|-------------|
| `auto` | Auto (Recommended) | Analyses the source video and selects optimal settings automatically. Best for most videos. |
| `cinematic` | Cinematic Film | Hollywood-style warm golden tones, deep shadow detail, filmic contrast, and organic grain. |
| `iphone_pro` | iPhone Cinema | Apple Deep Fusion–inspired processing: natural colours, computational sharpness, excellent dynamic range. |
| `vivid_hdr` | Vivid HDR+ | Expanded dynamic range with punchy, vibrant colours and adaptive tone-mapping. |
| `moody_noir` | Moody Noir | Dark, atmospheric aesthetic with crushed blacks, teal-orange colour separation, and lifted shadows. |
| `broadcast` | Broadcast Studio | EBU/SMPTE colour accuracy, heavy noise reduction, legal signal levels, and perfect skin reproduction. |
| `master_grade` | Master Grade | Maximum-fidelity encoding with reference-grade quality for archival and professional delivery. |

---

## Requirements

- Python 3.9+
- FFmpeg (downloaded automatically on Windows if not found in `PATH`)

---

## Installation

```bash
# 1. Clone the repository
git clone https://github.com/gauravbatule/videoenhancer.git
cd videoenhancer

# 2. Install Python dependencies
pip install -r requirements.txt

# 3. (Optional) Install FFmpeg system-wide
#    Windows: The app downloads FFmpeg automatically on first run.
#    macOS:   brew install ffmpeg
#    Linux:   sudo apt install ffmpeg
```

---

## Running the Application

```bash
python app.py
```

The server starts on **http://localhost:5000**. Open that URL in your browser to use the application.

On the first run on Windows, FFmpeg is downloaded automatically into `ffmpeg_bin/` if it is not already present in `PATH`.

---

## Usage

1. **Import footage** — drag and drop a video file onto the upload zone or click *browse files*. Supported formats: MP4, MKV, AVI, MOV, WMV, FLV, WEBM, MPG/MPEG, M4V, 3GP, TS, MTS.
2. **Review analysis** — the app displays resolution, duration, frame rate, codec, bitrate, and colour space.
3. **Choose a preset** — pick the enhancement profile that suits your creative vision.
4. **Enhance** — click *Enhance Now*. A live progress bar shows the current stage and estimated time remaining.
5. **Download** — once processing is complete, click *Download* to save the enhanced video.

---

## REST API

All endpoints are served under the same Flask application.

| Method | Path | Description |
|--------|------|-------------|
| `GET` | `/` | Serves the frontend (`index.html`). |
| `GET` | `/api/presets` | Returns available presets (name, description, tags). |
| `POST` | `/api/upload` | Uploads a video file. Returns `job_id`, `filename`, `input_path`, and video `info`. |
| `POST` | `/api/enhance` | Starts enhancement. Body: `{ job_id, input_path, preset }`. Returns `job_id` and `output_filename`. |
| `GET` | `/api/progress/<job_id>` | Polls enhancement progress. Returns `status`, `percent`, `stage`, and `eta`. |
| `GET` | `/api/download/<filename>` | Downloads the enhanced output file. |
| `GET` | `/api/status` | Server health check — reports FFmpeg availability and preset count. |

### Example: upload and enhance

```bash
# Upload
curl -F "video=@my_clip.mp4" http://localhost:5000/api/upload
# → {"job_id":"a1b2c3d4","filename":"my_clip.mp4","input_path":"a1b2c3d4_my_clip.mp4","info":{...}}

# Start enhancement
curl -X POST http://localhost:5000/api/enhance \
  -H "Content-Type: application/json" \
  -d '{"job_id":"a1b2c3d4","input_path":"a1b2c3d4_my_clip.mp4","preset":"cinematic"}'
# → {"job_id":"a1b2c3d4","status":"started","output_filename":"a1b2c3d4_my_clip_cinematic.mp4"}

# Poll progress
curl http://localhost:5000/api/progress/a1b2c3d4
# → {"status":"processing","percent":42.5,"stage":"Color grading...","eta":18}

# Download when complete
curl -O http://localhost:5000/api/download/a1b2c3d4_my_clip_cinematic.mp4
```

---

## How the Enhancement Pipeline Works

Each video passes through a multi-stage FFmpeg filter chain before being re-encoded:

1. **Deband** — removes banding artifacts early in the pipeline.
2. **Noise reduction** (`hqdn3d`) — temporal and spatial denoising; strength varies per preset.
3. **Signal clamping** — optional broadcast-legal level enforcement.
4. **Auto levels** — gentle histogram normalisation via `colorlevels`.
5. **Colour temperature** — warm, neutral-warm, or cool cast applied via `colorbalance`.
6. **Contrast curve** — preset-specific S-curve tone mapping using FFmpeg `curves`.
7. **Per-channel gamma** — precise colour science via the `eq` filter.
8. **Three-way colour grade** — independent shadow, midtone, and highlight tinting.
9. **Skin tone smoothing** — selective hue processing where applicable.
10. **Detail enhancement** — local contrast boost using a large-radius unsharp mask.
11. **Sharpening** — unsharp mask with preset-tuned strength and radius.
12. **Vignette** — subtle edge darkening where applicable.
13. **Film grain** — organic texture added via the `noise` filter where applicable.

Output is encoded with H.264 (`libx264`) using advanced parameters: variance adaptive quantisation, psychovisual optimisation (`psy-rd`), UMH motion estimation, and sub-pixel quality level 9.

---

## License

This project is provided as-is. See the repository for any licence information.
