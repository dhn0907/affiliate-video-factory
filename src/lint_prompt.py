#!/usr/bin/env python3
"""
src/lint_prompt.py — Bo kiem tra Vat Ly, San Pham & Tuan Thu cho Google Flow (Omni 1.2 Flash).
Chay da nen tang (Windows & macOS) bang Python 3.9+, chi dung thu vien chuan.

    python src/lint_prompt.py path/to/prompt.txt [--duration 13]     (macOS: python3)

Kiem ca lo (ma, link, hashtag, trung lap): dung  viec.py kiem-lo  va  viec.py chot-giao.
"""

import argparse
import csv
import io
import re
import sys
import unicodedata
from pathlib import Path

from chung import MA_VIDEO_RX, sha256, sua_console

# ---- Nguong (tai lieu phai ghi dung cac so nay) ----
TU_CANH_BAO = 600       # tren 600 tu: WARN
TU_TOI_DA = 900         # tren 900 tu: ERROR
CANH_TOI_DA = 5
CANH_NGAN_NHAT = 1.2    # giay, dung 1.2 thi dat
CAPTION_DUOI = 110      # 109 dat, 110 truot
SO_HASHTAG = 5

COT_LO = ["ma_video", "y_tuong_ngan", "prompt", "caption", "comment_link"]

SHOT_RX = re.compile(r"(?m)^\s*(\d+(?:\.\d+)?)\s*[-–—]\s*(\d+(?:\.\d+)?)\s*s\s*:")
O_MAU_RX = re.compile(r"\[\s*(?:mo ta|mô tả)\b[^\]]*\]", re.IGNORECASE)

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

# ---- R13: Bo loc an toan tre em cua Google Flow ----
_TUOI_TRE = r"(?:\b(?:[1-9]|1[0-7]|one|two|three|four|five|six|seven|eight|nine|ten|eleven|twelve|thirteen|fourteen|fifteen|sixteen|seventeen)[- ]year[- ]olds?\b)"
CHILD_AGE_RX = re.compile(_TUOI_TRE, re.IGNORECASE)
CHILD_WORD_RX = re.compile(r"\b(?:child|children|kid|kids|toddler|baby|boy|girl|son|daughter|grandson|granddaughter)\b", re.IGNORECASE)
CHILD_RISK_RX = re.compile(
    r"\b(?:pajamas?|pyjamas?|onesie|underwear|plunge(?:s|d|ing)?|submerge(?:s|d|ing)?|bur(?:y|ies|ied|ying)|"
    r"rip(?:s|ped|ping)?|tear(?:s|ing)?|shove(?:s|d|ing)?|thrust(?:s|ing)?|close (?:your|his|her|their) eyes)\b",
    re.IGNORECASE,
)

# ---- Gia & khuyen mai ----
_SO_CHU = (r"(?:\d[\d.,]*|one|two|three|four|five|six|seven|eight|nine|ten|eleven|twelve|fifteen|"
           r"twenty|thirty|forty|fifty|sixty|seventy|eighty|ninety|hundred)")
