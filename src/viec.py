#!/usr/bin/env python3
"""
src/viec.py — Bo quan ly quy trinh san xuat video AI Affiliate (Windows & macOS).
Quy trinh 2 Pha: "Chay Moi 1 Video Chuan (Pilot) -> Bung 1 Lo Video (Batch lo.csv)".

Windows dung "python", macOS dung "python3":
    python src/viec.py cai-dat
    python src/viec.py tao-sp P001 <ASIN> "Ten san pham" [--link-aff <link>] [--hashtag TenSanPham]
    python src/viec.py cap-nhat-sp P001 [--link-aff <link>] [--hashtag TenSanPham]
    python src/viec.py duyet-1a P001                 (CHI chay sau khi nguoi dung noi duyet)
    python src/viec.py mo-moi P001
    python src/viec.py chot-mau P001 --clip P001-V0001 --video <file.mp4> --ghi-chu "Goc tinh ban go"
    python src/viec.py mo-lo P001 --so-luong 10
    python src/viec.py kiem-lo P001 --lo 1           (kiem prompt; caption/comment trong thi WARN)
    python src/viec.py loai P001 P001-V0003 --ly-do "Mep hop bi meo"   (CHI chay khi nguoi dung quyet dinh loai)
    python src/viec.py loai P001 P001-V0003 --bo     (bo danh dau neu loai nham)
    python src/viec.py chot-giao P001 --lo 1         (buoc cuoi; caption/comment trong thi ERROR)
    python src/viec.py ghi-so-lieu P001 P001-V0001 --views 2500 --hold3s 52.5
    python src/viec.py trang-thai [P001]

Lo 0 la video moi: kiem-lo/chot-giao P001 --lo 0.
"""

import argparse
import csv
import datetime
import json
import os
import re
import sys
import unicodedata
from pathlib import Path

import lint_prompt as lint
from chung import (MA_SP_RX, MA_VIDEO_RX, ROOT, doc_media, find_bin, lenh_python, ma_video, sha256,
                   sua_console)

DATA_DIR = ROOT / "du-lieu"
SP_ROOT = DATA_DIR / "san-pham"
DROP_DIR = DATA_DIR / "00_DROP_HERE"
VIEC = f"{lenh_python()} src/viec.py"
DUOI_ANH = (".jpg", ".jpeg", ".png", ".webp")


def dung(msg: str):
    print(f"[ERROR] {msg}")
    sys.exit(1)


# ---- Doc / ghi trang thai ----
def ghi_json(path: Path, data):
    """Ghi qua file tam roi thay, de mat dien giua chung khong lam hong file cu."""
    tmp = path.with_name(path.name + ".tmp")
    tmp.write_text(json.dumps(data, ensure_ascii=False, indent=2), encoding="utf-8")
    os.replace(tmp, path)


def doc_json(path: Path):
    if not path.exists():
        dung(f"Khong tim thay {path}")
    try:
        return json.loads(path.read_text(encoding="utf-8-sig"))
    except ValueError as e:
        dung(f"File hong, khong doc duoc: {path} ({e})")


def save_state(sp_dir: Path, state: dict):
    ghi_json(sp_dir / "trang_thai.json", state)


def chuan_ma_sp(raw: str) -> str:
    code = raw.strip().upper()
    if not MA_SP_RX.fullmatch(code):
        dung(f"Ma san pham '{raw}' sai dang. Dung: chu P va 3 chu so, VD P001. "
             "Neu nguoi dung chua dua ma thi hoi, khong tu dat.")
    return code


def thu_muc_cua(code: str):
    if not SP_ROOT.exists():
        return []
    return [d for d in sorted(SP_ROOT.iterdir()) if d.is_dir() and (d.name == code or d.name.startswith(code + "_"))]


def mo_sp(raw_code: str):
    """Tra ve (thu_muc, trang_thai) cua dung ma san pham."""
    code = chuan_ma_sp(raw_code)
    matches = thu_muc_cua(code)
    if not matches:
        dung(f"Khong tim thay san pham {code} trong {SP_ROOT}")
    if len(matches) > 1:
        dung(f"Co {len(matches)} thu muc cung ma {code}: {', '.join(d.name for d in matches)}. Hoi nguoi dung giu thu muc nao.")
    return matches[0], doc_json(matches[0] / "trang_thai.json")


# ---- Hashtag & link ----
def hashtag_tu_ten(ten: str) -> str:
    """Bo dau, viet lien; cat theo tu de caption con cho cho noi dung."""
    s = unicodedata.normalize("NFKD", ten.replace("đ", "d").replace("Đ", "D"))
    s = "".join(c for c in s if not unicodedata.combining(c))
    out = ""
    for tu in re.findall(r"[^\W_]+", s):
        if out and len(out) + len(tu) > 25:
            break
        out += tu[:1].upper() + tu[1:]
    return "#" + out[:25]


