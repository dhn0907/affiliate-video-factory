#!/usr/bin/env python3
"""
src/lint_prompt.py — Bo kiem tra Vat Ly, San Pham & Tuan Thu cho Google Flow (Omni 1.2 Flash).
Chay da nen tang (Windows & macOS) bang Python 3.
Ho tro kiem 1 file prompt (.txt/.md) HOAC kiem 100% dong trong 1 lo (lo.csv) + chong trung ma & caption.

Usage:
    python src/lint_prompt.py path/to/prompt.txt [--duration 13]
    python src/lint_prompt.py path/to/lo.csv [--duration 13] [--used-log path/to/da_dung.json]
"""

import argparse
import csv
import json
import re
import sys
from pathlib import Path

SHOT_RX = re.compile(r"(?m)^\s*(\d+(?:\.\d+)?)\s*[-–—]\s*(\d+(?:\.\d+)?)\s*s\s*:")

BANNED_WORDS_CORE = [
    "cinematic", "studio lighting", "commercial", "flagship",
    "bokeh", "blur", "blurred", "blurry", "shallow depth of field",
    "optical bloom", "push-in", "dolly", "cartoon", "sticker",
]

BANNED_TRANSITIONS = [
    "dissolve", "dissolves", "cross-fade", "crossfade", "morph", "morphs", "morphing",
]

SPELLED_UNIT_RX = re.compile(
    r"\b(one|two|three|four|five|six|seven|eight|nine|ten|eleven|twelve|"
    r"thirteen|fourteen|fifteen|twenty|thirty|forty|fifty)\s+"
    r"(centimeters?|millimeters?|inches|feet|meters?)\b",
    re.IGNORECASE,
)

PRICE_RX = re.compile(
    r"(\$\s*\d|\b\d+\s*(dollars|bucks|% off)\b|"
    r"\b(discount|on sale|free shipping|promo code|limited time offer|half price)\b)",
    re.IGNORECASE,
)

PHYSICS_RX = re.compile(
    r"\b(levitating|levitates|floating in mid-?air|flies across|flying through the air|"
    r"teleports?|magically transforms?|morphed into|shapeshifts?)\b",
    re.IGNORECASE,
)

MEDICAL_RX = re.compile(
    r"\b(cures?|heals?|treats? disease|prevents? disease|clinically proven|"
    r"medical grade|doctor recommended|relieves? chronic pain|eliminates? anxiety)\b",
    re.IGNORECASE,
)


def parse_segments(text: str):
    matches = list(SHOT_RX.finditer(text))
    segs = []
    for i, m in enumerate(matches):
        start_idx = m.end()
        end_idx = matches[i + 1].start() if i + 1 < len(matches) else len(text)
        segs.append({
            "start": float(m.group(1)),
            "end": float(m.group(2)),
            "label": f"{m.group(1)}-{m.group(2)}s",
            "text": text[start_idx:end_idx],
        })
    return segs


