#!/usr/bin/env python3
"""
src/viec.py — Bo quan ly quy trinh san xuat video AI Affiliate (Windows & macOS).
Quy trinh 2 Pha: "Chay Moi 1 Video Chuan (Pilot) -> Bung 1 Lo Video (Batch lo.csv)".

Cac lenh chinh:
    python src/viec.py cai-dat
    python src/viec.py tao-sp PRD0001 B09XHYNHB2 "Ten san pham"
    python src/viec.py mo-moi PRD0001
    python src/viec.py chot-mau PRD0001 --clip PRD0001-001 --ghi-chu "Goc tinh ban go, anh doc lot khay"
    python src/viec.py mo-lo PRD0001 --so-luong 10
    python src/viec.py kiem-lo PRD0001 --lo 1 [--duration 13]
    python src/viec.py ghi-so-lieu PRD0001 PRD0001-001 --views 2500 --hold3s 52.5 --avg 6.4 --comments 4 --clicks 38 --orders 2
    python src/viec.py trang-thai [PRD0001]
"""

import argparse
import csv
import datetime
import json
import shutil
import subprocess
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
DATA_DIR = ROOT / "du-lieu"
SP_ROOT = DATA_DIR / "san-pham"
DROP_DIR = DATA_DIR / "00_DROP_HERE"


def find_bin(name: str) -> str:
    found = shutil.which(name)
    if found:
        return found
    for c in [
        Path(r"D:\AI Agent\projects\01_video-affiliate-amazon\factory\tools\ffmpeg\ffmpeg-9.1-essentials_build\bin") / f"{name}.exe",
        Path(r"D:\Viral Hub\out\ffmpeg-tools\ffmpeg-9.1-essentials_build\bin") / f"{name}.exe",
        Path(r"D:\AI Agent\projects\01_video-affiliate-amazon\factory\tools") / f"{name}.exe",
    ]:
        if c.exists():
            return str(c)
    return ""


def load_state(sp_dir: Path) -> dict:
    p = sp_dir / "trang_thai.json"
    if not p.exists():
        print(f"[ERROR] Khong tim thay trang_thai.json trong {sp_dir}")
        sys.exit(1)
    return json.loads(p.read_text(encoding="utf-8"))


def save_state(sp_dir: Path, state: dict):
    (sp_dir / "trang_thai.json").write_text(json.dumps(state, ensure_ascii=False, indent=2), encoding="utf-8")


def find_sp_dir(code: str) -> Path:
    matches = [d for d in SP_ROOT.iterdir() if d.is_dir() and d.name.startswith(code)]
    if not matches:
        print(f"[ERROR] Khong tim thay thu muc san pham bat dau bang '{code}' trong {SP_ROOT}")
        sys.exit(1)
    return matches[0]


def cmd_cai_dat(_args):
    SP_ROOT.mkdir(parents=True, exist_ok=True)
    DROP_DIR.mkdir(parents=True, exist_ok=True)
    print("=" * 60)
    print(" AFFILIATE VIDEO FACTORY v3.0 — KIEM TRA HE THONG")
    print("=" * 60)
    print(f"  [OK]   python   -> {sys.executable}")
    for tool in ["ffmpeg", "ffprobe", "yt-dlp"]:
        path = find_bin(tool)
        if path:
            print(f"  [OK]   {tool:<8} -> {path}")
        else:
            opt = " (tuy chon, can khi tai clip mau)" if tool == "yt-dlp" else " (CAN CAI de chay QA video)"
            print(f"  [THIEU] {tool:<7} -> Chua tim thay{opt}")
    try:
        import numpy  # noqa: F401
        print("  [OK]   numpy    -> San sang chay tempo.py (bat giay chet)")
    except ImportError:
        print("  [TUY CHON] numpy -> Chay 'pip install numpy' neu muon bat giay chet bang tempo.py")
    print("\nSan sang! Buoc tiep theo: python src/viec.py tao-sp PRD0001 <ASIN> \"<Ten SP>\"")