def chuan_hashtag(raw: str) -> str:
    tag = "#" + unicodedata.normalize("NFC", raw.strip()).lstrip("#")
    if not re.fullmatch(r"#\w+", tag) or not re.search(r"[^\W\d_]", tag) or tag.casefold() == "#ad":
        dung(f"Hashtag san pham '{raw}' khong hop le. Dat bang --hashtag, viet lien khong dau cach, khac '#ad'.")
    if lint.tim_gia(tag):
        dung(f"Hashtag '{tag}' nhac gia/khuyen mai. Chon hashtag khac bang --hashtag.")
    return tag


def chuan_link(raw: str) -> str:
    link = raw.strip()
    if not link:
        return ""
    if not re.fullmatch(r"https?://[^\s/]+\.[^\s/]+/\S+", link) or lint.tim_link(link) != [(0, link)]:
        dung(f"Link affiliate '{raw}' khong hop le. Can nguyen link nguoi dung dua, bat dau bang https://")
    if re.search(r"//(www\.)?amazon\.", link, re.I) and "tag=" not in link:
        print("[CANH BAO] Link Amazon nay khong co 'tag=', co the chua phai link affiliate. Hoi lai nguoi dung.")
    return link


# ---- Cong 1A ----
def tach_muc(text: str) -> dict:
    """{so_muc: noi_dung} theo cac tieu de '## N.'."""
    parts = re.split(r"(?m)^##[ \t]*(\d+)\.[^\n]*$", text)
    return {int(parts[i]): parts[i + 1] for i in range(1, len(parts) - 1, 2)}


def van_tay_ho_so(text: str) -> str:
    """Bo muc 10 (nhat ky, duoc ghi them sau khi duyet) va khac biet xuong dong Windows/macOS."""
    text = text.replace("\r\n", "\n")
    text = re.sub(r"(?ms)^##[ \t]*10\..*?(?=^##[ \t]|\Z)", "", text)
    return sha256(text.strip().encode("utf-8"))


def o_trong_ho_so(text: str):
    """Cac cho con chua dien trong muc 1-9."""
    loi = []
    if "{{" in text:
        loi.append("Con bien mau {{...}} o phan dau.")
    muc = tach_muc(text)
    o_mau = re.compile(r"<(?!https?://|/?(?:br|b|i|u|sub|sup)\b)(?:\.\.\.|…|[^\W\d][^<>\n]*)>")
    for n in range(1, 10):
        if n not in muc:
            loi.append(f"Thieu muc {n}.")
            continue
        for m in o_mau.finditer(muc[n]):
            loi.append(f"Muc {n} con o mau: {m.group(0)[:60]}")
        dong = [d for d in muc[n].splitlines() if d.strip() and d.strip() != "---"]
        if not dong:
            loi.append(f"Muc {n} dang trong.")
        for i, d in enumerate(dong):
            m = re.match(r"(\s*)(?:[-*]|\d+\.)(?:\s+|$)(?:(\*{1,2})(.+?)\2\s*:?)?(.*)$", d)
            if not m:
                continue
            gia_tri = m.group(4).strip().strip("`*").strip()
            co_con = i + 1 < len(dong) and len(dong[i + 1]) - len(dong[i + 1].lstrip()) > len(m.group(1))
            if gia_tri.upper() in {"", "...", "…", "?", "TODO", "TBD"} and not co_con:
                loi.append(f"Muc {n} chua dien: {(m.group(3) or d).strip()[:60]}")
    return loi


def tim_anh_tham_chieu(sp_dir: Path, code: str) -> Path:
    goc = sp_dir / "00_goc"
    anh = [p for p in sorted(goc.glob(f"{code}_ai-ref.*")) if p.suffix.lower() in DUOI_ANH]
    if not anh:
        dung(f"Chua co anh tham chieu {goc / (code + '_ai-ref.jpg')}")
    if len(anh) > 1:
        dung(f"Chi duoc 1 anh tham chieu, dang co: {', '.join(p.name for p in anh)}. Hoi nguoi dung giu tam nao.")
    return anh[0]


def dau_van_1a(sp_dir: Path, code: str) -> dict:
    ho_so = sp_dir / f"ho_so_{code}.md"
    if not ho_so.exists():
        dung(f"Khong tim thay ho so {ho_so}")
    anh = tim_anh_tham_chieu(sp_dir, code)
    return {
        "anh": anh.name,
        "anh_sha256": sha256(anh.read_bytes()),
        "ho_so_sha256": van_tay_ho_so(ho_so.read_text(encoding="utf-8-sig")),
    }


def doi_cong_1a(sp_dir: Path, state: dict):
    """Dung neu chua duyet Cong 1A, hoac anh/ho so da doi sau khi duyet."""
    code = state["ma_sp"]
    da = state.get("duyet_1a")
    if not da:
        dung(f"Chua duyet Cong 1A. Trinh ho so va anh cho nguoi dung; ho noi duyet thi chay: {VIEC} duyet-1a {code}")
    nay = dau_van_1a(sp_dir, code)
    doi = [ten for ten, k in (("anh tham chieu", "anh_sha256"), ("ho so", "ho_so_sha256")) if nay[k] != da.get(k)]
    if doi:
        dung(f"{' va '.join(doi).capitalize()} da doi sau khi duyet. Trinh nguoi dung xem lai; ho noi duyet thi chay: {VIEC} duyet-1a {code}")