PRICE_RXS = [
    re.compile(r"[$€£¥₫]\s*\d*"),
    re.compile(rf"\b(?:usd|eur|gbp|vnd)\b|\bdollars?\b|\b{_SO_CHU}\s*(?:bucks|cents|đồng|vnđ|đ)\b", re.I),
    re.compile(r"\b(?:prices?|priced|pricing|cheap(?:er|est|ly)?|inexpensive|less expensive|affordable|"
               r"discount(?:s|ed)?|bargains?|coupons?|vouchers?|rebates?|promos?)\b", re.I),
    re.compile(r"\b(?:free (?:shipping|delivery)|(?:limited[- ]time|special) offer|"
               r"(?:on|for|flash|big|clearance|holiday|prime day|black friday) sale|"
               r"sale (?:ends?|today|now|alert|event))\b", re.I),
    re.compile(r"\b(?:best|great|good|hot|amazing|insane|today['’]?s|daily|lightning|prime(?: day)?|"
               r"black friday|exclusive) deals?\b(?!\s+of\b)|\bdeals? (?:of the day|alert|ends?|price)\b", re.I),
    re.compile(rf"(?:%|\bpercent)\s*(?:off|discount|cheaper)\b|\bhalf[- ]off\b(?!\s+(?:the|its|her|his|their|a)\b)|"
               rf"\bsav(?:e|es|ing)\s+(?:up to\s+|over\s+|an extra\s+)?"
               rf"(?:{_SO_CHU}\s*(?:%|percent\b|off\b|today\b|now\b)|big\b|money\b)", re.I),
    # "only 19.99", "19.99": bo qua moc giay (3.25-6.5s), ti le, so co don vi.
    re.compile(r"(?:\b(?:only|just|for|at|now|from|under|was)\s+\d{1,6}[.,]\d{2}|"
               r"(?<![\d.,:/\-–—])\d{1,6}[.,](?:99|95|49))"
               r"(?![\d:])(?!\s*(?:[-–—]\s*\d|%|x\b|s\b|sec|minutes?\b|hours?\b|stars?\b|out of\b|[ap]\.?m\b|in the\b))", re.I),
    re.compile(r"\bcosts?\s+(?:only\s+|just\s+|less than\s+|under\s+|about\s+)?\d", re.I),
    re.compile(r"giảm giá|khuyến m[ãạ]i|\bgiá\s*(?:chỉ|rẻ|tốt|sốc|[:=]?\s*\d)|\brẻ (?:nhất|hơn)", re.I),
    re.compile(r"#\w*(?:discount|price(?!less)|cheap|bargain|coupon|promocode)\w*|"
               r"#(?:\w*[^\Wi])?deals?(?:oftheday|alert)?\b|#(?:\w*(?<!whole))?sales?\b", re.I),
]
# Trong caption/comment thi chu "deal" nao cung la chao gia, tru "deal with", "deals the cards", "a great deal of", "big deal".
DEAL_RX = re.compile(r"(?<!big )\bdeals?\b(?!\s+(?:with|of|out|the|her|him|them|cards?)\b)", re.I)
# "no price tags" trong prompt la cau khoa sach khung hinh, khong phai nhac gia.
KHONG_NHAN_GIA_RX = re.compile(
    r"(\b(?:no|zero|without)\b[^.;!?\n$\d]{0,60}?)\b(?:prices?|sale|discount)\s+(?:tags?|labels?|signs?)\b", re.I)

# ---- Link ----
LINK_RX = re.compile(
    r"(?:https?://|www\.)\S+|"
    r"(?<![\w@.-])(?:[a-z0-9-]+\.)+(?:(?:com|net|org)(?![\w-])(?:/\S*)?|[a-z]{2,6}/\S+)", re.I)
PAID_LINK_RX = re.compile(r"\(paid link\)\s*$", re.I)
MA_TRONG_CHU_RX = re.compile(r"\bP\d{3}\s*[-_]?\s*V\d{4}\b|\bV\d{4}\b", re.I)


def tim_link(text: str):
    """Tra ve [(vi_tri, link)], bo dau cau dinh cuoi link."""
    return [(m.start(), m.group(0).rstrip(".,;!?)]}'\"”’")) for m in LINK_RX.finditer(text)]


def bo_link(text: str) -> str:
    return LINK_RX.sub(" ", text)


def tim_gia(text: str, la_prompt: bool = False) -> str:
    text = unicodedata.normalize("NFC", bo_link(text))
    if la_prompt:
        text = KHONG_NHAN_GIA_RX.sub(r"\1", text)
    for rx in PRICE_RXS + ([] if la_prompt else [DEAL_RX]):
        m = rx.search(text)
        if m:
            return m.group(0).strip()
    return ""


# ---- R9: nhan vat nhin vao ong kinh ----
_CAM = r"(?:the\s+|our\s+)?(?:phone\s+|smartphone\s+)?(?:camera|lens|viewers?)\b"
_TRANG = (r"(?:\s+(?:\w+ly|straight|right|back|up|down|over|once|again|deep|out|and|then|"
          r"with\s+an?\s+(?:\w+\s+){0,2}(?:smile|grin|wink|laugh|expression)))*")
