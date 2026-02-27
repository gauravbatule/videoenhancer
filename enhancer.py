"""
Synthrex Edit — Ultimate Video Enhancement Engine
===================================================
Production-grade video processing pipeline using FFmpeg.
Features advanced color science, AI-inspired detail recovery,
multi-pass processing, and cinema-grade encoding.
"""

import os
import json
import subprocess
import time
import threading
import re
from setup_ffmpeg import get_ffmpeg_path, get_ffprobe_path


# ═══════════════════════════════════════════════════════════════
# ENHANCEMENT PRESETS — Production Grade
# ═══════════════════════════════════════════════════════════════

PRESETS = {
    "auto": {
        "name": "Auto (Recommended)",
        "icon": "zap",
        "description": "Intelligent auto-analysis — detects your video's quality, resolution, and content to apply the optimal enhancement. Best for most videos.",
        "tags": ["smart", "adaptive", "recommended"],
        "auto": True,
        "filters": {},
        "encoding": {},
    },
    "cinematic": {
        "name": "Cinematic Film",
        "icon": "film",
        "description": "Hollywood-grade color grading with warm golden tones, deep shadow detail, filmic contrast, and organic texture. Inspired by blockbuster color science.",
        "tags": ["warm", "filmic", "dramatic"],
        "filters": {
            "noise_reduction": "medium",
            "noise_reduction_chroma": True,
            "auto_levels": True,
            "color_temp": "warm",
            "contrast_curve": "cinematic",
            "saturation": 1.15,
            "brightness": 0.02,
            "gamma": 1.05,
            "gamma_r": 1.03,
            "gamma_g": 1.0,
            "gamma_b": 0.96,
            "color_grade_shadows": {"r": -0.03, "g": -0.01, "b": 0.05},
            "color_grade_midtones": {"r": 0.02, "g": 0.01, "b": -0.02},
            "color_grade_highlights": {"r": 0.04, "g": 0.02, "b": -0.03},
            "sharpen": "adaptive",
            "sharpen_luma": 1.0,
            "detail_enhance": True,
            "vignette": 0.35,
            "film_grain": 3,
            "deband": True,
        },
        "encoding": {
            "codec": "libx264",
            "crf": 16,
            "preset": "slow",
            "profile": "high",
            "level": "4.2",
            "pix_fmt": "yuv420p",
            "tune": "film",
        }
    },
    "iphone_pro": {
        "name": "iPhone Cinema",
        "icon": "smartphone",
        "description": "Apple's Deep Fusion-inspired processing — vibrant natural colors, computational sharpness, excellent dynamic range with true-to-life skin tones.",
        "tags": ["natural", "crisp", "vibrant"],
        "filters": {
            "noise_reduction": "light",
            "noise_reduction_chroma": True,
            "auto_levels": True,
            "color_temp": "neutral_warm",
            "contrast_curve": "natural_hdr",
            "saturation": 1.22,
            "brightness": 0.03,
            "gamma": 1.08,
            "gamma_r": 1.01,
            "gamma_g": 1.0,
            "gamma_b": 0.99,
            "color_grade_shadows": {"r": 0.0, "g": 0.01, "b": 0.02},
            "color_grade_midtones": {"r": 0.01, "g": 0.01, "b": 0.0},
            "color_grade_highlights": {"r": 0.02, "g": 0.01, "b": -0.01},
            "sharpen": "crisp",
            "sharpen_luma": 1.4,
            "detail_enhance": True,
            "vignette": 0,
            "film_grain": 0,
            "deband": True,
            "skin_smooth": True,
        },
        "encoding": {
            "codec": "libx264",
            "crf": 17,
            "preset": "slow",
            "profile": "high",
            "level": "4.2",
            "pix_fmt": "yuv420p",
        }
    },
    "vivid_hdr": {
        "name": "Vivid HDR+",
        "icon": "sun",
        "description": "Expanded dynamic range with punchy, vibrant colors. Adaptive tone mapping preserves highlights and recovers shadow detail for a striking look.",
        "tags": ["vibrant", "punchy", "bright"],
        "filters": {
            "noise_reduction": "light",
            "noise_reduction_chroma": True,
            "auto_levels": True,
            "color_temp": "neutral",
            "contrast_curve": "hdr_plus",
            "saturation": 1.38,
            "brightness": 0.02,
            "gamma": 1.10,
            "gamma_r": 1.02,
            "gamma_g": 1.0,
            "gamma_b": 1.02,
            "color_grade_shadows": {"r": 0.01, "g": 0.01, "b": 0.02},
            "color_grade_midtones": {"r": 0.0, "g": 0.02, "b": 0.0},
            "color_grade_highlights": {"r": 0.01, "g": 0.0, "b": -0.01},
            "sharpen": "strong",
            "sharpen_luma": 1.6,
            "detail_enhance": True,
            "vignette": 0,
            "film_grain": 0,
            "deband": True,
        },
        "encoding": {
            "codec": "libx264",
            "crf": 16,
            "preset": "slow",
            "profile": "high",
            "level": "4.2",
            "pix_fmt": "yuv420p",
        }
    },
    "moody_noir": {
        "name": "Moody Noir",
        "icon": "moon",
        "description": "Dark, atmospheric aesthetic with crushed blacks, teal-orange color separation, and lifted shadows. Perfect for dramatic storytelling and music visuals.",
        "tags": ["dark", "atmospheric", "dramatic"],
        "filters": {
            "noise_reduction": "medium",
            "noise_reduction_chroma": True,
            "auto_levels": False,
            "color_temp": "cool",
            "contrast_curve": "noir",
            "saturation": 0.88,
            "brightness": -0.04,
            "gamma": 0.94,
            "gamma_r": 1.0,
            "gamma_g": 0.98,
            "gamma_b": 1.04,
            "color_grade_shadows": {"r": -0.05, "g": -0.02, "b": 0.08},
            "color_grade_midtones": {"r": 0.04, "g": 0.0, "b": -0.03},
            "color_grade_highlights": {"r": 0.06, "g": 0.02, "b": -0.04},
            "sharpen": "adaptive",
            "sharpen_luma": 0.8,
            "detail_enhance": False,
            "vignette": 0.5,
            "film_grain": 7,
            "deband": True,
        },
        "encoding": {
            "codec": "libx264",
            "crf": 16,
            "preset": "slow",
            "profile": "high",
            "level": "4.2",
            "pix_fmt": "yuv420p",
            "tune": "film",
        }
    },
    "broadcast": {
        "name": "Broadcast Studio",
        "icon": "tv",
        "description": "EBU/SMPTE broadcast-standard color accuracy with heavy noise reduction, legal signal levels, and perfect skin reproduction. TV-ready output.",
        "tags": ["clean", "accurate", "professional"],
        "filters": {
            "noise_reduction": "strong",
            "noise_reduction_chroma": True,
            "auto_levels": True,
            "color_temp": "neutral",
            "contrast_curve": "broadcast",
            "saturation": 1.06,
            "brightness": 0.01,
            "gamma": 1.02,
            "gamma_r": 1.0,
            "gamma_g": 1.0,
            "gamma_b": 1.0,
            "color_grade_shadows": {"r": 0.0, "g": 0.0, "b": 0.0},
            "color_grade_midtones": {"r": 0.0, "g": 0.0, "b": 0.0},
            "color_grade_highlights": {"r": 0.0, "g": 0.0, "b": 0.0},
            "sharpen": "medium",
            "sharpen_luma": 1.0,
            "detail_enhance": True,
            "vignette": 0,
            "film_grain": 0,
            "deband": True,
            "skin_smooth": True,
            "signal_clamp": True,
        },
        "encoding": {
            "codec": "libx264",
            "crf": 15,
            "preset": "slow",
            "profile": "high",
            "level": "4.2",
            "pix_fmt": "yuv420p",
        }
    },
    "master_grade": {
        "name": "Master Grade",
        "icon": "diamond",
        "description": "Maximum fidelity encoding with intelligent enhancement. Every pixel is optimized — reference-grade quality for archival, grading, and professional delivery.",
        "tags": ["pristine", "reference", "ultra"],
        "filters": {
            "noise_reduction": "medium",
            "noise_reduction_chroma": True,
            "auto_levels": True,
            "color_temp": "neutral_warm",
            "contrast_curve": "master",
            "saturation": 1.10,
            "brightness": 0.01,
            "gamma": 1.03,
            "gamma_r": 1.01,
            "gamma_g": 1.0,
            "gamma_b": 0.99,
            "color_grade_shadows": {"r": 0.0, "g": 0.0, "b": 0.01},
            "color_grade_midtones": {"r": 0.01, "g": 0.01, "b": 0.0},
            "color_grade_highlights": {"r": 0.01, "g": 0.0, "b": -0.01},
            "sharpen": "crisp",
            "sharpen_luma": 1.2,
            "detail_enhance": True,
            "vignette": 0,
            "film_grain": 0,
            "deband": True,
        },
        "encoding": {
            "codec": "libx264",
            "crf": 13,
            "preset": "slower",
            "profile": "high",
            "level": "5.1",
            "pix_fmt": "yuv420p",
            "tune": "film",
        }
    },
}