def bay_gio() -> str:
    return datetime.datetime.now().isoformat(timespec="seconds")


# ---- Ma video & nhat ky da dung ----
def cap_ma(state: dict, so_luong: int):
    """Cap ma lien tuc, tang dan, khong dung lai."""
    dau = state["ma_video_tiep_theo"]
    if dau + so_luong - 1 > 9999:
        dung("Het ma video (toi da V9999 cho mot san pham).")
    state["ma_video_tiep_theo"] = dau + so_luong
    return [ma_video(state["ma_sp"], n) for n in range(dau, dau + so_luong)]


def ghi_da_dung(sp_dir: Path, lo_so: int, rows):
    """Thay ban ghi cu cua chinh lo nay, giu nguyen cac lo khac."""
    path = sp_dir / "da_dung.json"
    giu = [b for b in doc_json(path)["ban_ghi"] if b["lo"] != lo_so]
    moi = [{
        "lo": lo_so,
        "ma": r["ma_video"].strip(),
        "prompt": lint.dau_van_prompt(r["prompt"]),
        "caption": lint.chuan_caption(r["caption"]),
    } for r in rows]
    ghi_json(path, {"ban_ghi": giu + moi})


def tao_lo_csv(path: Path, rows):
    """Tao lo.csv moi. Mo bang che do 'x' nen khong bao gio ghi de file da co."""
    path.parent.mkdir(parents=True, exist_ok=True)
    try:
        with path.open("x", encoding="utf-8-sig", newline="") as f:
            w = csv.writer(f)
            w.writerow(lint.COT_LO)
            w.writerows(rows)
    except FileExistsError:
        dung(f"Da co san {path}, khong ghi de. Trang thai va thu muc lo dang lech nhau: "
             "hoi nguoi dung truoc khi doi ten hoac chuyen file do di.")


def thu_muc_lo(sp_dir: Path, lo_so: int) -> Path:
    return sp_dir / "01_moi_pilot" if lo_so == 0 else sp_dir / "02_lo_batch" / f"lo_{lo_so:02d}"


# ---- Lenh ----
def cmd_cai_dat(_args):
    SP_ROOT.mkdir(parents=True, exist_ok=True)
    DROP_DIR.mkdir(parents=True, exist_ok=True)
    print("=" * 60)
    print(" AFFILIATE VIDEO FACTORY v3.1 — KIEM TRA HE THONG")
    print("=" * 60)
    print(f"  [OK]   python   -> {sys.executable} ({sys.version.split()[0]})")
    if sys.version_info < (3, 9):
        print("  [THIEU] Can Python 3.9 tro len.")
    for tool in ["ffmpeg", "ffprobe", "yt-dlp", "rea-video"]:
        path = find_bin(tool)
        if path:
            print(f"  [OK]   {tool:<9} -> {path}")
        elif tool == "yt-dlp":
            print(f"  [TUY CHON] {tool:<9} -> Chua tim thay (can khi tai clip viral mau)")
        elif tool == "rea-video":
            print(f"  [TUY CHON] {tool:<9} -> Chua tim thay (cai them neu muon mo sau clip viral mau)")
        else:
            print(f"  [THIEU] {tool:<8} -> Chua tim thay (CAN CAI de chot mau va QA video)")
    try:
        import numpy  # noqa: F401
        print("  [OK]   numpy    -> San sang chay tempo.py (bat giay chet)")
    except ImportError:
        print(f"  [TUY CHON] numpy -> Chay '{lenh_python()} -m pip install numpy' neu muon bat giay chet bang tempo.py")
    print(f"\nSan sang! Buoc tiep theo: {VIEC} tao-sp P001 <ASIN> \"<Ten SP>\"")