_GIOI = r"\s+(?:at|into|in|to|towards?|for|on|with)\s+"
_NGUOI = (r"(?:she|he|they|woman|man|girl|boy|mom|mother|dad|father|grandmother|grandfather|grandma|"
          r"grandpa|couple|friend|child|kid|shopper|and|then)")
NHIN_ONG_KINH_RX = re.compile(
    rf"\b(?P<v>look(?:s|ing|ed)?|star(?:e|es|ing|ed)|gaz(?:e|es|ing|ed)|glanc(?:e|es|ing|ed)|"
    rf"peek(?:s|ing|ed)?|smil(?:e|es|ing|ed)|grin(?:s|ning|ned)?|laugh(?:s|ing|ed)?|wink(?:s|ing|ed)?|"
    rf"wav(?:e|es|ing|ed)|nod(?:s|ding|ded)?|pos(?:e|es|ing|ed)|talk(?:s|ing|ed)?|speak(?:s|ing)?)"
    rf"{_TRANG}{_GIOI}{_CAM}"
    rf"|\beye contact\s+with\s+{_CAM}"
    rf"|\b(?:eyes|gaze)(?:\s+(?:are|is|stay|stays|locked|fixed|lift|lifts|turn|turns|shift|shifts|move|moves|\w+ly))*"
    rf"(?:{_GIOI}|\s+meets?\s+){_CAM}"
    rf"|\b{_NGUOI}{_TRANG}\s+turns?{_TRANG}(?:\s+(?:her|his|their)\s+(?:head|face|eyes))?\s+(?:to|towards?)\s+(?:face\s+)?{_CAM}"
    rf"|\bgiv(?:e|es|ing)\s+{_CAM}\s+an?\b",
    re.IGNORECASE)
PHU_DINH_RX = re.compile(
    r"\b(?:never|not|no|without|nobody|neither|nor|avoid(?:s|ing)?|cannot|instead of|rather than)\b|n['’]t\b", re.I)
# "the camera" la do vat trong tay/tren ban (san pham la may anh), khong phai ong kinh dang quay.
CAM_DO_VAT_RX = re.compile(
    r"^(?:-\w|\s+(?:bag|strap|case|app|cap|kit|box|shop|store|print|in (?:her|his|their) (?:hands?|lap)|"
    r"on the (?:table|shelf|desk|counter)))", re.I)
ANH_CUA_RX = re.compile(r"\b(?:photo|picture|portrait|image|print|screen)\s+(?:of|shows?|showing|with)\b[^,]*$", re.I)


def nhin_ong_kinh(text: str) -> str:
    """Tra ve cum chu neu nhan vat nhin vao ong kinh; cau phu dinh va cau ta may quay thi bo qua."""
    text = re.sub(r"\s+", " ", text)
    for m in NHIN_ONG_KINH_RX.finditer(text):
        if CAM_DO_VAT_RX.match(text[m.end():]):
            continue
        cau = re.split(r"[.;!?]", text[:m.start()])[-1]
        verb = (m.group("v") or "").lower()
        if verb.endswith("ing") and ANH_CUA_RX.search(cau):
            continue  # nguoi trong anh/man hinh, khong phai nhan vat
        # Pham vi phu dinh: toi lien tu gan nhat. "doesn't turn and look" thi dong tu nguyen mau van bi phu dinh.
        noi = r"\b(?:but|then|while)\b" if verb in {"look", "stare", "gaze", "glance", "smile", "wink", "wave"} \
            else r"\b(?:but|and|then|while)\b"
        pham_vi = re.split(noi, cau, flags=re.I)[-1]
        sau_phay = pham_vi.split(",")[-1]
        if not re.search(r"\b(?:or|nor)\b", sau_phay, re.I):
            pham_vi = sau_phay
        if PHU_DINH_RX.search(pham_vi + " " + m.group(0)):
            continue
        return m.group(0).strip()
    return ""