def lint_one_prompt(code: str, text: str, duration: int = 13):
    issues = []
    text = text.strip()
    low = text.lower()
    words = len(re.findall(r"\S+", text))
    segs = parse_segments(text)
    max_scenes = 4 if duration <= 13 else 5

    def add(level, rule, msg):
        issues.append({"level": level, "rule": rule, "message": msg})

    # R1: Format, duration & scene timing (Ironclad Physics Lock)
    if "9:16" not in low:
        add("ERROR", "R1-RATIO", "Thieu ty le khung hinh '9:16'.")
    if not re.search(rf"\b{duration}\s*(-?second|s\b)", low):
        add("ERROR", "R1-DUR", f"Thieu thoi luong '{duration} seconds' hoac '{duration}s'.")
    if len(segs) == 0:
        add("ERROR", "R1-SCENES", "Chua co moc giay canh (VD: 0-3s:, 3-6.5s:...).")
    else:
        if len(segs) > max_scenes:
            add("ERROR", "R1-MAXSC", f"Qua nhieu canh ({len(segs)} canh > tran {max_scenes} canh cho {duration}s -> Flow de loi vat ly).")
        if abs(segs[0]["start"]) > 0.05:
            add("ERROR", "R1-START", f"Canh dau phai bat dau tu 0s (hien la {segs[0]['start']}s).")
        if abs(segs[-1]["end"] - duration) > 0.5:
            add("ERROR", "R1-END", f"Canh cuoi ket thuc o {segs[-1]['end']}s, khong khop thoi luong {duration}s.")
        for i, s in enumerate(segs):
            seg_len = round(s["end"] - s["start"], 2)
            if seg_len < 2.0:
                add("ERROR", "R1-SHORT", f"Canh {s['label']} qua ngan ({seg_len}s < 2.0s -> Flow bi dinh tay/bien hinh).")
            if i > 0 and abs(s["start"] - segs[i - 1]["end"]) > 0.15:
                add("ERROR", "R1-GAP", f"Moc giay bi ho/chong giua {segs[i-1]['label']} va {s['label']}.")

    # R2: Word ceiling (Hard 600 ceiling, 250-450 sweet spot)
    if words > 600:
        add("ERROR", "R2-LEN", f"Prompt qua dai ({words} tu > tran cung 600 tu -> Flow qua tai tri nho sinh loi vat ly).")
    elif words < 120:
        add("WARN", "R2-LEN", f"Prompt hoi mong ({words} tu; diem ngot 250-450 tu).")
    elif words > 480:
        add("WARN", "R2-LEN", f"Prompt hoi dai ({words} tu; khuyen nghi gon 250-450 tu de AI tap trung toi da).")

    # R3: Reference image & clean structure
    if "uploaded product image" not in low and "uploaded reference" not in low:
        add("ERROR", "R3-REF", "Thieu cum khoa anh tham chieu ('the uploaded product image').")
    if re.search(r"\.(png|jpg|jpeg|webp)\b", low):
        add("ERROR", "R3-FILE", "Khong ghi ten file .png/.jpg vao trong Prompt.")
    if re.search(r"(?m)^\s*(HOOK|SCENE\s*\d|PROMPT|AVOID)\s*:", text):
        add("ERROR", "R3-LABEL", "Khong dung nhan ky thuat (HOOK:, SCENE 1:, AVOID:) trong Prompt.")

    # R4: Clean screen (0 text/icons/waves)
    if "no on-screen text" not in low and "no added text" not in low:
        add("ERROR", "R4-TEXT", "Thieu khoa sach chu tren man hinh ('no on-screen text or watermarks').")
    if "zero icons" not in low and "no icons" not in low:
        add("WARN", "R4-ICON", "Khuyen nghi them 'zero icons, zero symbols, zero signal waves' de chan Flow ve loa/song Wi-Fi.")

    # R5: Clean audio
    if re.search(r"\b(voiceover|voice-over|narration|narrator)\b", low) and "zero voiceover" not in low and "no voiceover" not in low:
        add("ERROR", "R5-VO", "Cam dung voiceover/narration (chi dung thoai tu nhien hoac ASMR/nhac).")
    if re.search(r"\b(choir|singing|vocals)\b", low) and "zero choir" not in low and "no choir" not in low:
        add("ERROR", "R5-CHOIR", "Cam choir/singing (Flow de sinh tieng tho la) -> ghi ro 'zero choir, zero singing'.")

    # R6: Scale Lock (0 cm/mm, 0 spelled-out measurement units)
    m_cm = re.search(r"\b\d+(?:\.\d+)?\s*(cm|mm)\b", low)
    if m_cm:
        add("ERROR", "R6-SCALE", f"Cam ghi so do '{m_cm.group(0)}' -> khoa kich thuoc bang vat doi thuong.")
    m_sp = SPELLED_UNIT_RX.search(low)
    if m_sp:
        add("ERROR", "R6-UNIT", f"Cam so do viet bang chu ('{m_sp.group(0)}') -> doi sang vat doi thuong.")

    # R7: Banned fake-TVC words & bleed transitions
    for bw in BANNED_WORDS_CORE:
        if re.search(rf"\b{re.escape(bw)}\b", low):
            add("ERROR", "R7-WORD", f"Tu cam gay gia/loi hinh: '{bw}'.")
    for bt in BANNED_TRANSITIONS:
        if re.search(rf"\b{re.escape(bt)}\b", low):
            add("ERROR", "R7-TRANS", f"Chuyen canh gay BLEED bi cam: '{bt}'.")

    # R8: Deep focus
    if "deep focus" not in low and "sharply in focus" not in low:
        add("WARN", "R8-FOCUS", "Khuyen nghi them 'deep focus' hoac 'sharply in focus' de giu chat dien thoai that.")

    # R9: Natural ending (no staring at camera)
    if segs:
        end_low = segs[-1]["text"].lower()
        if re.search(r"\b(camera|lens)\b", end_low):
            add("ERROR", "R9-END", f"Canh cuoi {segs[-1]['label']} nhac 'camera/lens' (de khien nhan vat nhin cham cham ong kinh).")

    # R10-R12: Compliance & Anti-hallucination physics
    m_price = PRICE_RX.search(low)
    if m_price:
        add("ERROR", "R10-PRICE", f"Cam nhac gia/khuyen mai ('{m_price.group(0)}') (Luat Amazon Associates & FTC).")
    m_phys = PHYSICS_RX.search(low)
    if m_phys:
        add("ERROR", "R11-PHYS", f"Cam hanh dong phi vat ly/bien hinh ('{m_phys.group(0)}').")
    m_med = MEDICAL_RX.search(low)
    if m_med:
        add("ERROR", "R12-MED", f"Cam hua hen y te/chua benh ('{m_med.group(0)}') (Luat FTC & Amazon).")

    return {"code": code, "words": words, "scenes": len(segs), "issues": issues}