def cmd_tao_sp(args):
    code = chuan_ma_sp(args.ma_sp)
    asin = args.asin.strip().upper()
    ten = " ".join(args.ten_sp.split())
    if not re.fullmatch(r"[A-Z0-9]{10}", asin):
        dung(f"ASIN '{args.asin}' sai dang (10 chu cai/chu so, nam sau /dp/ trong link Amazon).")
    if not ten:
        dung("Thieu ten san pham.")
    hashtag = chuan_hashtag(args.hashtag or hashtag_tu_ten(ten))
    link = chuan_link(args.link_aff)
    da_co = thu_muc_cua(code)
    if da_co:
        dung(f"Ma {code} da co: {da_co[0]}. Khong tao lai de tranh mat du lieu. "
             f"Doi link/hashtag: {VIEC} cap-nhat-sp {code}. San pham khac: hoi nguoi dung ma moi.")

    slug = re.sub(r"[^A-Za-z0-9]+", "-", hashtag_tu_ten(ten)[1:] if not ten.isascii() else ten).strip("-")[:45].strip("-")
    sp_dir = SP_ROOT / (f"{code}_{slug}" if slug else code)
    for sub in ["00_goc/anh-goc", "00_goc/tham-chieu-viral", "01_moi_pilot", "02_lo_batch", "03_chot"]:
        (sp_dir / sub).mkdir(parents=True, exist_ok=True)

    today = datetime.date.today().isoformat()
    ho_so = sp_dir / f"ho_so_{code}.md"
    body = (ROOT / "templates" / "MAU_HO_SO_10_MUC.md").read_text(encoding="utf-8")
    for k, v in {"MA_SP": code, "ASIN": asin, "TEN_SP": ten, "NGAY": today}.items():
        body = body.replace("{{" + k + "}}", v)
    ho_so.write_text(body, encoding="utf-8")
    ghi_json(sp_dir / "da_dung.json", {"ban_ghi": []})
    (sp_dir / "so_lieu_48h.tsv").write_text(
        "date\tclip_code\tviews\thold_3s_pct\tavg_watch_s\tcomments\tlink_clicks\tamazon_orders\tnotes\n",
        encoding="utf-8",
    )
    state = {
        "ma_sp": code,
        "asin": asin,
        "ten_sp": ten,
        "hashtag_sp": hashtag,
        "link_amazon": f"https://www.amazon.com/dp/{asin}",
        "link_affiliate": link,
        "ngay_tao": today,
        "giai_doan": "THIET_LAP_SAN_PHAM",
        "duyet_1a": None,
        "pilot_ma": "",
        "pilot_chot_mau": False,
        "pilot_video": "",
        "pilot_ghi_chu_vat_ly": "",
        "so_lo_da_mo": 0,
        "cac_lo": {},
        "video_loai": {},
        "ma_video_tiep_theo": 1,
    }
    save_state(sp_dir, state)

    print(f"[OK] Da khoi tao san pham: {sp_dir}")
    print(f"  - Ho so 10 muc  : {ho_so}")
    print(f"  - Anh tham chieu: {sp_dir / '00_goc' / (code + '_ai-ref.jpg')} (can tao)")
    print(f"  - Hashtag SP    : {hashtag} (doi bang cap-nhat-sp --hashtag)")
    print(f"  - Link affiliate: {link or 'CHUA CO — hoi nguoi dung, khong tu ghep'}")
    print("  - Cong 1A       : chua duyet")


def cmd_cap_nhat_sp(args):
    sp_dir, state = mo_sp(args.ma_sp)
    if args.link_aff is None and args.hashtag is None:
        dung("Can --link-aff hoac --hashtag.")
    if args.link_aff is not None:
        state["link_affiliate"] = chuan_link(args.link_aff)
    if args.hashtag is not None:
        state["hashtag_sp"] = chuan_hashtag(args.hashtag)
    save_state(sp_dir, state)
    print(f"[OK] {state['ma_sp']}: hashtag {state['hashtag_sp']} | link {state['link_affiliate'] or 'CHUA CO'}")


def cmd_duyet_1a(args):
    sp_dir, state = mo_sp(args.ma_sp)
    code = state["ma_sp"]
    anh = tim_anh_tham_chieu(sp_dir, code)
    ffprobe = find_bin("ffprobe")
    if not ffprobe:
        dung("Can ffprobe de kiem anh tham chieu. Cai ffmpeg roi chay lai.")
    try:
        info = doc_media(ffprobe, anh)
    except ValueError as e:
        dung(f"Khong doc duoc anh tham chieu {anh}: {e}")
    if abs(info["width"] / info["height"] - 16 / 9) > 0.03:
        print(f"[CANH BAO] Anh tham chieu {info['width']}x{info['height']}, khong phai 16:9.")
    dau_van = dau_van_1a(sp_dir, code)
    trong = o_trong_ho_so((sp_dir / f"ho_so_{code}.md").read_text(encoding="utf-8-sig"))
    if trong:
        print(f"[ERROR] Ho so con {len(trong)} cho chua dien:")
        for t in trong:
            print(f"  - {t}")
        sys.exit(1)
    state["duyet_1a"] = {"luc": bay_gio(), **dau_van}
    if state["giai_doan"] == "THIET_LAP_SAN_PHAM":
        state["giai_doan"] = "DA_DUYET_1A"
    save_state(sp_dir, state)
    print(f"[OK] DA DUYET CONG 1A cho {code} (anh {anh.name} + ho so).")
    print("  - Anh hoac ho so (muc 1-9) doi sau luc nay thi phai duyet lai.")
    print(f"  - Buoc tiep theo: {VIEC} mo-moi {code}")