def parse_segments(text: str):
    matches = list(SHOT_RX.finditer(text))
    segs = []
    for i, m in enumerate(matches):
        end_idx = matches[i + 1].start() if i + 1 < len(matches) else len(text)
        segs.append({
            "start": float(m.group(1)),
            "end": float(m.group(2)),
            "label": f"{m.group(1)}-{m.group(2)}s",
            "text": text[m.end():end_idx],
        })
    return segs


def loi(level, rule, msg):
    return {"level": level, "rule": rule, "message": msg}


def lint_one_prompt(code: str, text: str, duration: int = 13):
    issues = []
    text = text.strip()
    low = text.lower()
    words = len(re.findall(r"\S+", text))
    segs = parse_segments(text)

    def add(level, rule, msg):
        issues.append(loi(level, rule, msg))

    if not text:
        add("ERROR", "R0-TRONG", "Prompt dang trong.")
        return {"code": code, "words": 0, "scenes": 0, "issues": issues}
    m_mau = O_MAU_RX.search(text)
    if m_mau:
        add("ERROR", "R0-MAU", f"Con o mau chua dien: '{m_mau.group(0)[:50]}'.")

    # R1: Format, duration & scene timing
    if "9:16" not in low:
        add("ERROR", "R1-RATIO", "Thieu ty le khung hinh '9:16'.")
    if not re.search(rf"\b{duration}\s*(-?second|s\b)", low):
        add("ERROR", "R1-DUR", f"Thieu thoi luong '{duration} seconds' hoac '{duration}s'.")
    if len(segs) == 0:
        add("ERROR", "R1-SCENES", "Chua co moc giay canh (VD: 0-3s:, 3-6.5s:...).")
    else:
        if len(segs) > CANH_TOI_DA:
            add("ERROR", "R1-MAXSC", f"Qua nhieu canh ({len(segs)} canh > tran {CANH_TOI_DA} canh -> Flow de loi vat ly).")
        if abs(segs[0]["start"]) > 0.05:
            add("ERROR", "R1-START", f"Canh dau phai bat dau tu 0s (hien la {segs[0]['start']}s).")
        if abs(segs[-1]["end"] - duration) > 0.5:
            add("ERROR", "R1-END", f"Canh cuoi ket thuc o {segs[-1]['end']}s, khong khop thoi luong {duration}s.")
        for i, s in enumerate(segs):
            seg_len = round(s["end"] - s["start"], 2)
            if seg_len < CANH_NGAN_NHAT:
                add("ERROR", "R1-SHORT", f"Canh {s['label']} qua ngan ({seg_len}s < {CANH_NGAN_NHAT}s -> Flow bi dinh tay/bien hinh).")
            if i > 0 and abs(s["start"] - segs[i - 1]["end"]) > 0.15:
                add("ERROR", "R1-GAP", f"Moc giay bi ho/chong giua {segs[i-1]['label']} va {s['label']}.")

    # R2: Word count
    if words > TU_TOI_DA:
        add("ERROR", "R2-LEN", f"Prompt qua dai ({words} tu > tran {TU_TOI_DA} tu).")
    elif words > TU_CANH_BAO:
        add("WARN", "R2-LEN", f"Prompt dai ({words} tu > {TU_CANH_BAO}); bo bot chu thua, nhung giu nguyen cau da chay dat.")
    elif words < 120:
        add("WARN", "R2-LEN", f"Prompt hoi mong ({words} tu); kiem lai da ta du san pham, boi canh va cau khoa chua.")

    # R3: Reference image & clean structure
    if "uploaded product image" not in low and "uploaded reference" not in low:
        add("ERROR", "R3-REF", "Thieu cum khoa anh tham chieu ('the uploaded product image').")
    if re.search(r"\.(png|jpg|jpeg|webp)\b", low):
        add("ERROR", "R3-FILE", "Khong ghi ten file .png/.jpg vao trong Prompt.")
    if re.search(r"(?m)^\s*(HOOK|SCENE\s*\d|PROMPT|AVOID)\s*:", text):
        add("ERROR", "R3-LABEL", "Khong dung nhan ky thuat (HOOK:, SCENE 1:, AVOID:) trong Prompt.")
    if tim_link(text):
        add("ERROR", "R3-LINK", "Khong ghi link vao trong Prompt.")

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

    # R9: Natural ending (character must not look into the lens; describing the camera is fine)
    if segs:
        nhin = nhin_ong_kinh(segs[-1]["text"])
        if nhin:
            add("ERROR", "R9-END", f"Canh cuoi {segs[-1]['label']} de nhan vat nhin vao ong kinh ('{nhin}').")

    # R10-R12: Compliance & Anti-hallucination physics
    gia = tim_gia(text, la_prompt=True)
    if gia:
        add("ERROR", "R10-PRICE", f"Cam nhac gia/khuyen mai ('{gia}').")
    m_phys = PHYSICS_RX.search(low)
    if m_phys:
        add("ERROR", "R11-PHYS", f"Cam hanh dong phi vat ly/bien hinh ('{m_phys.group(0)}').")
    m_med = MEDICAL_RX.search(low)
    if m_med:
        add("ERROR", "R12-MED", f"Cam hua hen y te/chua benh ('{m_med.group(0)}').")

    # R13: Bo loc an toan tre em cua Google Flow (tranh bi chan oan khi chay lo)
    m_age = CHILD_AGE_RX.search(low)
    m_child = CHILD_WORD_RX.search(low)
    m_risk = CHILD_RISK_RX.search(low)
    if m_age and m_risk:
        add("ERROR", "R13-SAFE", f"De bi bo loc an toan Google Flow chan: tuoi tre em ('{m_age.group(0)}') + tu nhay cam/dong tu manh ('{m_risk.group(0)}') -> chuyen sang nhan vat nguoi lon hoac bo so tuoi & doi dong tu nhe.")
    elif m_age:
        add("WARN", "R13-SAFE", f"Khong nen ghi so tuoi cu the cho tre em ('{m_age.group(0)}') -> uu tien nhan vat nguoi lon de tranh bo loc an toan Flow.")
    elif m_child and m_risk:
        add("WARN", "R13-SAFE", f"Canh bao bo loc an toan Flow: co tre em ('{m_child.group(0)}') di cung '{m_risk.group(0)}' -> doi sang nguoi lon hoac dung tu thu cong nhe nhang.")

    return {"code": code, "words": words, "scenes": len(segs), "issues": issues}