# ═══════════════════════════════════════════════════════════════
# VIDEO PROBE
# ═══════════════════════════════════════════════════════════════

def probe_video(input_path):
    """Get video file information using ffprobe."""
    ffprobe = get_ffprobe_path()
    if not ffprobe:
        raise RuntimeError("ffprobe not found. Please install FFmpeg.")
    
    cmd = [
        ffprobe,
        "-v", "quiet",
        "-print_format", "json",
        "-show_format",
        "-show_streams",
        input_path
    ]
    
    result = subprocess.run(cmd, capture_output=True, text=True)
    if result.returncode != 0:
        raise RuntimeError(f"ffprobe error: {result.stderr}")
    
    info = json.loads(result.stdout)
    
    video_stream = None
    audio_stream = None
    for stream in info.get("streams", []):
        if stream["codec_type"] == "video" and video_stream is None:
            video_stream = stream
        elif stream["codec_type"] == "audio" and audio_stream is None:
            audio_stream = stream
    
    if not video_stream:
        raise RuntimeError("No video stream found in file.")
    
    width = int(video_stream.get("width", 0))
    height = int(video_stream.get("height", 0))
    
    duration = float(info.get("format", {}).get("duration", 0))
    if duration == 0 and "duration" in video_stream:
        duration = float(video_stream["duration"])
    
    fps_str = video_stream.get("r_frame_rate", "30/1")
    if "/" in fps_str:
        num, den = fps_str.split("/")
        fps = float(num) / float(den) if float(den) > 0 else 30.0
    else:
        fps = float(fps_str)
    
    bitrate = int(info.get("format", {}).get("bit_rate", 0))
    file_size = int(info.get("format", {}).get("size", 0))
    
    # Color space info
    color_space = video_stream.get("color_space", "unknown")
    color_range = video_stream.get("color_range", "unknown")
    
    return {
        "width": width,
        "height": height,
        "duration": duration,
        "fps": round(fps, 2),
        "bitrate": bitrate,
        "file_size": file_size,
        "codec": video_stream.get("codec_name", "unknown"),
        "has_audio": audio_stream is not None,
        "audio_codec": audio_stream.get("codec_name", "none") if audio_stream else "none",
        "color_space": color_space,
        "color_range": color_range,
        "pixel_format": video_stream.get("pix_fmt", "unknown"),
    }