def cmd_tao_sp(args):
    code = args.ma_sp.strip().upper()
    slug = "".join(c if c.isalnum() or c in "-_" else "-" for c in args.ten_sp.strip()).strip("-")[:45]
    folder = f"{code}_{slug}" if slug else code
    sp_dir = SP_ROOT / folder

    for sub in [
        "00_goc/anh-goc",
        "00_goc/tham-chieu-viral",
        "01_moi_pilot",
        "02_lo_batch",
        "03_chot",
    ]:
        (sp_dir / sub).mkdir(parents=True, exist_ok=True)

    today = datetime.date.today().isoformat()
    ho_so = sp_dir / f"ho_so_{code}.md"
    if not ho_so.exists():
        tpl = ROOT / "templates" / "MAU_HO_SO_10_MUC.md"
        if tpl.exists():
            body = tpl.read_text(encoding="utf-8")
            body = body.replace("{{MA_SP}}", code).replace("{{ASIN}}", args.asin).replace("{{TEN_SP}}", args.ten_sp).replace("{{NGAY}}", today)
        else:
            body = f"# HO SO SAN PHAM {code}: {args.ten_sp}\n- ASIN: {args.asin}\n- Link: https://www.amazon.com/dp/{args.asin}\n"
        ho_so.write_text(body, encoding="utf-8")

    state = {
        "ma_sp": code,
        "asin": args.asin,
        "ten_sp": args.ten_sp,
        "link_amazon": f"https://www.amazon.com/dp/{args.asin}",
        "link_affiliate": args.link_aff or "",
        "ngay_tao": today,
        "giai_doan": "THIET_LAP_SAN_PHAM",
        "cong_1a_duyet_sp_va_anh": False,
        "pilot_chot_mau": False,
        "pilot_clip_chuan": "",
        "pilot_ghi_chu_vat_ly": "",
        "so_lo_da_mo": 0,
        "ma_video_tiep_theo": 1,
    }
    save_state(sp_dir, state)

    used_log = sp_dir / "da_dung.json"
    if not used_log.exists():
        used_log.write_text(json.dumps({"codes": [], "captions": []}, ensure_ascii=False, indent=2), encoding="utf-8")

    metrics = sp_dir / "so_lieu_48h.tsv"
    if not metrics.exists():
        metrics.write_text(
            "date\tclip_code\tviews\thold_3s_pct\tavg_watch_s\tcomments\tlink_clicks\tamazon_orders\tnotes\n",
            encoding="utf-8",
        )

    print(f"[OK] Da khoi tao san pham: {sp_dir}")
    print(f"  - Ho so 10 muc : {ho_so}")
    print(f"  - Trang thai   : {state['giai_doan']} (Chua duyet Cong 1A)")


def cmd_mo_moi(args):
    sp_dir = find_sp_dir(args.ma_sp.upper())
    state = load_state(sp_dir)
    state["cong_1a_duyet_sp_va_anh"] = True
    state["giai_doan"] = "CHAY_MOI_1_VIDEO_PILOT"
    num = state["ma_video_tiep_theo"]
    clip_code = f"{state['ma_sp']}-{num:03d}"
    pilot_file = sp_dir / "01_moi_pilot" / f"{clip_code}_pilot_13s.txt"
    if not pilot_file.exists():
        pilot_file.write_text(
            f"{clip_code}\n"
            "Vertical 9:16 raw ungraded handheld smartphone video, 13 seconds total, bright natural daylight, "
            "deep focus with everything sharply in focus, no on-screen text or watermarks, zero icons, zero symbols, "
            "zero signal waves, zero graphics, zero captions or subtitles.\n\n"
            "0-3.2s: [Mo ta canh 1 — toi thieu 2.0s, tu do sang tao kich ban & hook]\n\n"
            "3.2-6.5s: [Mo ta canh 2 — khoa 1 goc tinh khi demo san pham tu the uploaded product image]\n\n"
            "6.5-10s: [Mo ta canh 3 — chung minh cong dung vat ly that]\n\n"
            "10-13s: [Mo ta canh 4 — ket tu nhien, khong nhac chu camera/lens]\n\n"
            "Audio: [Mo ta am thanh / ASMR / nhac nen. Zero voiceover, zero narration, zero choir, zero singing.]\n",
            encoding="utf-8",
        )
    save_state(sp_dir, state)
    print(f"[OK] Da mo Pha Moi 1 Video (Pilot): {clip_code}")
    print(f"  - File nhap prompt : {pilot_file}")
    print(f"  - Kiem tra vat ly  : python src/lint_prompt.py \"{pilot_file}\"")