# ---- Caption & comment ----
def chuan_tag(tag: str) -> str:
    return unicodedata.normalize("NFC", tag).lstrip("#").casefold()


def tim_hashtag(text: str):
    """Hashtag tron ven: '#ad-free' khac '#ad'; '#1' khong phai hashtag; tag dinh lien '#a#b' chi tinh tag dau."""
    tags = [t.rstrip(".,;:!?)]}'\"”’…") for t in re.findall(r"(?<![\w#&])#[^\s#]+", text)]
    return [t for t in tags if re.match(r"#\w", t) and re.search(r"[^\W\d_]", t)]


def lint_chu_dang(ten: str, text: str, link_aff: str):
    """Luat chung cho caption va comment: gia, y te, ma video, link."""
    ma, sach, issues = ten.upper(), bo_link(text), []
    gia = tim_gia(text)
    if gia:
        issues.append(loi("ERROR", f"{ma}-GIA", f"{ten} nhac gia/khuyen mai ('{gia}')."))
    m = MEDICAL_RX.search(sach)
    if m:
        issues.append(loi("ERROR", f"{ma}-YTE", f"{ten} hua hen y te ('{m.group(0)}')."))
    m = MA_TRONG_CHU_RX.search(sach)
    if m:
        issues.append(loi("ERROR", f"{ma}-MA", f"{ten} chua ma video ('{m.group(0)}')."))
    for pos, link in tim_link(text):
        if not PAID_LINK_RX.search(text[:pos]):
            issues.append(loi("ERROR", f"{ma}-PAID", f"Thieu '(paid link)' ngay truoc link {link}"))
        if not link_aff:
            issues.append(loi("ERROR", f"{ma}-LINK", "San pham chua co link affiliate nen khong doi chieu duoc. "
                              "Hoi nguoi dung link that roi chay cap-nhat-sp --link-aff; khong tu ghep, khong doan."))
        elif link != link_aff:
            issues.append(loi("ERROR", f"{ma}-LINK", f"Link {link} khong trung link nguoi dung da cung cap."))
    return issues