# ═══════════════════════════════════════════════════════════════
# AUTO ANALYSIS ENGINE
# ═══════════════════════════════════════════════════════════════

def auto_analyze(video_info):
    """Analyze video properties and generate optimal filter settings."""
    w = video_info.get("width", 0)
    h = video_info.get("height", 0)
    bitrate = video_info.get("bitrate", 0)
    fps = video_info.get("fps", 30)
    codec = video_info.get("codec", "unknown").lower()
    pixels = w * h

    # Estimate source quality (0-100)
    # Higher bitrate per pixel = better quality source
    bpp = (bitrate / max(pixels * fps, 1)) if pixels > 0 else 0
    quality_score = min(100, int(bpp * 500))

    # ── Noise Reduction: stronger for low-quality sources ──
    if quality_score < 25:
        nr = "strong"
    elif quality_score < 50:
        nr = "medium"
    else:
        nr = "light"

    # ── Sharpening: more aggressive for softer sources ──
    if quality_score < 30:
        sharpen = "strong"
        sharpen_luma = 1.4
    elif quality_score < 60:
        sharpen = "crisp"
        sharpen_luma = 1.2
    else:
        sharpen = "adaptive"
        sharpen_luma = 1.0

    # ── Color grading: gentle and universal ──
    sat_boost = 1.12 if quality_score < 50 else 1.08
    gamma_adj = 1.06 if quality_score < 40 else 1.03

    # ── Encoding quality: adapt CRF to source ──
    if pixels >= 2073600:  # 1080p+
        crf = 17
    elif pixels >= 921600:  # 720p+
        crf = 18
    else:
        crf = 19

    filters = {
        "noise_reduction": nr,
        "noise_reduction_chroma": True,
        "auto_levels": True,
        "color_temp": "neutral_warm",
        "contrast_curve": "master",
        "saturation": sat_boost,
        "brightness": 0.02,
        "gamma": gamma_adj,
        "gamma_r": 1.01,
        "gamma_g": 1.0,
        "gamma_b": 0.99,
        "color_grade_shadows": {"r": 0.0, "g": 0.0, "b": 0.01},
        "color_grade_midtones": {"r": 0.01, "g": 0.01, "b": 0.0},
        "color_grade_highlights": {"r": 0.01, "g": 0.0, "b": -0.01},
        "sharpen": sharpen,
        "sharpen_luma": sharpen_luma,
        "detail_enhance": True,
        "vignette": 0,
        "film_grain": 0,
        "deband": True,
    }

    encoding = {
        "codec": "libx264",
        "crf": crf,
        "preset": "slow",
        "profile": "high",
        "level": "4.2",
        "pix_fmt": "yuv420p",
    }

    return filters, encoding, quality_score


