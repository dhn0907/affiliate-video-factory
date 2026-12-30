"""src/chung.py — Ham dung chung cho cac script (Windows & macOS), chi dung thu vien chuan."""

import hashlib
import json
import os
import re
import shutil
import subprocess
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent

MA_SP_RX = re.compile(r"P[0-9]{3}")
MA_VIDEO_RX = re.compile(r"(P[0-9]{3})-V([0-9]{4})")


def ma_video(ma_sp: str, so: int) -> str:
    return f"{ma_sp}-V{so:04d}"


def sua_console():
    """Console cp1252/cp437 khong in duoc tieng Viet: thay ky tu la bang '?', khong dung script."""
    for stream in (sys.stdout, sys.stderr):
        if hasattr(stream, "reconfigure"):
            stream.reconfigure(errors="replace")


def lenh_python() -> str:
    """Cach goi dung trinh Python dang chay, dan thang vao terminal duoc."""
    exe = os.path.normcase(os.path.abspath(sys.executable))
    for name in ("python", "python3"):
        found = shutil.which(name)
        if found and os.path.normcase(os.path.abspath(found)) == exe:
            return name
    if " " not in sys.executable:
        return sys.executable
    # PowerShell can dau & truoc duong dan co ngoac kep.
    return f'& "{sys.executable}"' if os.name == "nt" else f'"{sys.executable}"'


def find_bin(name: str) -> str:
    found = shutil.which(name)
    if found:
        return found
    # App mo tu Dock tren macOS thuong khong thay PATH cua Homebrew.
    for folder in ("/opt/homebrew/bin", "/usr/local/bin"):
        p = Path(folder) / name
        if p.exists():
            return str(p)
    return ""


def sha256(data: bytes) -> str:
    return hashlib.sha256(data).hexdigest()


def doc_media(ffprobe: str, path: Path) -> dict:
    """Doc file bang ffprobe. Tra ve width, height, duration, co_tieng. ValueError neu khong doc duoc."""
    r = subprocess.run(
        [ffprobe, "-v", "error", "-show_entries",
         "format=duration,format_name:stream=codec_type,width,height:stream_disposition=attached_pic",
         "-of", "json", str(path)],
        capture_output=True,
    )
    if r.returncode != 0:
        err = r.stderr.decode("utf-8", "replace").strip().splitlines()
        raise ValueError(err[-1] if err else "ffprobe khong doc duoc file")
    info = json.loads(r.stdout.decode("utf-8", "replace") or "{}")
    streams = info.get("streams", [])
    hinh = [s for s in streams if s.get("codec_type") == "video"
            and not s.get("disposition", {}).get("attached_pic")]
    if not hinh:
        raise ValueError("file khong co hinh")
    if not hinh[0].get("width") or not hinh[0].get("height"):
        raise ValueError("file hong, khong co kich thuoc hinh")
    fmt = info.get("format", {})
    try:
        duration = float(fmt.get("duration", 0))
    except ValueError:
        duration = 0.0
    ten_fmt = fmt.get("format_name", "")
    return {
        "width": int(hinh[0]["width"]),
        "height": int(hinh[0]["height"]),
        "duration": duration,
        "la_anh": "image2" in ten_fmt or ten_fmt.endswith("_pipe"),
        "co_tieng": any(s.get("codec_type") == "audio" for s in streams),
    }
