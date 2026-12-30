#!/usr/bin/env python3
"""
src/qa_video.py — Cong cu QA Video da nen tang (Windows & macOS):
1. Do do phan giai & thoi luong bang ffprobe (canh bao neu < 720p).
2. Xuat luoi 12 khung hinh (4x3) + tach file am thanh .mp3 vao _qa_tmp/.
3. Chay tempo.py (neu co numpy) de bat cac doan dung hinh/giay chet.

Usage:
    python src/qa_video.py path/to/video.mp4
    python src/qa_video.py --latest 1
"""

import argparse
import os
import shutil
import subprocess
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent


def find_bin(name: str) -> str:
    found = shutil.which(name)
    if found:
        return found
    # Check common Windows Drive D locations
    candidates = [
        Path(r"D:\AI Agent\projects\01_video-affiliate-amazon\factory\tools\ffmpeg\ffmpeg-9.1-essentials_build\bin") / f"{name}.exe",
        Path(r"D:\Viral Hub\out\ffmpeg-tools\ffmpeg-9.1-essentials_build\bin") / f"{name}.exe",
    ]
    for c in candidates:
        if c.exists():
            return str(c)
    return ""


def qa_one(mp4: Path, ffmpeg: str, ffprobe: str):
    out_dir = mp4.parent / "_qa_tmp"
    out_dir.mkdir(parents=True, exist_ok=True)
    stem = mp4.stem
    grid = out_dir / f"{stem}_grid12.jpg"
    mp3 = out_dir / f"{stem}.mp3"
    tempo_json = out_dir / f"{stem}_tempo.json"

    dur_raw = subprocess.check_output(
        [ffprobe, "-v", "error", "-show_entries", "format=duration", "-of", "default=nw=1:nk=1", str(mp4)],
        text=True,
    ).strip()
    res_raw = subprocess.check_output(
        [ffprobe, "-v", "error", "-select_streams", "v:0", "-show_entries", "stream=width,height", "-of", "csv=p=0:s=x", str(mp4)],
        text=True,
    ).strip()

    dur = float(dur_raw) if dur_raw else 13.0
    w = int(res_raw.split("x")[0]) if "x" in res_raw else 0
    quality = "DAT (>=720p)" if w >= 720 else "CANH BAO: BAN XEM TRUOC (<720p)"

    fps = max(0.2, 12.0 / max(dur, 1.0))
    subprocess.run(
        [ffmpeg, "-loglevel", "error", "-y", "-i", str(mp4), "-vf", f"fps={fps:.4f},scale=360:-1,tile=4x3", "-frames:v", "1", str(grid)],
        check=True,
    )
    subprocess.run(
        [ffmpeg, "-loglevel", "error", "-y", "-i", str(mp4), "-vn", "-acodec", "libmp3lame", "-q:a", "4", str(mp3)],
        check=True,
    )

    print("=" * 64)
    print(f"FILE : {mp4.name}")
    print(f"INFO : {res_raw} | {dur:.2f}s | {quality}")
    print(f"GRID : {grid}")
    print(f"MP3  : {mp3}")

    # Optional dead-frame check with tempo.py
    tempo_py = Path(__file__).resolve().parent / "tempo.py"
    if tempo_py.exists():
        env = os.environ.copy()
        ff_dir = str(Path(ffmpeg).parent)
        env["PATH"] = ff_dir + os.pathsep + env.get("PATH", "")
        r = subprocess.run(
            [sys.executable, str(tempo_py), str(mp4), "--out", str(tempo_json)],
            env=env,
            capture_output=True,
            text=True,
        )
        if r.returncode == 0:
            for line in r.stdout.strip().splitlines()[:6]:
                print(f"TEMPO: {line}")
        else:
            print("TEMPO: (bo qua — can cai 'pip install numpy' de do giay chet)")
    print("=" * 64)


def main():
    parser = argparse.ArgumentParser(description="QA Video 12 khung + MP3 + Tempo (Windows & macOS)")
    parser.add_argument("video", nargs="?", help="Duong dan file .mp4")
    parser.add_argument("--latest", type=int, default=0, help="Quet N video moi nhat trong du-lieu/00_DROP_HERE")
    args = parser.parse_args()

    ffmpeg = find_bin("ffmpeg")
    ffprobe = find_bin("ffprobe")
    if not ffmpeg or not ffprobe:
        print("[ERROR] Khong tim thay ffmpeg/ffprobe. Cai ffmpeg hoac them vao PATH.")
        sys.exit(1)

    targets = []
    if args.video:
        p = Path(args.video)
        if not p.exists():
            print(f"[ERROR] Khong tim thay file: {p}")
            sys.exit(1)
        targets.append(p)
    else:
        drop = ROOT / "du-lieu" / "00_DROP_HERE"
        mp4s = sorted(drop.glob("*.mp4"), key=lambda x: x.stat().st_mtime, reverse=True)
        if args.latest > 0:
            mp4s = mp4s[: args.latest]
        targets = mp4s

    if not targets:
        print("[INFO] Khong co file .mp4 nao de QA.")
        sys.exit(0)

    for t in targets:
        qa_one(t, ffmpeg, ffprobe)


if __name__ == "__main__":
    main()