def cmd_mo_moi(args):
    sp_dir, state = mo_sp(args.ma_sp)
    doi_cong_1a(sp_dir, state)
    if state["pilot_chot_mau"]:
        dung(f"Da chot mau {state['pilot_ma']}. Lam video moi thi mo lo: {VIEC} mo-lo {state['ma_sp']} --so-luong N")
    if not state["pilot_ma"]:
        state["pilot_ma"] = cap_ma(state, 1)[0]
        state["giai_doan"] = "CHAY_MOI_1_VIDEO_PILOT"
        save_state(sp_dir, state)
    clip_code = state["pilot_ma"]
    pilot_file = sp_dir / "01_moi_pilot" / f"{clip_code}_pilot.txt"
    if not pilot_file.exists():
        pilot_file.write_text(
            f"{clip_code}\n"
            "Vertical 9:16 raw ungraded handheld smartphone video, 13 seconds total, bright natural daylight, "
            "deep focus with everything sharply in focus, no on-screen text or watermarks, zero icons, zero symbols, "
            "zero signal waves, zero graphics, zero captions or subtitles.\n\n"
            "0-3.2s: [Mo ta canh 1 — tu do sang tao kich ban & hook]\n\n"
            "3.2-6.5s: [Mo ta canh 2 — khoa 1 goc tinh khi demo san pham tu the uploaded product image]\n\n"
            "6.5-10s: [Mo ta canh 3 — chung minh cong dung vat ly that]\n\n"
            "10-13s: [Mo ta canh 4 — ket tu nhien, mat nhin san pham hoac nguoi trong canh]\n\n"
            "Audio: [Mo ta am thanh / ASMR / nhac nen]. Zero voiceover, zero narration, zero choir, zero singing.\n",
            encoding="utf-8",
        )
    print(f"[OK] Pha Moi 1 Video (Pilot): {clip_code}")
    print(f"  - File nhap prompt : {pilot_file}")
    print("  - Dong dau la ma video de quan ly; chi dan phan duoi dong do vao Flow.")
    print(f"  - Kiem tra vat ly  : {lenh_python()} src/lint_prompt.py \"{pilot_file}\"")


def cmd_chot_mau(args):
    sp_dir, state = mo_sp(args.ma_sp)
    code = state["ma_sp"]
    if not state["pilot_ma"]:
        dung(f"Chua mo pilot. Chay: {VIEC} mo-moi {code}")
    if state["pilot_chot_mau"]:
        dung(f"Da chot mau {state['pilot_ma']} truoc do, khong chot lai.")
    if args.clip.strip().upper() != state["pilot_ma"]:
        dung(f"Ma clip '{args.clip}' khong phai pilot da mo ({state['pilot_ma']}).")
    doi_cong_1a(sp_dir, state)

    video = Path(args.video).expanduser()
    if not video.is_file():
        dung(f"Khong tim thay file video: {video}")
    ffprobe = find_bin("ffprobe")
    if not ffprobe:
        dung("Khong tim thay ffprobe. Cai ffmpeg roi chay lai.")
    try:
        info = doc_media(ffprobe, video)
    except ValueError as e:
        dung(f"ffprobe khong doc duoc video {video}: {e}")
    if info["la_anh"] or info["duration"] < 1:
        dung(f"{video} khong phai video that (thoi luong {info['duration']:.2f}s).")

    # Pilot thanh lo 0: kiem va chot giao caption/comment bang cung bo lenh voi lo thuong.
    txt = sp_dir / "01_moi_pilot" / f"{state['pilot_ma']}_pilot.txt"
    prompt = lint.doc_prompt_txt(txt)[1] if txt.exists() else ""
    if lint.O_MAU_RX.search(prompt):
        prompt = ""
    if not prompt:
        print(f"[CANH BAO] {txt.name} chua co prompt that. Dien prompt da chay vao 01_moi_pilot/lo.csv.")
    row = dict.fromkeys(lint.COT_LO, "")
    row.update(ma_video=state["pilot_ma"], y_tuong_ngan="Video moi", prompt=prompt)
    tao_lo_csv(thu_muc_lo(sp_dir, 0) / "lo.csv", [[row[c] for c in lint.COT_LO]])
    if prompt:
        ghi_da_dung(sp_dir, 0, [row])

    try:
        ten_video = video.resolve().relative_to(ROOT.resolve()).as_posix()
    except ValueError:
        ten_video = video.name
    state["cac_lo"]["0"] = [state["pilot_ma"]]
    state["pilot_chot_mau"] = True
    state["pilot_video"] = ten_video
    state["pilot_ghi_chu_vat_ly"] = args.ghi_chu
    state["giai_doan"] = "SAN_SANG_BUNG_LO"
    save_state(sp_dir, state)
    print(f"[OK] DA CHOT MAU PILOT {state['pilot_ma']} ({ten_video}, {info['duration']:.1f}s)")
    print(f"  - Khoa vat ly thang: {args.ghi_chu}")
    print(f"  - Caption/comment cua pilot: dien vao {thu_muc_lo(sp_dir, 0) / 'lo.csv'} roi chay {VIEC} chot-giao {code} --lo 0")
    print(f"  - Bung lo: {VIEC} mo-lo {code} --so-luong 10")