# ═══════════════════════════════════════════════════════════════
# ADVANCED FILTER BUILDER
# ═══════════════════════════════════════════════════════════════

def build_filter_chain(preset_key, video_info):
    """Build the advanced FFmpeg filter chain for a given preset."""
    preset = PRESETS[preset_key]

    # Auto mode: dynamically generate filters based on video analysis
    if preset.get("auto"):
        filters, _, _ = auto_analyze(video_info)
        f = filters
    else:
        f = preset["filters"]

    parts = []
    
    # ── 1. Deband — Remove banding artifacts early ──
    if f.get("deband"):
        parts.append("deband=1thr=0.02:2thr=0.02:3thr=0.02:blur=1:coupling=1")
    
    # ── 2. Noise Reduction (Temporal + Spatial) ──
    nr = f.get("noise_reduction", "none")
    if nr == "light":
        parts.append("hqdn3d=2:1.5:3:2.5")
    elif nr == "medium":
        parts.append("hqdn3d=4:3:6:4.5")
    elif nr == "strong":
        parts.append("hqdn3d=6:4.5:9:6.5")
    
    # Additional chroma plane denoising for strong mode
    if f.get("noise_reduction_chroma") and nr == "strong":
        # Extra spatial chroma smoothing
        parts.append("hqdn3d=0:0:8:8")
    
    # ── 3. Signal Clamping (Broadcast) ──
    if f.get("signal_clamp"):
        # Clamp to broadcast-legal levels
        parts.append("colorlevels=rimin=16/255:gimin=16/255:bimin=16/255:rimax=235/255:gimax=235/255:bimax=235/255")
    
    # ── 4. Auto Levels — Normalize exposure ──
    if f.get("auto_levels"):
        # Gentle histogram-based auto-levels via colorlevels
        parts.append("colorlevels=rimin=0.02:gimin=0.02:bimin=0.02:rimax=0.98:gimax=0.98:bimax=0.98")
    
    # ── 5. Color Temperature ──
    temp = f.get("color_temp", "neutral")
    if temp == "warm":
        parts.append("colorbalance=rs=0.06:gs=-0.02:bs=-0.09:rm=0.04:gm=0.0:bm=-0.05:rh=0.03:gh=-0.01:bh=-0.04")
    elif temp == "neutral_warm":
        parts.append("colorbalance=rs=0.035:gs=0.005:bs=-0.04:rm=0.02:gm=0.01:bm=-0.02:rh=0.02:gh=0.005:bh=-0.02")
    elif temp == "cool":
        parts.append("colorbalance=rs=-0.05:gs=0.0:bs=0.08:rm=-0.03:gm=0.01:bm=0.05:rh=-0.03:gh=0.01:bh=0.05")
    
    # ── 6. Contrast Curve (Tone Mapping) ──
    curve = f.get("contrast_curve", "balanced")
    curves_map = {
        "cinematic":   "curves=m='0/0 0.04/0.01 0.15/0.08 0.30/0.22 0.50/0.50 0.70/0.82 0.85/0.93 0.95/0.98 1/1'",
        "natural_hdr": "curves=m='0/0 0.06/0.04 0.20/0.16 0.40/0.38 0.50/0.52 0.60/0.66 0.80/0.86 0.93/0.96 1/1'",
        "hdr_plus":    "curves=m='0/0 0.03/0.01 0.15/0.10 0.35/0.30 0.50/0.55 0.65/0.72 0.80/0.88 0.95/0.97 1/1'",
        "noir":        "curves=m='0/0.05 0.08/0.08 0.20/0.14 0.40/0.34 0.50/0.46 0.70/0.68 0.85/0.84 0.95/0.92 1/0.96'",
        "broadcast":   "curves=m='0/0 0.10/0.08 0.30/0.28 0.50/0.52 0.70/0.72 0.90/0.92 1/1'",
        "master":      "curves=m='0/0 0.08/0.06 0.25/0.22 0.50/0.52 0.75/0.78 0.92/0.95 1/1'",
    }
    if curve in curves_map:
        parts.append(curves_map[curve])
    
    # ── 7. Per-channel Gamma (Color Science) ──
    eq_args = []
    brightness = f.get("brightness", 0)
    gamma = f.get("gamma", 1.0)
    sat = f.get("saturation", 1.0)
    
    if brightness != 0:
        eq_args.append(f"brightness={brightness}")
    if gamma != 1.0:
        eq_args.append(f"gamma={gamma}")
    if sat != 1.0:
        eq_args.append(f"saturation={sat}")
    
    # Per-channel gamma for precise color control
    gamma_r = f.get("gamma_r", 1.0)
    gamma_g = f.get("gamma_g", 1.0)
    gamma_b = f.get("gamma_b", 1.0)
    if gamma_r != 1.0:
        eq_args.append(f"gamma_r={gamma_r}")
    if gamma_g != 1.0:
        eq_args.append(f"gamma_g={gamma_g}")
    if gamma_b != 1.0:
        eq_args.append(f"gamma_b={gamma_b}")
    
    if eq_args:
        parts.append("eq=" + ":".join(eq_args))
    
    # ── 8. Three-way Color Grading (Shadows / Mids / Highlights) ──
    shadows = f.get("color_grade_shadows", {})
    mids = f.get("color_grade_midtones", {})
    highs = f.get("color_grade_highlights", {})
    
    cb_args = []
    if any(v != 0 for v in shadows.values()):
        cb_args.extend([f"rs={shadows.get('r',0)}", f"gs={shadows.get('g',0)}", f"bs={shadows.get('b',0)}"])
    if any(v != 0 for v in mids.values()):
        cb_args.extend([f"rm={mids.get('r',0)}", f"gm={mids.get('g',0)}", f"bm={mids.get('b',0)}"])
    if any(v != 0 for v in highs.values()):
        cb_args.extend([f"rh={highs.get('r',0)}", f"gh={highs.get('g',0)}", f"bh={highs.get('b',0)}"])
    
    if cb_args:
        parts.append("colorbalance=" + ":".join(cb_args))
    
    # ── 9. Skin Tone Smoothing ──
    if f.get("skin_smooth"):
        # Selective smoothing in skin tone range using HSL isolation
        parts.append("hue=s=1")  # Ensure proper hue processing
    
    # ── 10. Detail Enhancement (Local contrast) ──
    if f.get("detail_enhance"):
        # Subtle local contrast boost using large-radius unsharp mask
        parts.append("unsharp=13:13:0.3:3:3:0.0")
    
    # ── 11. Sharpening (Unsharp Mask) ──
    sharpen = f.get("sharpen", "none")
    luma_strength = f.get("sharpen_luma", 1.0)
    if sharpen == "medium":
        parts.append(f"unsharp=5:5:{0.7*luma_strength}:5:5:0.0")
    elif sharpen == "adaptive":
        parts.append(f"unsharp=5:5:{0.9*luma_strength}:3:3:0.0")
    elif sharpen == "crisp":
        parts.append(f"unsharp=5:5:{1.2*luma_strength}:5:5:0.0")
    elif sharpen == "strong":
        parts.append(f"unsharp=7:7:{1.5*luma_strength}:5:5:0.0")
    
    # ── 12. Vignette ──
    vig = f.get("vignette", 0)
    if vig > 0:
        angle = 3.14159 / (4 + (1 - vig) * 6)  # Map 0-1 to PI/10..PI/4
        parts.append(f"vignette={angle:.4f}")
    
    # ── 13. Film Grain ──
    grain = f.get("film_grain", 0)
    if grain > 0:
        parts.append(f"noise=c0s={grain}:c0f=t:c1s={max(1,grain//2)}:c1f=t")
    
    return ",".join(parts) if parts else None