def cmd_chot_mau(args):
    sp_dir = find_sp_dir(args.ma_sp.upper())
    state = load_state(sp_dir)
    state["pilot_chot_mau"] = True
    state["pilot_clip_chuan"] = args.clip
    state["pilot_ghi_chu_vat_ly"] = args.ghi_chu
    state["giai_doan"] = "SAN_SANG_BUNG_LO"
    if state["ma_video_tiep_theo"] <= 1:
        state["ma_video_tiep_theo"] = 2
    save_state(sp_dir, state)
    print(f"[OK] DA CHOT MAU PILOT ({args.clip}) cho {state['ma_sp']}!")
    print(f"  - Khoa vat ly thang: {args.ghi_chu}")
    print(f"  - Bay gio co the bung lo: python src/viec.py mo-lo {state['ma_sp']} --so-luong 10")


def cmd_mo_lo(args):
    sp_dir = find_sp_dir(args.ma_sp.upper())
    state = load_state(sp_dir)
    if not state.get("pilot_chot_mau") and not args.bo_qua_pilot:
        print("[CHUA DUOC BUNG LO!] Ban can chay moi 1 video dat chuan vat ly truoc!")
        print(f"  -> Chay: python src/viec.py chot-mau {state['ma_sp']} --clip {state['ma_sp']}-001 --ghi-chu \"...\"")
        print("  -> (Hoac them --bo-qua-pilot neu muon mo lo ngay.)")
        sys.exit(1)

    lo_so = state["so_lo_da_mo"] + 1
    lo_dir = sp_dir / "02_lo_batch" / f"lo_{lo_so:02d}"
    lo_dir.mkdir(parents=True, exist_ok=True)
    lo_csv = lo_dir / "lo.csv"

    start_num = state["ma_video_tiep_theo"]
    end_num = start_num + args.so_luong - 1

    with lo_csv.open("w", encoding="utf-8-sig", newline="") as f:
        w = csv.writer(f)
        w.writerow(["ma_video", "y_tuong_ngan", "prompt", "caption", "comment_link"])
        for n in range(start_num, end_num + 1):
            w.writerow([f"{state['ma_sp']}-{n:03d}", "", "", "", ""])

    # Create Independent New-Chat QC prompt ready to copy-paste
    qc_tpl = lo_dir / "PHIEU_QC_PHIEN_MOI.md"
    qc_tpl.write_text(
        f"# PHIEU CHAM QC DOC LAP — {state['ma_sp']} · LO {lo_so:02d} ({state['ma_sp']}-{start_num:03d} -> {state['ma_sp']}-{end_num:03d})\n\n"
        "> **Huong dan:** Mo 1 hoi thoai AI HOAN TOAN MOI (khong dung phien da viet lo) va dan nguyen doan duoi day:\n\n"
        f"Hay dong vai Trong tai QC doc lap. Doc file ho so san pham `ho_so_{state['ma_sp']}.md`, "
        f"file luat vat ly `.agents/skills/04-vat-ly-va-prompt-flow/SKILL.md`, va cham file `lo.csv` cua Lo {lo_so:02d}.\n"
        "Chi cham 4 chot cung (DAT / LOAI — khong cham theo gu sang tao ca nhan):\n"
        "1. Dung 100% ngoai hinh, cong nang & dieu san pham KHONG lam?\n"
        "2. Dung vat ly tinh huong, vat 1 mat (khong nhin vao lung anh/man hinh), kich thuoc doi thuong (0 cm/mm), toi da 2-4 canh (>=2.0s/canh)?\n"
        "3. Khong nhac gia, khong hua hen y te, khong chu/icon tren hinh, <= 600 tu?\n"
        "4. Khong trung y tuong / trung caption trong lo?\n",
        encoding="utf-8",
    )

    state["so_lo_da_mo"] = lo_so
    state["ma_video_tiep_theo"] = end_num + 1
    state["giai_doan"] = f"DANG_VIET_LO_{lo_so:02d}"
    save_state(sp_dir, state)

    print(f"[OK] Da mo LO {lo_so:02d} ({args.so_luong} video: {state['ma_sp']}-{start_num:03d} .. {state['ma_sp']}-{end_num:03d})")
    print(f"  - File lo.csv      : {lo_csv}")
    print(f"  - Phieu QC doc lap : {qc_tpl}")
    print(f"  - Sau khi viet xong, chay: python src/viec.py kiem-lo {state['ma_sp']} --lo {lo_so}")