def cmd_mo_lo(args):
    sp_dir, state = mo_sp(args.ma_sp)
    code = state["ma_sp"]
    if args.so_luong < 1:
        dung("--so-luong phai tu 1 tro len.")
    doi_cong_1a(sp_dir, state)
    if not state["pilot_chot_mau"] and not args.bo_qua_pilot:
        dung("Chua duoc bung lo: can 1 video moi dat chuan vat ly truoc.\n"
             f"  -> {VIEC} mo-moi {code}, chay Flow, roi {VIEC} chot-mau {code} --clip <MA> --video <FILE>\n"
             "  -> Chi them --bo-qua-pilot khi nguoi dung chu dong yeu cau.")

    lo_so = state["so_lo_da_mo"] + 1
    lo_dir = thu_muc_lo(sp_dir, lo_so)
    lo_csv = lo_dir / "lo.csv"
    codes = cap_ma(state, args.so_luong)
    tao_lo_csv(lo_csv, [[c, "", "", "", ""] for c in codes])
    state["so_lo_da_mo"] = lo_so
    state["cac_lo"][str(lo_so)] = codes
    state["giai_doan"] = f"DANG_VIET_LO_{lo_so:02d}"
    if not state["pilot_chot_mau"]:
        state.setdefault("lo_bo_qua_pilot", []).append(lo_so)
    save_state(sp_dir, state)

    qc_tpl = lo_dir / "PHIEU_QC_PHIEN_MOI.md"
    thu_muc = lo_dir.relative_to(ROOT).as_posix()
    qc_tpl.write_text(
        f"# PHIEU CHAM QC DOC LAP — {code} · LO {lo_so:02d} ({codes[0]} -> {codes[-1]})\n\n"
        "> **Huong dan:** Mo 1 hoi thoai AI HOAN TOAN MOI (khong dung phien da viet lo) va dan nguyen doan duoi day:\n\n"
        f"Hay dong vai Trong tai QC doc lap. Doc ho so `{sp_dir.relative_to(ROOT).as_posix()}/ho_so_{code}.md`, "
        "luat `.agents/skills/04-vat-ly-va-prompt-flow/SKILL.md`, so loi "
        "`.agents/skills/04-vat-ly-va-prompt-flow/so-loi-flow.md`, "
        f"va cham file `{thu_muc}/lo.csv`.\n"
        "Chi cham 5 chot cung (DAT / LOAI — khong cham theo gu sang tao ca nhan):\n"
        "1. Dung 100% ngoai hinh, cong nang & dieu san pham KHONG lam?\n"
        "2. Dung vat ly tinh huong: vat 1 mat quay dung huong, lay vat nao thi cho do phai trong, "
        "nhan vat thay san pham truoc roi moi phan ung?\n"
        f"3. Toi da {lint.CANH_TOI_DA} canh, moi canh tu {lint.CANH_NGAN_NHAT} giay, khong qua {lint.TU_TOI_DA} tu "
        f"(tren {lint.TU_CANH_BAO} tu la canh bao), kich thuoc bang vat doi thuong (0 cm/mm), khong chu/icon tren hinh?\n"
        "4. Khong nhac gia, khong hua hen y te o prompt, caption va comment?\n"
        "5. Khong trung y tuong trong lo? Caption (neu da co) dung voi video va san pham?\n",
        encoding="utf-8",
    )
    print(f"[OK] Da mo LO {lo_so:02d} ({args.so_luong} video: {codes[0]} .. {codes[-1]})")
    print(f"  - File lo.csv      : {lo_csv}")
    print(f"  - Phieu QC doc lap : {qc_tpl}")
    print(f"  - Viet xong chay   : {VIEC} kiem-lo {code} --lo {lo_so}")


def cmd_loai(args):
    """Danh dau hoac bo danh dau mot video hong. Dong trong lo.csv va ma video giu nguyen."""
    sp_dir, state = mo_sp(args.ma_sp)
    code, ma = state["ma_sp"], args.ma_video.strip().upper()
    lo_so = next((int(n) for n, codes in state["cac_lo"].items() if ma in codes), None)
    if lo_so is None:
        dung(f"Ma '{args.ma_video}' khong thuoc lo nao da mo cua {code}.")
    loai = state.setdefault("video_loai", {})
    if args.bo:
        if ma not in loai:
            dung(f"{ma} chua bi loai.")
        del loai[ma]
    else:
        ly_do = " ".join((args.ly_do or "").split())
        if not ly_do:
            dung("Can --ly-do: ghi ngan gon vi sao nguoi dung loai video nay.")
        if ma in loai:
            dung(f"{ma} da bi loai truoc do ({loai[ma]['ly_do']}).")
        loai[ma] = {"ly_do": ly_do, "luc": bay_gio()}

    # Huy phieu truoc khi luu trang thai: neu dung giua chung thi thua mot lan chot lai, khong dang nham.
    giao = thu_muc_lo(sp_dir, lo_so) / "giao.json"
    co_phieu = giao.exists()
    if co_phieu:
        phieu = doc_json(giao)
        phieu.update(dat=False, san_sang_dang=False, ma_dat=[],
                     het_hieu_luc=f"{ma} vua {'bo danh dau loai' if args.bo else 'bi loai'} luc {bay_gio()}, phai kiem lai")
        ghi_json(giao, phieu)
    if state["giai_doan"] == f"DA_CHOT_GIAO_LO_{lo_so:02d}":
        state["giai_doan"] = f"LO_{lo_so:02d}_CAN_CHOT_LAI"
    save_state(sp_dir, state)
    print(f"[OK] {ma} (lo {lo_so:02d}): " + ("da bo danh dau loai." if args.bo else f"DA LOAI — {loai[ma]['ly_do']}"))
    print("  - Giu nguyen dong nay trong lo.csv; ma khong cap lai cho video khac.")
    if co_phieu:
        print("  - Phieu giao cu da het hieu luc.")
    print(f"  - Chot giao: {VIEC} chot-giao {code} --lo {lo_so}")