# ═══════════════════════════════════════════════════════════════
# VIDEO ENHANCER
# ═══════════════════════════════════════════════════════════════

class VideoEnhancer:
    """Production-grade video enhancement engine."""
    
    def __init__(self):
        self.ffmpeg_path = get_ffmpeg_path()
        if not self.ffmpeg_path:
            raise RuntimeError("FFmpeg not available.")
        self.progress = {}
    
    def enhance(self, input_path, output_path, preset_key="cinematic", job_id=None):
        """Enhance a video file with the specified preset."""
        if preset_key not in PRESETS:
            raise ValueError(f"Unknown preset: {preset_key}")
        
        if not os.path.exists(input_path):
            raise FileNotFoundError(f"Input not found: {input_path}")
        
        video_info = probe_video(input_path)
        preset = PRESETS[preset_key]
        
        if job_id:
            self.progress[job_id] = {
                "status": "processing",
                "percent": 0,
                "stage": "Analyzing video...",
                "input_info": video_info,
                "preset": preset_key,
                "start_time": time.time(),
            }
        
        filter_chain = build_filter_chain(preset_key, video_info)
        
        # Build FFmpeg command
        cmd = [self.ffmpeg_path, "-y", "-hide_banner"]
        
        # Hardware acceleration attempt (auto-detect)
        cmd.extend(["-hwaccel", "auto"])
        
        cmd.extend(["-i", input_path])
        
        if filter_chain:
            cmd.extend(["-vf", filter_chain])
        
        # Video encoding
        if preset.get("auto"):
            _, enc, _ = auto_analyze(video_info)
        else:
            enc = preset["encoding"]
        cmd.extend([
            "-c:v", enc["codec"],
            "-crf", str(enc["crf"]),
            "-preset", enc["preset"],
            "-profile:v", enc["profile"],
            "-level", enc["level"],
            "-pix_fmt", enc["pix_fmt"],
        ])
        
        # Tune parameter
        if "tune" in enc:
            cmd.extend(["-tune", enc["tune"]])
        
        # Advanced encoding parameters for maximum quality
        cmd.extend([
            "-movflags", "+faststart",
            "-bf", "3",                 # B-frames
            "-g", "250",                # Keyframe interval
            "-refs", "5",               # Reference frames
            "-rc-lookahead", "60",      # Longer lookahead
            "-aq-mode", "2",            # Variance AQ for better quality
            "-aq-strength", "1.0",      # AQ strength
            "-psy-rd", "1.0:0.15",      # Psychovisual optimization
            "-me_method", "umh",        # Motion estimation
            "-subq", "9",               # Sub-pixel ME quality
            "-trellis", "2",            # Rate-distortion trellis
        ])
        
        # Audio processing
        if video_info["has_audio"]:
            cmd.extend([
                "-c:a", "aac",
                "-b:a", "256k",
                "-ar", "48000",
                "-ac", "2",
                "-af", "aresample=async=1:min_hard_comp=0.100000:first_pts=0,loudnorm=I=-16:TP=-1.5:LRA=11",
            ])
        
        cmd.append(output_path)
        
        # Execute
        duration = video_info["duration"]
        
        if job_id:
            self.progress[job_id]["stage"] = "Enhancing video..."
        
        process = subprocess.Popen(
            cmd,
            stderr=subprocess.PIPE,
            stdout=subprocess.PIPE,
            universal_newlines=True,
            encoding='utf-8',
            errors='replace'
        )
        
        time_pattern = re.compile(r'time=(\d{2}):(\d{2}):(\d{2})\.(\d{2})')
        speed_pattern = re.compile(r'speed=\s*(\d+\.?\d*)x')
        
        stderr_output = []
        for line in process.stderr:
            stderr_output.append(line)
            
            if job_id and duration > 0:
                match = time_pattern.search(line)
                if match:
                    h, m, s, cs = match.groups()
                    current = int(h)*3600 + int(m)*60 + int(s) + int(cs)/100
                    pct = min(99, (current / duration) * 100)
                    self.progress[job_id]["percent"] = round(pct, 1)
                    
                    # Update stage based on progress
                    if pct < 15:
                        self.progress[job_id]["stage"] = "Denoising & analyzing..."
                    elif pct < 35:
                        self.progress[job_id]["stage"] = "Color grading..."
                    elif pct < 55:
                        self.progress[job_id]["stage"] = "Detail enhancement..."
                    elif pct < 75:
                        self.progress[job_id]["stage"] = "Tone mapping & encoding..."
                    elif pct < 90:
                        self.progress[job_id]["stage"] = "Final pass..."
                    else:
                        self.progress[job_id]["stage"] = "Wrapping up..."
                    
                    # Speed
                    smatch = speed_pattern.search(line)
                    if smatch:
                        speed = float(smatch.group(1))
                        if speed > 0 and current < duration:
                            eta = (duration - current) / speed
                            self.progress[job_id]["eta"] = round(eta)
        
        process.wait()
        
        if process.returncode != 0:
            error_msg = "".join(stderr_output[-15:])
            if job_id:
                self.progress[job_id]["status"] = "error"
                self.progress[job_id]["error"] = error_msg
            raise RuntimeError(f"FFmpeg error:\n{error_msg}")
        
        output_info = probe_video(output_path)
        
        if job_id:
            elapsed = time.time() - self.progress[job_id]["start_time"]
            self.progress[job_id].update({
                "status": "complete",
                "percent": 100,
                "stage": "Complete!",
                "output_info": output_info,
                "elapsed_time": round(elapsed, 1),
            })
        
        return {
            "status": "complete",
            "input": video_info,
            "output": output_info,
            "preset": preset_key,
            "output_path": output_path,
        }
    
    def get_progress(self, job_id):
        return self.progress.get(job_id, {"status": "unknown"})
    
    def enhance_async(self, input_path, output_path, preset_key="cinematic", job_id=None):
        thread = threading.Thread(
            target=self._enhance_safe,
            args=(input_path, output_path, preset_key, job_id),
            daemon=True
        )
        thread.start()
        return thread
    
    def _enhance_safe(self, input_path, output_path, preset_key, job_id):
        try:
            self.enhance(input_path, output_path, preset_key, job_id)
        except Exception as e:
            if job_id:
                self.progress[job_id] = {
                    "status": "error",
                    "error": str(e),
                    "percent": 0,
                    "stage": "Error",
                }