def lint_caption(caption: str, hashtag_sp: str, link_aff: str):
    issues = lint_chu_dang("Caption", caption, link_aff)
    n = len(caption)
    if n >= CAPTION_DUOI:
        issues.append(loi("ERROR", "CAPTION-DAI", f"Caption {n} ky tu (phai duoi {CAPTION_DUOI}, tinh ca emoji, khoang trang, hashtag)."))
    tags = [chuan_tag(t) for t in tim_hashtag(caption)]
    if len(tags) != SO_HASHTAG:
        issues.append(loi("ERROR", "CAPTION-TAG", f"Caption co {len(tags)} hashtag (phai dung {SO_HASHTAG})."))
    if len(set(tags)) != len(tags):
        issues.append(loi("ERROR", "CAPTION-TAG", "Caption lap lai cung mot hashtag."))
    if "ad" not in tags:
        issues.append(loi("ERROR", "CAPTION-AD", "Caption thieu hashtag '#ad'."))
    elif not re.match(r"\s*#ad(?![\w-])", caption, re.I):
        issues.append(loi("WARN", "CAPTION-AD", "Nen dat '#ad' o dau caption de nguoi xem thay ngay."))
    if not hashtag_sp:
        issues.append(loi("ERROR", "CAPTION-SP", "San pham chua co hashtag. Chay cap-nhat-sp --hashtag."))
    elif chuan_tag(hashtag_sp) not in tags:
        issues.append(loi("ERROR", "CAPTION-SP", f"Caption thieu hashtag ten san pham '{hashtag_sp}'."))
    return issues


def lint_comment(comment: str, link_aff: str, chot: bool):
    issues = lint_chu_dang("Comment", comment, link_aff)
    if not tim_link(comment):
        issues.append(loi("ERROR" if chot else "WARN", "COMMENT-LINK", "Comment chua co link affiliate."))
    return issues


# ---- Ca lo ----
def chuan_caption(text: str) -> str:
    return re.sub(r"\s+", " ", unicodedata.normalize("NFC", text)).strip().casefold()


def dau_van_prompt(text: str) -> str:
    """Hai prompt chi khac ma video, hoa thuong hay khoang trang van la mot prompt."""
    return sha256(chuan_caption(MA_VIDEO_RX.sub(" ", text)).encode("utf-8"))


def doc_lo(path: Path):
    """Doc lo.csv. Tra ve (rows, loi_file)."""
    try:
        raw = path.read_bytes().decode("utf-8-sig")
    except UnicodeDecodeError:
        return [], [loi("ERROR", "LO-MAHOA", "File khong phai UTF-8. Luu lai dang 'CSV UTF-8'.")]
    reader = csv.DictReader(io.StringIO(raw, newline=""))
    thieu = [c for c in COT_LO if c not in (reader.fieldnames or [])]
    if thieu:
        return [], [loi("ERROR", "LO-COT", f"Thieu cot {', '.join(thieu)} (dong dau phai la {','.join(COT_LO)}).")]
    rows, loi_file = [], []
    for i, row in enumerate(reader, start=1):
        if None in row or any(row[c] is None for c in COT_LO):
            loi_file.append(loi("ERROR", "LO-COT", f"Dong {i} lech cot: noi dung co dau phay hoac xuong dong phai nam trong ngoac kep."))
        rows.append({c: row[c] or "" for c in COT_LO})
    if not rows:
        loi_file.append(loi("ERROR", "LO-RONG", "Lo khong co dong nao."))
    return rows, loi_file