def kiem_lo(args, chot: bool):
    sp_dir, state = mo_sp(args.ma_sp)
    code, lo_so = state["ma_sp"], args.lo
    ma_mong_doi = state["cac_lo"].get(str(lo_so))
    lo_dir = thu_muc_lo(sp_dir, lo_so)
    lo_csv = lo_dir / "lo.csv"
    if not ma_mong_doi or not lo_csv.exists():
        dung(f"Khong tim thay lo {lo_so} cua {code} ({lo_csv})")
    doi_cong_1a(sp_dir, state)

    da_dung = [b for b in doc_json(sp_dir / "da_dung.json")["ban_ghi"] if b["lo"] != lo_so]
    da_loai = {m: v["ly_do"] for m, v in state.get("video_loai", {}).items() if m in ma_mong_doi}
    ma_giu = [m for m in ma_mong_doi if m not in da_loai]
    rows, loi_chung = lint.doc_lo(lo_csv)
    ket_qua, loi_lo, con_thieu = lint.lint_lo(
        rows, ma_mong_doi, state.get("hashtag_sp", ""), state.get("link_affiliate", ""),
        da_dung, args.duration, chot, da_loai)
    buoc = "CHOT GIAO" if chot else "KIEM PROMPT"
    n_err = lint.in_ket_qua(ket_qua, loi_chung + loi_lo, f"{buoc} | {code} lo {lo_so:02d} | {args.duration}s")

    giao = lo_dir / "giao.json"
    phieu = {
        "ma_sp": code,
        "lo": lo_so,
        "so_dong": len(rows),
        "buoc": "CHOT_GIAO" if chot else "KIEM_PROMPT",
        "dat": n_err == 0,
        "lint_errors": n_err,
        "san_sang_dang": chot and n_err == 0,
        "thieu_link_affiliate": not state.get("link_affiliate"),
        "ma_dat": [] if n_err else ma_giu,
        "ma_loai": [{"ma_video": m, "ly_do": v} for m, v in da_loai.items()],
        "con_thieu": con_thieu,
        "lo_csv_sha256": sha256(lo_csv.read_bytes()),
        "ngay_kiem": bay_gio(),
    }
    if n_err:
        # Phieu "dat" cua lan truoc khong con dung voi lo.csv hien tai.
        if giao.exists():
            ghi_json(giao, phieu)
        print(f"\n[CHAN] LO {lo_so:02d} CON LOI! Sua het ERROR roi chay lai.")
        sys.exit(1)

    ghi_da_dung(sp_dir, lo_so, rows)
    ghi_json(giao, phieu)
    if lo_so:
        state["giai_doan"] = f"DA_CHOT_GIAO_LO_{lo_so:02d}" if chot else f"LO_{lo_so:02d}_DAT_LINTER"
        save_state(sp_dir, state)
    print(f"\n[OK] LO {lo_so:02d} DAT 0 ERROR ({buoc}). Phieu giao: {giao}")
    print(f"  - DAT  ({len(ma_giu)}): {', '.join(ma_giu) or 'khong co'}")
    print(f"  - LOAI ({len(da_loai)}): {', '.join(f'{m} ({v})' for m, v in da_loai.items()) or 'khong co'}")
    if chot:
        print("  -> Cac ma DAT da du caption va comment, san sang dang.")
        return
    if con_thieu or not state.get("link_affiliate"):
        print(f"  -> CON THIEU: {len(con_thieu)} dong chua du caption/comment"
              + ("" if state.get("link_affiliate") else "; san pham chua co link affiliate") + ".")
    if lo_so:
        print(f"  -> Mo hoi thoai moi va dan file {lo_dir / 'PHIEU_QC_PHIEN_MOI.md'} de QC doc lap.")
    print(f"  -> Chot video va viet xong caption/comment thi chay: {VIEC} chot-giao {code} --lo {lo_so}")


def cmd_ghi_so_lieu(args):
    sp_dir, state = mo_sp(args.ma_sp)
    clip = args.clip_code.strip().upper()
    m = MA_VIDEO_RX.fullmatch(clip)
    if not m or m.group(1) != state["ma_sp"] or not 1 <= int(m.group(2)) < state["ma_video_tiep_theo"]:
        dung(f"Ma clip '{args.clip_code}' khong phai video da mo cua {state['ma_sp']}.")
    metrics = sp_dir / "so_lieu_48h.tsv"
    cot = [datetime.date.today().isoformat(), clip, args.views, args.hold3s, args.avg, args.comments,
           args.clicks, args.orders, " ".join(args.notes.split())]
    with metrics.open("a", encoding="utf-8") as f:
        f.write("\t".join(str(c) for c in cot) + "\n")
    print(f"[OK] Da ghi so lieu 48h cho {clip} vao {metrics}")


def cmd_trang_thai(args):
    if args.ma_sp:
        print(json.dumps(mo_sp(args.ma_sp)[1], ensure_ascii=False, indent=2))
        return
    co = [d for d in sorted(SP_ROOT.iterdir()) if (d / "trang_thai.json").exists()] if SP_ROOT.exists() else []
    if not co:
        print("Chua co san pham nao.")
    for d in co:
        st = doc_json(d / "trang_thai.json")
        print(f"- {st['ma_sp']} | {st['ten_sp']} | Giai doan: {st['giai_doan']} | Pilot: {st['pilot_chot_mau']} | Lo: {st['so_lo_da_mo']}")


