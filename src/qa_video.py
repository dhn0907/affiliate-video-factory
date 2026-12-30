#!/usr/bin/env python3
"""
src/qa_video.py — Cong cu QA Video da nen tang (Windows & macOS):
1. Do do phan giai & thoi luong bang ffprobe (canh bao neu < 720p).
2. Xuat luoi 12 khung hinh (4x3) + tach file am thanh .mp3 vao _qa_tmp/.
3. Chay tempo.py (neu co numpy) de bat cac doan dung hinh/giay chet.

Usage:
    python src/qa_video.py path/to/video.mp4      (macOS: python3)
    python src/qa_video.py --latest 1
"""

import argparse
import importlib.util
import os
import subprocess
import sys
from pathlib import Path

from chung import ROOT, doc_media, find_bin, lenh_python, sua_console


def do_tempo(mp4: Path, ffmpeg: str, tempo_json: Path):
    """Do doan dung hinh. tempo.py chi ghi file moi, nen ghi file tam roi thay file cu."""
    if importlib.util.find_spec("numpy") is None:
        print(f"TEMPO: (bo qua — chua co numpy; cai bang '{lenh_python()} -m pip install numpy')")
        return
    env = os.environ.copy()
    env["PATH"] = str(Path(ffmpeg).parent) + os.pathsep + env.get("PATH", "")
    env["PYTHONIOENCODING"] = "utf-8"
    tam = tempo_json.with_name(f"{tempo_json.stem}.{os.getpid()}.json")
    r = subprocess.run(
        [sys.executable, str(Path(__file__).resolve().parent / "tempo.py"), str(mp4), "--out", str(tam)],
        env=env, capture_output=True, text=True, encoding="utf-8", errors="replace",
    )
    if r.returncode == 0:
        os.replace(tam, tempo_json)
        for line in r.stdout.strip().splitlines()[:6]:
            print(f"TEMPO: {line}")
    else:
        ly_do = (r.stderr.strip().splitlines() or ["khong ro nguyen nhan"])[-1]
        print(f"TEMPO: LOI, chua do duoc giay chet: {ly_do}")


def qa_one(mp4: Path, ffmpeg: str, ffprobe: str):
    info = doc_media(ffprobe, mp4)
    out_dir = mp4.parent / "_qa_tmp"
    out_dir.mkdir(parents=True, exist_ok=True)
    grid = out_dir / f"{mp4.stem}_grid12.jpg"
    mp3 = out_dir / f"{mp4.stem}.mp3"

    dur, w, h = info["duration"] or 13.0, info["width"], info["height"]
    quality = "DAT (>=720p)" if min(w, h) >= 720 else "CANH BAO: BAN XEM TRUOC (<720p)"

    fps = max(0.2, 12.0 / max(dur, 1.0))
    subprocess.run(
        [ffmpeg, "-loglevel", "error", "-y", "-i", str(mp4), "-vf", f"fps={fps:.4f},scale=360:-1,tile=4x3", "-frames:v", "1", str(grid)],
        check=True,
    )
    if info["co_tieng"]:
        subprocess.run(
            [ffmpeg, "-loglevel", "error", "-y", "-i", str(mp4), "-vn", "-acodec", "libmp3lame", "-q:a", "4", str(mp3)],
            check=True,
        )

    print("=" * 64)
    print(f"FILE : {mp4.name}")
    print(f"INFO : {w}x{h} | {dur:.2f}s | {quality}")
    print(f"GRID : {grid}")
    print(f"MP3  : {mp3 if info['co_tieng'] else 'CANH BAO: clip khong co tieng'}")
    do_tempo(mp4, ffmpeg, out_dir / f"{mp4.stem}_tempo.json")
    print("=" * 64)


def main():
    sua_console()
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
        mp4s = sorted((p for p in drop.iterdir() if p.suffix.lower() == ".mp4"), key=lambda x: x.stat().st_mtime, reverse=True)
        if args.latest > 0:
            mp4s = mp4s[: args.latest]
        targets = mp4s

    if not targets:
        print("[INFO] Khong co file .mp4 nao de QA.")
        sys.exit(0)

    hong = 0
    for t in targets:
        try:
            qa_one(t, ffmpeg, ffprobe)
        except (ValueError, subprocess.CalledProcessError) as e:
            hong += 1
            print(f"[ERROR] Khong QA duoc {t.name}: {e}")
    sys.exit(1 if hong else 0)


if __name__ == "__main__":
    main()