def cmd_kiem_lo(args):
    sp_dir = find_sp_dir(args.ma_sp.upper())
    lo_dir = sp_dir / "02_lo_batch" / f"lo_{args.lo:02d}"
    lo_csv = lo_dir / "lo.csv"
    used_log = sp_dir / "da_dung.json"
    if not lo_csv.exists():
        print(f"[ERROR] Khong tim thay {lo_csv}")
        sys.exit(1)

    lint_py = Path(__file__).resolve().parent / "lint_prompt.py"
    r = subprocess.run(
        [sys.executable, str(lint_py), str(lo_csv), "--duration", str(args.duration), "--used-log", str(used_log)]
    )
    if r.returncode == 0:
        giao = lo_dir / "giao.json"
        with lo_csv.open("r", encoding="utf-8-sig", newline="") as f:
            rows = list(csv.DictReader(f))
        giao.write_text(
            json.dumps({
                "ma_sp": args.ma_sp.upper(),
                "lo": args.lo,
                "so_dong": len(rows),
                "lint_errors": 0,
                "ngay_kiem": datetime.datetime.now().isoformat(timespec="seconds"),
                "san_sang_qc_doc_lap": True,
            }, ensure_ascii=False, indent=2),
            encoding="utf-8",
        )
        print(f"\n[OK] LO {args.lo:02d} DAT 0 ERROR! Da tao phieu giao: {giao}")
        print(f"  -> Buoc tiep theo: Mo hoi thoai moi va dan file {lo_dir / 'PHIEU_QC_PHIEN_MOI.md'} de QC doc lap.")
    else:
        print(f"\n[CHAN] LO {args.lo:02d} CON LOI! Sua het ERROR roi chay lai kiem-lo.")
        sys.exit(1)


def cmd_ghi_so_lieu(args):
    sp_dir = find_sp_dir(args.ma_sp.upper())
    metrics = sp_dir / "so_lieu_48h.tsv"
    today = datetime.date.today().isoformat()
    line = f"{today}\t{args.clip_code}\t{args.views}\t{args.hold3s}\t{args.avg}\t{args.comments}\t{args.clicks}\t{args.orders}\t{args.notes}\n"
    with metrics.open("a", encoding="utf-8") as f:
        f.write(line)
    print(f"[OK] Da ghi so lieu 48h cho {args.clip_code} vao {metrics}")