def main():
    sua_console()
    parser = argparse.ArgumentParser(description="Quan ly quy trinh Affiliate Video Factory v3.1 (Pilot -> Batch)")
    sub = parser.add_subparsers(dest="cmd", required=True)

    sub.add_parser("cai-dat", help="Kiem tra cong cu cuc bo (Python, ffmpeg, yt-dlp, numpy)")

    p = sub.add_parser("tao-sp", help="Khoi tao thu muc & ho so 10 muc cho san pham moi")
    p.add_argument("ma_sp", help="Ma san pham do nguoi dung dua (VD: P001)")
    p.add_argument("asin", help="Ma ASIN Amazon (10 ky tu)")
    p.add_argument("ten_sp", help="Ten san pham")
    p.add_argument("--link-aff", default="", help="Link affiliate nguoi dung cung cap")
    p.add_argument("--hashtag", default="", help="Hashtag ten san pham (mac dinh suy tu ten)")

    p = sub.add_parser("cap-nhat-sp", help="Doi link affiliate hoac hashtag cua san pham da tao")
    p.add_argument("ma_sp")
    p.add_argument("--link-aff")
    p.add_argument("--hashtag")

    p = sub.add_parser("duyet-1a", help="Ghi nhan nguoi dung DA DUYET ho so + anh tham chieu")
    p.add_argument("ma_sp")

    p = sub.add_parser("mo-moi", help="Mo Pha Moi 1 Video (Pilot) sau khi duyet Cong 1A")
    p.add_argument("ma_sp")

    p = sub.add_parser("chot-mau", help="Ghi nhan nguoi dung DA CHOT video moi -> mo khoa bung lo")
    p.add_argument("ma_sp")
    p.add_argument("--clip", required=True, help="Ma pilot da mo (VD: P001-V0001)")
    p.add_argument("--video", required=True, help="File video that tai ve tu Flow")
    p.add_argument("--ghi-chu", default="Dat chuan vat ly & hinh anh san pham", help="Cac khoa vat ly da thang")

    p = sub.add_parser("mo-lo", help="Mo 1 lo N video (lo.csv) sau khi da chot mau Pilot")
    p.add_argument("ma_sp")
    p.add_argument("--so-luong", type=int, default=10, help="So luong video trong lo (mac dinh 10)")
    p.add_argument("--bo-qua-pilot", action="store_true", help="Chi dung khi nguoi dung chu dong yeu cau bo qua pilot")

    for ten, mo_ta in (("kiem-lo", "Kiem 100%% dong trong lo.csv; caption/comment trong chi canh bao"),
                       ("chot-giao", "Kiem lan cuoi truoc khi dang; caption/comment trong la loi")):
        p = sub.add_parser(ten, help=mo_ta)
        p.add_argument("ma_sp")
        p.add_argument("--lo", type=int, required=True, help="So lo (0 = video moi)")
        p.add_argument("--duration", type=int, default=13)

    p = sub.add_parser("loai", help="Ghi nhan nguoi dung LOAI mot video hong (hoac --bo de bo danh dau)")
    p.add_argument("ma_sp")
    p.add_argument("ma_video", help="Ma video trong lo da mo (VD: P001-V0003)")
    nhom = p.add_mutually_exclusive_group(required=True)
    nhom.add_argument("--ly-do", help="Vi sao loai")
    nhom.add_argument("--bo", action="store_true", help="Bo danh dau loai")

    p = sub.add_parser("ghi-so-lieu", help="Ghi so lieu thuc te 48h vao so_lieu_48h.tsv")
    p.add_argument("ma_sp")
    p.add_argument("clip_code")
    p.add_argument("--views", type=int, default=0)
    p.add_argument("--hold3s", type=float, default=0.0)
    p.add_argument("--avg", type=float, default=0.0)
    p.add_argument("--comments", type=int, default=0)
    p.add_argument("--clicks", type=int, default=0)
    p.add_argument("--orders", type=int, default=0)
    p.add_argument("--notes", default="")

    p = sub.add_parser("trang-thai", help="Xem trang thai san pham")
    p.add_argument("ma_sp", nargs="?", default="")

    args = parser.parse_args()
    {
        "cai-dat": cmd_cai_dat,
        "tao-sp": cmd_tao_sp,
        "cap-nhat-sp": cmd_cap_nhat_sp,
        "duyet-1a": cmd_duyet_1a,
        "mo-moi": cmd_mo_moi,
        "chot-mau": cmd_chot_mau,
        "mo-lo": cmd_mo_lo,
        "kiem-lo": lambda a: kiem_lo(a, chot=False),
        "chot-giao": lambda a: kiem_lo(a, chot=True),
        "loai": cmd_loai,
        "ghi-so-lieu": cmd_ghi_so_lieu,
        "trang-thai": cmd_trang_thai,
    }[args.cmd](args)


if __name__ == "__main__":
    main()