def lint_lo(rows, ma_mong_doi, hashtag_sp, link_aff, da_dung, duration=13, chot=False, da_loai=None):
    """
    Kiem ca lo. ma_mong_doi: dung cac ma da cap cho lo, theo thu tu.
    da_dung: ban ghi cua CAC LO KHAC [{"ma","prompt","caption","lo"}].
    chot=True (buoc chot giao cuoi): caption/comment trong la ERROR thay vi WARN.
    da_loai: {ma: ly_do} cac video nguoi dung da loai. Dong do van kiem ma, prompt va van tinh khi chong trung,
    nhung khong doi va khong soi caption/comment vi se khong dang.
    Tra ve (ket_qua_tung_dong, loi_chung, con_thieu).
    """
    da_loai = da_loai or {}
    chung, ket_qua, con_thieu = [], [], []
    muc_thieu = "ERROR" if chot else "WARN"
    if not link_aff:
        chung.append(loi(muc_thieu, "SP-LINK", "San pham chua co link affiliate. Hoi nguoi dung roi chay cap-nhat-sp --link-aff."))
    ma_co = [r["ma_video"].strip() for r in rows]
    thieu = [m for m in ma_mong_doi if m not in ma_co]
    if thieu:
        chung.append(loi("ERROR", "MA-THIEU", f"Lo thieu ma: {', '.join(thieu)}."))

    if chot and ma_mong_doi and all(m in da_loai for m in ma_mong_doi):
        chung.append(loi("ERROR", "LO-LOAI-HET", "Moi video trong lo deu da bi loai, khong co gi de dang."))

    ma_cu = {b["ma"]: b["lo"] for b in da_dung}
    prompt_cu = {b["prompt"]: b["ma"] for b in da_dung if b.get("prompt")}
    caption_cu = {b["caption"]: b["ma"] for b in da_dung if b.get("caption")}
    thay_ma, thay_prompt, thay_caption = set(), {}, {}

    for i, r in enumerate(rows):
        ma, caption, comment = ma_co[i], r["caption"], r["comment_link"]
        res = lint_one_prompt(ma or f"DONG-{i + 1}", r["prompt"], duration)
        iss = res["issues"]
        loai = ma in da_loai
        if loai:
            res["loai"] = da_loai[ma]

        if not ma:
            iss.append(loi("ERROR", "MA-THIEU", "Dong nay thieu ma video."))
        elif not MA_VIDEO_RX.fullmatch(ma):
            iss.append(loi("ERROR", "MA-DANG", f"Ma '{ma}' sai dang (dung: P001-V0001)."))
        elif ma_mong_doi and ma.split("-")[0] != ma_mong_doi[0].split("-")[0]:
            iss.append(loi("ERROR", "MA-SP", f"Ma '{ma}' khong thuoc san pham {ma_mong_doi[0].split('-')[0]}."))
        elif i >= len(ma_mong_doi) or ma != ma_mong_doi[i]:
            dung = ma_mong_doi[i] if i < len(ma_mong_doi) else "khong con dong nao"
            iss.append(loi("ERROR", "MA-THUTU", f"Ma '{ma}' sai thu tu hoac ngoai lo (vi tri nay phai la {dung})."))
        if ma and ma in thay_ma:
            iss.append(loi("ERROR", "TRUNG-MA", f"Trung ma video '{ma}' ngay trong lo."))
        if ma in ma_cu:
            iss.append(loi("ERROR", "TRUNG-MA", f"Ma video '{ma}' da dung o lo {ma_cu[ma]}."))
        thay_ma.add(ma)

        if r["prompt"].strip():
            dv = dau_van_prompt(r["prompt"])
            if dv in thay_prompt:
                iss.append(loi("ERROR", "TRUNG-PROMPT", f"Prompt giong het {thay_prompt[dv]} trong lo."))
            if dv in prompt_cu:
                iss.append(loi("ERROR", "TRUNG-PROMPT", f"Prompt giong het {prompt_cu[dv]} da dung."))
            thay_prompt.setdefault(dv, ma or f"dong {i + 1}")

        trong = [ten for ten, v in (("caption", caption), ("comment", comment)) if not v.strip()]
        if trong and not loai:
            con_thieu.append({"ma_video": ma, "thieu": trong})
            iss.append(loi(muc_thieu, "CON-THIEU", f"Chua co {' va '.join(trong)}."))
        if caption.strip():
            if not loai:
                iss.extend(lint_caption(caption, hashtag_sp, link_aff))
            cap = chuan_caption(caption)
            if cap in thay_caption:
                iss.append(loi("ERROR", "TRUNG-CAPTION", f"Caption giong het {thay_caption[cap]} trong lo."))
            if cap in caption_cu:
                iss.append(loi("ERROR", "TRUNG-CAPTION", f"Caption giong het {caption_cu[cap]} da dung."))
            thay_caption.setdefault(cap, ma or f"dong {i + 1}")
        if comment.strip() and not loai:
            iss.extend(lint_comment(comment, link_aff, chot))
        ket_qua.append(res)
    return ket_qua, chung, con_thieu