def load_used_log(path: Path):
    if path and path.exists():
        try:
            data = json.loads(path.read_text(encoding="utf-8"))
            return set(data.get("codes", [])), set(c.strip().lower() for c in data.get("captions", []) if c)
        except Exception:
            pass
    return set(), set()


def main():
    parser = argparse.ArgumentParser(description="Linter Vat Ly & Tuan Thu Google Flow (Single .txt or Batch lo.csv)")
    parser.add_argument("input_path", help="Duong dan file .txt/.md hoac file lo.csv")
    parser.add_argument("--duration", type=int, default=13, help="Thoi luong muc tieu (mac dinh 13s)")
    parser.add_argument("--used-log", default="", help="Duong dan file da_dung.json de chong trung ma & caption")
    args = parser.parse_args()

    p = Path(args.input_path)
    if not p.exists():
        print(f"[ERROR] Khong tim thay file: {p}")
        sys.exit(1)

    used_codes, used_captions = load_used_log(Path(args.used_log)) if args.used_log else (set(), set())
    seen_codes, seen_captions = set(), set()
    rows = []

    if p.suffix.lower() == ".csv":
        with p.open("r", encoding="utf-8-sig", newline="") as f:
            reader = csv.DictReader(f)
            for idx, row in enumerate(reader, start=1):
                code = (row.get("ma_video") or row.get("code") or f"ROW-{idx}").strip()
                prompt = (row.get("prompt") or "").strip()
                caption = (row.get("caption") or "").strip()
                rows.append((code, prompt, caption))
    else:
        raw = p.read_text(encoding="utf-8-sig").strip()
        lines = raw.splitlines()
        if lines and re.match(r"^[A-Z0-9_-]{3,20}$", lines[0].strip()):
            code = lines[0].strip()
            body = "\n".join(lines[1:]).strip()
        else:
            code = p.stem
            body = raw
        rows.append((code, body, ""))

    total_err = 0
    total_warn = 0
    print("=" * 64)
    print(f" LINTER VAT LY & TUAN THU ({args.duration}s) | File: {p.name}")
    print("=" * 64)

    for code, prompt, caption in rows:
        res = lint_one_prompt(code, prompt, args.duration)
        issues = res["issues"]

        # Duplicate checks (especially for batch lo.csv)
        if code in seen_codes:
            issues.append({"level": "ERROR", "rule": "DUP-CODE", f"message": f"Trung ma video '{code}' ngay trong lo."})
        if code in used_codes:
            issues.append({"level": "ERROR", "rule": "DUP-OLD", f"message": f"Ma video '{code}' da dung o lo truoc."})
        seen_codes.add(code)

        if caption:
            cap_low = caption.lower()
            if cap_low in seen_captions:
                issues.append({"level": "ERROR", "rule": "DUP-CAP", "message": "Trung caption ngay trong lo."})
            if cap_low in used_captions:
                issues.append({"level": "ERROR", "rule": "DUP-CAPOLD", "message": "Trung caption voi lo cu."})
            seen_captions.add(cap_low)
            if PRICE_RX.search(caption):
                issues.append({"level": "ERROR", "rule": "CAP-PRICE", "message": "Caption co nhac gia/khuyen mai (cam)."})

        errs = [x for x in issues if x["level"] == "ERROR"]
        warns = [x for x in issues if x["level"] == "WARN"]
        total_err += len(errs)
        total_warn += len(warns)

        tag = "KHONG DAT" if errs else ("DAT (CANH BAO)" if warns else "DAT 100%")
        print(f"\n[{tag}] {code} ({res['words']} tu | {res['scenes']} canh)")
        for x in issues:
            print(f"  [{x['level']:<5}] {x['rule']:<10} {x['message']}")

    print("\n" + "-" * 64)
    print(f"TONG KET: {len(rows)} prompt | {total_err} ERROR | {total_warn} WARN")
    sys.exit(1 if total_err > 0 else 0)


if __name__ == "__main__":
    main()
