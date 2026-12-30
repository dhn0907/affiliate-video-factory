#!/usr/bin/env python3
"""
src/ghep_anh.py — Cong cu du phong ghep 2-4 anh san pham THAT (0% chu/banner/bang thong so)
thanh 1 tam anh tham chieu 16:9 (1920x1080) nen trang sach. Chay ca Windows & macOS.

LUU Y: Uu tien tao anh 3 cot tach nen trang studio bang AI Image Generator (Nano Banana / tuong duong).
Chi dung script nay lam phuong an du phong khi can ghep nhanh anh that sach nen!
"""

import argparse
import shutil
import subprocess
import sys
from pathlib import Path


def find_ffmpeg() -> str:
    found = shutil.which("ffmpeg")
    if found:
        return found
    for c in [
        Path(r"D:\AI Agent\projects\01_video-affiliate-amazon\factory\tools\ffmpeg\ffmpeg-9.1-essentials_build\bin\ffmpeg.exe"),
        Path(r"D:\Viral Hub\out\ffmpeg-tools\ffmpeg-9.1-essentials_build\bin\ffmpeg.exe"),
    ]:
        if c.exists():
            return str(c)
    return ""


def main():
    parser = argparse.ArgumentParser(description="Ghep 2-4 anh san pham thanh 1 anh tham chieu 16:9 nen trang")
    parser.add_argument("input_dir", help="Thu muc chua 2-4 anh san pham (0% chu/banner)")
    parser.add_argument("output_path", help="Duong dan file anh dau ra (.png/.jpg)")
    args = parser.parse_args()

    ffmpeg = find_ffmpeg()
    if not ffmpeg:
        print("[ERROR] Khong tim thay ffmpeg.")
        sys.exit(1)

    in_dir = Path(args.input_dir)
    imgs = sorted([p for p in in_dir.iterdir() if p.is_file() and p.suffix.lower() in {".png", ".jpg", ".jpeg", ".webp"}])[:4]
    if len(imgs) < 2:
        print(f"[ERROR] Can it nhat 2 anh trong {in_dir} (hien co {len(imgs)}).")
        sys.exit(1)
    while len(imgs) < 4:
        imgs.append(imgs[len(imgs) % 2])

    out_path = Path(args.output_path)
    out_path.parent.mkdir(parents=True, exist_ok=True)

    flt = (
        "[0:v]scale=940:520:force_original_aspect_ratio=decrease,pad=960:540:(ow-iw)/2:(oh-ih)/2:white[v0];"
        "[1:v]scale=940:520:force_original_aspect_ratio=decrease,pad=960:540:(ow-iw)/2:(oh-ih)/2:white[v1];"
        "[2:v]scale=940:520:force_original_aspect_ratio=decrease,pad=960:540:(ow-iw)/2:(oh-ih)/2:white[v2];"
        "[3:v]scale=940:520:force_original_aspect_ratio=decrease,pad=960:540:(ow-iw)/2:(oh-ih)/2:white[v3];"
        "[v0][v1]hstack=inputs=2[top];[v2][v3]hstack=inputs=2[bot];[top][bot]vstack=inputs=2[out]"
    )
    cmd = [
        ffmpeg, "-loglevel", "error", "-y",
        "-i", str(imgs[0]), "-i", str(imgs[1]), "-i", str(imgs[2]), "-i", str(imgs[3]),
        "-filter_complex", flt, "-map", "[out]", "-frames:v", "1", str(out_path),
    ]
    subprocess.run(cmd, check=True)
    kb = out_path.stat().st_size / 1024
    print(f"[OK] Da ghep anh tham chieu 16:9 nen trang ({kb:.1f} KB): {out_path}")


if __name__ == "__main__":
    main()