def cmd_trang_thai(args):
    if args.ma_sp:
        sp_dir = find_sp_dir(args.ma_sp.upper())
        print(json.dumps(load_state(sp_dir), ensure_ascii=False, indent=2))
    else:
        if not SP_ROOT.exists():
            print("Chua co san pham nao.")
            return
        for d in sorted(SP_ROOT.iterdir()):
            if d.is_dir() and (d / "trang_thai.json").exists():
                st = load_state(d)
                print(f"- {st['ma_sp']} | {st['ten_sp']} | Giai doan: {st['giai_doan']} | Pilot: {st['pilot_chot_mau']} | Lo: {st['so_lo_da_mo']}")


def main():
    parser = argparse.ArgumentParser(description="Quan ly quy trinh Affiliate Video Factory v3.0 (Pilot -> Batch)")
    sub = parser.add_subparsers(dest="cmd", required=True)

    sub.add_parser("cai-dat", help="Kiem tra cong cu cuc bo (Python, ffmpeg, yt-dlp, numpy)")

    p_tao = sub.add_parser("tao-sp", help="Khoi tao thu muc & ho so 10 muc cho san pham moi")
    p_tao.add_argument("ma_sp", help="Ma san pham (VD: PRD0001)")
    p_tao.add_argument("asin", help="Ma ASIN Amazon (VD: B09XHYNHB2)")
    p_tao.add_argument("ten_sp", help="Ten san pham")
    p_tao.add_argument("--link-aff", default="", help="Link affiliate da xac minh")

    p_moi = sub.add_parser("mo-moi", help="Mo Pha Moi 1 Video (Pilot) sau khi duyet Cong 1A")
    p_moi.add_argument("ma_sp")

    p_chot = sub.add_parser("chot-mau", help="Xac nhan 1 video moi dat chuan vat ly -> mo khoa bung lo")
    p_chot.add_argument("ma_sp")
    p_chot.add_argument("--clip", required=True, help="Ma clip moi dat chuan (VD: PRD0001-001)")
    p_chot.add_argument("--ghi-chu", default="Dat chuan vat ly & hinh anh san pham", help="Cac khoa vat ly da thang")

    p_lo = sub.add_parser("mo-lo", help="Mo 1 lo N video (lo.csv) sau khi da chot mau Pilot")
    p_lo.add_argument("ma_sp")
    p_lo.add_argument("--so-luong", type=int, default=10, help="So luong video trong lo (mac dinh 10)")
    p_lo.add_argument("--bo-qua-pilot", action="store_true", help="Cho phep mo lo ngay khong can chot pilot")

    p_kl = sub.add_parser("kiem-lo", help="Chay Linter 100% dong trong lo.csv + chong trung + xuat giao.json")
    p_kl.add_argument("ma_sp")
    p_kl.add_argument("--lo", type=int, required=True)
    p_kl.add_argument("--duration", type=int, default=13)

    p_sl = sub.add_parser("ghi-so-lieu", help="Ghi so lieu thuc te 48h vao so_lieu_48h.tsv")
    p_sl.add_argument("ma_sp")
    p_sl.add_argument("clip_code")
    p_sl.add_argument("--views", type=int, default=0)
    p_sl.add_argument("--hold3s", type=float, default=0.0)
    p_sl.add_argument("--avg", type=float, default=0.0)
    p_sl.add_argument("--comments", type=int, default=0)
    p_sl.add_argument("--clicks", type=int, default=0)
    p_sl.add_argument("--orders", type=int, default=0)
    p_sl.add_argument("--notes", default="")

    p_tt = sub.add_parser("trang-thai", help="Xem trang thai san pham")
    p_tt.add_argument("ma_sp", nargs="?", default="")

    args = parser.parse_args()
    {
        "cai-dat": cmd_cai_dat,
        "tao-sp": cmd_tao_sp,
        "mo-moi": cmd_mo_moi,
        "chot-mau": cmd_chot_mau,
        "mo-lo": cmd_mo_lo,
        "kiem-lo": cmd_kiem_lo,
        "ghi-so-lieu": cmd_ghi_so_lieu,
        "trang-thai": cmd_trang_thai,
    }[args.cmd](args)


if __name__ == "__main__":
    main()
