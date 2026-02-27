"""
Auto-download and setup FFmpeg for Windows.
Downloads a static build of FFmpeg and extracts it to the project directory.
"""

import os
import sys
import zipfile
import urllib.request
import shutil

FFMPEG_DIR = os.path.join(os.path.dirname(os.path.abspath(__file__)), "ffmpeg_bin")
FFMPEG_EXE = os.path.join(FFMPEG_DIR, "ffmpeg.exe")
FFPROBE_EXE = os.path.join(FFMPEG_DIR, "ffprobe.exe")

FFMPEG_URL = "https://github.com/BtbN/FFmpeg-Builds/releases/download/latest/ffmpeg-master-latest-win64-gpl.zip"


def is_ffmpeg_available():
    """Check if ffmpeg is available either in PATH or in local directory."""
    # Check local directory first
    if os.path.exists(FFMPEG_EXE):
        return FFMPEG_EXE
    
    # Check PATH
    ffmpeg_path = shutil.which("ffmpeg")
    if ffmpeg_path:
        return ffmpeg_path
    
    return None


def download_ffmpeg():
    """Download and extract FFmpeg."""
    if is_ffmpeg_available():
        print("✅ FFmpeg is already available!")
        return is_ffmpeg_available()
    
    print("📦 FFmpeg not found. Downloading FFmpeg...")
    print(f"   URL: {FFMPEG_URL}")
    
    os.makedirs(FFMPEG_DIR, exist_ok=True)
    zip_path = os.path.join(FFMPEG_DIR, "ffmpeg.zip")
    
    try:
        # Download with progress
        def report_progress(block_num, block_size, total_size):
            downloaded = block_num * block_size
            if total_size > 0:
                percent = min(100, downloaded * 100 / total_size)
                mb_downloaded = downloaded / (1024 * 1024)
                mb_total = total_size / (1024 * 1024)
                sys.stdout.write(f"\r   ⬇️  Downloading: {percent:.1f}% ({mb_downloaded:.1f}/{mb_total:.1f} MB)")
                sys.stdout.flush()
        
        urllib.request.urlretrieve(FFMPEG_URL, zip_path, reporthook=report_progress)
        print("\n   ✅ Download complete!")
        
        # Extract
        print("   📂 Extracting FFmpeg...")
        with zipfile.ZipFile(zip_path, 'r') as zip_ref:
            zip_ref.extractall(FFMPEG_DIR)
        
        # Find the extracted ffmpeg.exe and move it to the right place
        for root, dirs, files in os.walk(FFMPEG_DIR):
            for f in files:
                if f == "ffmpeg.exe":
                    src = os.path.join(root, f)
                    if src != FFMPEG_EXE:
                        shutil.copy2(src, FFMPEG_EXE)
                if f == "ffprobe.exe":
                    src = os.path.join(root, f)
                    if src != FFPROBE_EXE:
                        shutil.copy2(src, FFPROBE_EXE)
        
        # Cleanup zip
        os.remove(zip_path)
        
        if os.path.exists(FFMPEG_EXE):
            print(f"   ✅ FFmpeg installed at: {FFMPEG_EXE}")
            return FFMPEG_EXE
        else:
            print("   ❌ Failed to find ffmpeg.exe after extraction")
            return None
            
    except Exception as e:
        print(f"\n   ❌ Error downloading FFmpeg: {e}")
        print("   💡 Please download FFmpeg manually from https://ffmpeg.org/download.html")
        print(f"      and place ffmpeg.exe in: {FFMPEG_DIR}")
        return None


def get_ffmpeg_path():
    """Get the path to ffmpeg executable."""
    path = is_ffmpeg_available()
    if path:
        return path
    return download_ffmpeg()


def get_ffprobe_path():
    """Get the path to ffprobe executable."""
    if os.path.exists(FFPROBE_EXE):
        return FFPROBE_EXE
    
    ffprobe_path = shutil.which("ffprobe")
    if ffprobe_path:
        return ffprobe_path
    
    # Trigger download if needed
    download_ffmpeg()
    if os.path.exists(FFPROBE_EXE):
        return FFPROBE_EXE
    
    return None


if __name__ == "__main__":
    result = download_ffmpeg()
    if result:
        print(f"\n🎬 FFmpeg is ready: {result}")
    else:
        print("\n❌ FFmpeg setup failed")
        sys.exit(1)