def in_ket_qua(ket_qua, loi_chung, tieu_de: str) -> int:
    """In bao cao, tra ve so ERROR."""
    print("=" * 64)
    print(f" LINTER VAT LY & TUAN THU | {tieu_de}")
    print("=" * 64)
    tat_ca = list(loi_chung)
    for x in loi_chung:
        print(f"  [{x['level']:<5}] {x['rule']:<13} {x['message']}")
    for res in ket_qua:
        iss = res["issues"]
        tat_ca.extend(iss)
        levels = {x["level"] for x in iss}
        tag = "KHONG DAT" if "ERROR" in levels else ("DAT (CANH BAO)" if levels else "DAT 100%")
        loai = f" | DA LOAI: {res['loai']}" if "loai" in res else ""
        print(f"\n[{tag}] {res['code']} ({res['words']} tu | {res['scenes']} canh){loai}")
        for x in iss:
            print(f"  [{x['level']:<5}] {x['rule']:<13} {x['message']}")
    n_err = sum(x["level"] == "ERROR" for x in tat_ca)
    print("\n" + "-" * 64)
    print(f"TONG KET: {len(ket_qua)} prompt | {n_err} ERROR | {len(tat_ca) - n_err} WARN")
    return n_err


def doc_prompt_txt(path: Path):
    """Doc file prompt; dong dau neu la ma video thi tach rieng. Tra ve (ma, prompt)."""
    raw = path.read_text(encoding="utf-8-sig").strip()
    dau, _, than = raw.partition("\n")
    if re.fullmatch(r"[A-Z0-9_-]{3,20}", dau.strip()):
        return dau.strip(), than.strip()
    return path.stem, raw


def main():
    sua_console()
    parser = argparse.ArgumentParser(description="Linter Vat Ly & Tuan Thu Google Flow cho 1 file prompt .txt/.md")
    parser.add_argument("input_path", help="Duong dan file prompt .txt/.md")
    parser.add_argument("--duration", type=int, default=13, help="Thoi luong muc tieu (mac dinh 13s)")
    args = parser.parse_args()

    p = Path(args.input_path)
    if not p.is_file():
        print(f"[ERROR] Khong tim thay file: {p}")
        sys.exit(1)
    if p.suffix.lower() == ".csv":
        print("[ERROR] File lo.csv phai kiem bang: viec.py kiem-lo <MA_SP> --lo N (can doi chieu ma, link, hashtag, lo cu).")
        sys.exit(1)
    code, body = doc_prompt_txt(p)
    n_err = in_ket_qua([lint_one_prompt(code, body, args.duration)], [], f"{args.duration}s | File: {p.name}")
    sys.exit(1 if n_err else 0)


if __name__ == "__main__":
    main()
