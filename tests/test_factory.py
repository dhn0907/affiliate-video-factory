"""Test tu dong, chi dung thu vien chuan: python -m unittest discover -s tests (macOS: python3).

Moi test chay tren ban sao cua repo trong thu muc tam, khong dung toi du-lieu/ that.
Test can ffmpeg/ffprobe tu bo qua neu may chua cai.
"""

import csv
import json
import os
import re
import shutil
import subprocess
import sys
import tempfile
import unittest
from pathlib import Path

REPO = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(REPO / "src"))
import lint_prompt as lint  # noqa: E402
import viec  # noqa: E402

CO_FFMPEG = bool(viec.find_bin("ffmpeg") and viec.find_bin("ffprobe"))
LINK = "https://example.com/abc123"
TAG = "#MayPhaCaPhe"
CAP = "Slow mornings, sorted. #homefinds #giftideas #coffee #kitchen #morning"
COMMENT = f"#ad Here it is: (paid link) {LINK}"
CANH4 = [(0, 3.2), (3.2, 6.5), (6.5, 10), (10, 13)]


def prompt(canh=None, cuoi="She smiles down at the cup.", so_tu=None, them=""):
    canh = canh or CANH4
    s = ("Vertical 9:16 smartphone video, 13 seconds total, deep focus, no on-screen text or watermarks, zero icons. "
         "The machine is exactly as in the uploaded product image. " + them + "\n")
    for i, (a, b) in enumerate(canh):
        s += f"{a}-{b}s: {cuoi if i == len(canh) - 1 else f'She does step {i} at the counter.'}\n"
    s += "Audio: soft room sound. Zero voiceover, zero narration, zero choir, zero singing."
    if so_tu:
        s = "word " * (so_tu - len(s.split())) + "\n" + s
    return s


def rules(issues, level="ERROR"):
    return {x["rule"] for x in issues if x["level"] == level}


def lint_p(text):
    return lint.lint_one_prompt("P001-V0001", text)["issues"]


class LinterPrompt(unittest.TestCase):
    def test_prompt_chuan_dat(self):
        self.assertEqual(rules(lint_p(prompt())), set())

    def test_so_tu(self):
        for n, muc in ((600, None), (601, "WARN"), (900, "WARN"), (901, "ERROR")):
            text = prompt(so_tu=n)
            self.assertEqual(len(text.split()), n)
            co = {x["level"] for x in lint_p(text) if x["rule"] == "R2-LEN"}
            self.assertEqual(co, {muc} if muc else set(), n)

    def test_so_canh(self):
        nam = [(0, 2), (2, 4), (4, 6), (6, 9), (9, 13)]
        sau = nam[:4] + [(9, 11), (11, 13)]
        self.assertNotIn("R1-MAXSC", rules(lint_p(prompt(nam))))
        self.assertIn("R1-MAXSC", rules(lint_p(prompt(sau))))

    def test_canh_ngan(self):
        self.assertNotIn("R1-SHORT", rules(lint_p(prompt([(0, 3), (3, 4.2), (4.2, 13)]))))
        self.assertIn("R1-SHORT", rules(lint_p(prompt([(0, 3), (3, 4.1), (4.1, 13)]))))

    def test_nhin_ong_kinh(self):
        truot = [
            "She smiles at the camera.", "She looks up and smiles warmly at the camera.",
            "She stares straight into the lens.", "Her eyes locked on the camera, she grins.",
            "She makes eye contact with the camera.", "She turns to the camera and laughs.",
            "She holds the photo and smiles at the camera.", "She never stops, and then looks into the lens.",
            "He looks with a big smile at the camera.", "She waves at the viewer.",
        ]
        dat = [
            "Locked static camera, front view. She smiles at it.", "She never looks at the camera.",
            "She smiles at the print, never looking at the camera.", "She doesn't turn and look at the camera.",
            "Bright white back toward the camera.", "The camera stays still while she smiles at the cup.",
            "She looks at the cup, not at the camera.", "She pours, without smiling, waving, or looking at the camera.",
            "She holds a photo of two kids smiling at the camera.", "The printer faces the camera.",
            "She looks down at the camera in her hands.", "Shot on a wide phone lens, she looks at the box.",
        ]
        for s in truot:
            self.assertIn("R9-END", rules(lint_p(prompt(cuoi=s))), s)
        for s in dat:
            self.assertNotIn("R9-END", rules(lint_p(prompt(cuoi=s))), s)

    def test_chi_xet_canh_cuoi(self):
        text = prompt().replace("She does step 0 at the counter.", "She smiles at the camera.")
        self.assertNotIn("R9-END", rules(lint_p(text)))

    def test_o_mau_va_link(self):
        self.assertIn("R0-MAU", rules(lint_p(prompt(cuoi="[Mo ta canh 4 — ket tu nhien]"))))
        self.assertIn("R0-TRONG", rules(lint_p("  ")))
        self.assertIn("R3-LINK", rules(lint_p(prompt(them=LINK))))

    def test_an_toan_tre_em(self):
        self.assertIn("R13-SAFE", rules(lint_p(prompt(them="A five-year-old boy plunges his fist down."))))
        self.assertIn("R13-SAFE", rules(lint_p(prompt(them="A 5-year-old girl smiles warmly.")), "WARN"))
        self.assertNotIn("R13-SAFE", rules(lint_p(prompt(them="A 28-year-old couple gently holds hands."))))
        self.assertNotIn("R13-SAFE", rules(lint_p(prompt(them="A 28-year-old couple gently holds hands.")), "WARN"))


class Gia(unittest.TestCase):
    CO_GIA = ["best price", "the price is right", "cheap deal", "save 20 percent", "only 19.99", "Only 19,99!",
              "$20", "20% off", "19 dollars", "ten bucks", "on sale", "half off", "best deal", "discounted",
              "free shipping", "#primedeals", "#sale", "was 49.99", "save up to 30%", "20 USD", "€15", "giảm giá"]
    KHONG_GIA = ["13 seconds", "9:16", "0-3.25s: she pours", "3.25-6.50s: she sips", "for 3.25 seconds",
                 "a priceless smile", "a great deal of steam", "takes two off the shelf", "only two boxes left",
                 "around 112 BPM", "the lid slides half off the pot", "#wholesale", "#idealgift", "saves space",
                 "4.99 stars", "the 2nd cup", "f/1.95 lens", "she deals the cards", "at 10.30 in the morning"]

    def test_ba_cho(self):
        for s in self.CO_GIA:
            self.assertIn("R10-PRICE", rules(lint_p(prompt(them=s + ". "))), s)
            self.assertIn("CAPTION-GIA", rules(lint.lint_caption(f"{CAP} {s}", TAG, LINK)), s)
            self.assertIn("COMMENT-GIA", rules(lint.lint_comment(f"{s} {COMMENT}", LINK, True)), s)

    def test_khong_bao_nham(self):
        for s in self.KHONG_GIA:
            self.assertEqual(lint.tim_gia(s, la_prompt=True), "", s)
            self.assertEqual(lint.tim_gia(s), "", s)

    def test_khoa_sach_nhan_gia(self):
        self.assertEqual(lint.tim_gia("Shelves with no words, logos or price tags.", la_prompt=True), "")
        self.assertNotEqual(lint.tim_gia("no logos, a $19 price tag", la_prompt=True), "")

    def test_link_khong_tinh_la_gia(self):
        self.assertEqual(lint.tim_gia("(paid link) https://example.com/deal-19.99"), "")


class CaptionComment(unittest.TestCase):
    def cap(self, text, tag=TAG):
        return rules(lint.lint_caption(text, tag, LINK))

    def test_chuan(self):
        self.assertEqual(lint.lint_caption(CAP, TAG, LINK), [])
        self.assertEqual(lint.lint_comment(COMMENT, LINK, True), [])

    def test_do_dai(self):
        for n, dat in ((109, True), (110, False)):
            text = CAP.replace("sorted.", "sorted ☕ " + "x" * (n - len(CAP) - 2))
            self.assertEqual(len(text), n)
            self.assertEqual("CAPTION-DAI" not in self.cap(text), dat, n)

    def test_so_hashtag(self):
        self.assertEqual(self.cap(CAP.replace(" #morning", "")), {"CAPTION-TAG"})
        self.assertEqual(self.cap(CAP + " #cozy"), {"CAPTION-TAG"})
        self.assertEqual(self.cap(CAP.replace("#morning", "#coffee")), {"CAPTION-TAG"})

    def test_ad_dau_comment(self):
        self.assertEqual(rules(lint.lint_comment(COMMENT, LINK, True)), set())
        self.assertEqual(rules(lint.lint_comment(f"#AD Here it is: (paid link) {LINK}", LINK, True)), set())
        self.assertIn("COMMENT-AD", rules(lint.lint_comment(f"Here it is: (paid link) {LINK}", LINK, True)))
        self.assertIn("COMMENT-AD", rules(lint.lint_comment(f"Here it is #ad (paid link) {LINK}", LINK, True)))
        self.assertIn("COMMENT-AD", rules(lint.lint_comment(f"#ad-free Here it is: (paid link) {LINK}", LINK, True)))

    def test_caption_khong_bat_ad_va_ten_sp(self):
        self.assertEqual(self.cap(CAP, tag=""), set())
        self.assertEqual(self.cap("Simple cozy vibe #home #desk #decor #cozy #daily", tag="#OtherProduct"), set())

    def test_ma_video(self):
        self.assertIn("CAPTION-MA", self.cap("P001-V0002 " + CAP))
        self.assertIn("COMMENT-MA", rules(lint.lint_comment("p001-v0002 " + COMMENT, LINK, True)))

    def test_link(self):
        def c(text, link=LINK, chot=True):
            return rules(lint.lint_comment(text, link, chot))
        self.assertEqual(c(f"#ad Here: {LINK}"), {"COMMENT-PAID"})
        self.assertEqual(c(f"#ad (paid link) {LINK} and {LINK}"), {"COMMENT-PAID"})
        self.assertEqual(c("#ad (paid link) https://example.com/other"), {"COMMENT-LINK"})
        self.assertEqual(c("#ad (paid link) example.com/abc123"), {"COMMENT-LINK"})
        self.assertEqual(c(f"#ad (paid link) {LINK}/"), {"COMMENT-LINK"})
        self.assertEqual(c(COMMENT, link=""), {"COMMENT-LINK"})
        self.assertEqual(c(f"#ad (paid link) {LINK}."), set())
        self.assertEqual(c("#ad Link soon"), {"COMMENT-LINK"})
        self.assertEqual(c("#ad Link soon", chot=False), set())

    def test_suy_hashtag(self):
        self.assertEqual(viec.hashtag_tu_ten("Máy pha cà phê"), TAG)
        self.assertEqual(viec.hashtag_tu_ten("Đèn bàn"), "#DenBan")
        self.assertLessEqual(len(viec.hashtag_tu_ten("Very " * 30)), 26)


class RepoTam(unittest.TestCase):
    """Chay CLI that tren ban sao repo."""

    def setUp(self):
        tmp = tempfile.TemporaryDirectory()
        self.addCleanup(tmp.cleanup)
        self.root = Path(tmp.name).resolve() / "repo"
        for d in ("src", "templates"):
            shutil.copytree(REPO / d, self.root / d, ignore=shutil.ignore_patterns("__pycache__"))
        (self.root / "du-lieu" / "san-pham").mkdir(parents=True)
        (self.root / "du-lieu" / "00_DROP_HERE").mkdir()

    def chay(self, *args, ma=0, script="viec.py", enc="utf-8"):
        env = {**os.environ, "PYTHONIOENCODING": enc, "PYTHONUTF8": "0"}
        r = subprocess.run([sys.executable, f"src/{script}", *map(str, args)], cwd=self.root, env=env, capture_output=True)
        out = (r.stdout + r.stderr).decode(enc, "replace")
        self.assertNotIn("Traceback", out)
        self.assertEqual(r.returncode, ma, out)
        return out

    def sp(self, code="P001"):
        return viec_sp(self.root, code)

    def state(self, code="P001"):
        return json.loads((self.sp(code) / "trang_thai.json").read_text(encoding="utf-8"))

    def tao(self, code="P001", link=LINK):
        self.chay("tao-sp", code, "B0TEST0000", "Máy pha cà phê", *(["--link-aff", link] if link else []))

    def dien_ho_so(self, code="P001"):
        p = self.sp(code) / f"ho_so_{code}.md"
        dau, muc10 = p.read_text(encoding="utf-8").split("## 10.")
        p.write_text(re.sub(r"<[^<>\n]+>", "Da xac minh", dau) + "## 10." + muc10, encoding="utf-8")
        return p

    def ffmpeg(self, *args):
        subprocess.run([viec.find_bin("ffmpeg"), "-loglevel", "error", "-y", *map(str, args)], check=True)

    def anh(self, code="P001", mau="white"):
        p = self.sp(code) / "00_goc" / f"{code}_ai-ref.jpg"
        self.ffmpeg("-f", "lavfi", "-i", f"color={mau}:s=1280x720", "-frames:v", 1, p)
        return p

    def video(self, ten="clip.mp4", tieng=True):
        p = self.root / "du-lieu" / "00_DROP_HERE" / ten
        a = ["-f", "lavfi", "-i", "sine=d=2"] if tieng else []
        self.ffmpeg("-f", "lavfi", "-i", "testsrc=s=720x1280:d=2:r=10", *a, "-pix_fmt", "yuv420p", p)
        return p

    def duyet(self, code="P001", **kw):
        self.tao(code, **kw)
        self.dien_ho_so(code)
        self.anh(code)
        self.chay("duyet-1a", code)

    def lo_csv(self, lo, code="P001"):
        return self.sp(code) / ("01_moi_pilot" if lo == 0 else f"02_lo_batch/lo_{lo:02d}") / "lo.csv"

    def ghi_lo(self, lo, sua=None, chu=True, code="P001"):
        """Dien lo hop le (moi dong mot prompt, caption rieng), roi cho phep sua tung dong."""
        path = self.lo_csv(lo, code)
        rows = [{**dict.fromkeys(lint.COT_LO, ""), "ma_video": ma} for ma in self.state(code)["cac_lo"][str(lo)]]
        for r in rows:
            n = r["ma_video"][-4:]
            r["prompt"] = prompt(them=f"Kitchen number {int(n)}.")
            if chu:
                r["caption"] = CAP.replace("sorted.", f"take {int(n)}.")
                r["comment_link"] = COMMENT
        rows = sua(rows) if sua else rows
        with path.open("w", encoding="utf-8-sig", newline="") as f:
            w = csv.DictWriter(f, lint.COT_LO)
            w.writeheader()
            w.writerows(rows)

    def giao(self, lo):
        return json.loads((self.lo_csv(lo).parent / "giao.json").read_text(encoding="utf-8"))


def viec_sp(root, code):
    return next(d for d in (root / "du-lieu" / "san-pham").iterdir() if d.name.split("_")[0] == code)


class SanPham(RepoTam):
    def test_ma_sai_dang(self):
        for ma in ("PRD0001", "P1", "P0001", "SP001", "P001-V0001", "P٠٠١"):
            self.assertIn("sai dang", self.chay("tao-sp", ma, "B0TEST0000", "X", ma=1))
        self.assertEqual(list((self.root / "du-lieu" / "san-pham").iterdir()), [])

    def test_khong_tao_lai(self):
        self.tao()
        truoc = (self.sp() / "trang_thai.json").read_bytes()
        self.assertIn("da co", self.chay("tao-sp", "P001", "B0TEST0000", "Ten khac", ma=1))
        self.assertEqual((self.sp() / "trang_thai.json").read_bytes(), truoc)

    def test_khop_dung_ma(self):
        (self.root / "du-lieu" / "san-pham" / "P0010_khac").mkdir()
        self.assertIn("Khong tim thay san pham P001", self.chay("trang-thai", "P001", ma=1))
        self.tao()
        self.assertIn('"ma_sp": "P001"', self.chay("trang-thai", "P001"))

    def test_console_cp1252(self):
        self.chay("tao-sp", "P001", "B0TEST0000", "Máy pha cà phê Đà Lạt", enc="cp1252")
        self.chay("trang-thai", enc="cp1252")
        self.chay("trang-thai", "P001", enc="cp1252")
        self.assertTrue(self.sp().name.isascii())
        p = self.root / "nháp ế.txt"
        p.write_text(prompt(cuoi="Bà mỉm cười."), encoding="utf-8")
        self.chay(p, script="lint_prompt.py", enc="cp1252")

    def test_cap_nhat(self):
        self.tao(link=None)
        self.assertEqual(self.state()["hashtag_sp"], TAG)
        self.assertEqual(self.state()["link_affiliate"], "")
        self.chay("cap-nhat-sp", "P001", "--link-aff", LINK, "--hashtag", "CaPhe")
        self.assertEqual((self.state()["link_affiliate"], self.state()["hashtag_sp"]), (LINK, "#CaPhe"))
        for tag in ("ad", "#", "hai chu", "123"):
            self.chay("cap-nhat-sp", "P001", "--hashtag", tag, ma=1)
        self.chay("cap-nhat-sp", "P001", "--link-aff", "khong-phai-link", ma=1)

    def test_lenh_in_ra_dung_python(self):
        out = self.chay("cai-dat")
        lenh = re.search(r"Buoc tiep theo: (.+?) src/viec\.py", out).group(1).lstrip("& ").strip('"')
        r = subprocess.run([lenh, "-c", "import sys; print(sys.prefix)"], capture_output=True, text=True, check=True)
        self.assertEqual(r.stdout.strip(), sys.prefix)


@unittest.skipUnless(CO_FFMPEG, "can ffmpeg")
class CongDuyet(RepoTam):
    def test_cong_1a(self):
        self.tao()
        self.assertIn("Chua duyet Cong 1A", self.chay("mo-moi", "P001", ma=1))
        self.assertIn("Chua duyet Cong 1A", self.chay("mo-lo", "P001", "--bo-qua-pilot", ma=1))
        self.assertIn("Chua co anh tham chieu", self.chay("duyet-1a", "P001", ma=1))
        anh = self.anh()
        self.assertIn("con o mau", self.chay("duyet-1a", "P001", ma=1))
        self.dien_ho_so()
        that = anh.read_bytes()
        anh.write_text("khong phai anh", encoding="utf-8")
        self.assertIn("Khong doc duoc anh", self.chay("duyet-1a", "P001", ma=1))
        anh.write_bytes(that)
        self.chay("duyet-1a", "P001")
        self.chay("mo-moi", "P001")

    def test_ho_so_trong(self):
        self.tao()
        self.anh()
        p = self.sp() / "ho_so_P001.md"
        p.write_text("# Ho so\n", encoding="utf-8")
        self.assertIn("Thieu muc 1", self.chay("duyet-1a", "P001", ma=1))
        p.write_text("".join(f"## {n}. Muc\n- **Nhan:**\n" for n in range(1, 11)), encoding="utf-8")
        self.assertIn("Muc 3 chua dien: Nhan", self.chay("duyet-1a", "P001", ma=1))

    def test_doi_sau_khi_duyet(self):
        self.duyet()
        p = self.sp() / "ho_so_P001.md"
        goc = p.read_text(encoding="utf-8")
        p.write_text(goc + "- Bai hoc 48h moi\n", encoding="utf-8")   # muc 10 duoc ghi them
        self.chay("mo-moi", "P001")
        p.write_text(goc.replace("Da xac minh", "Mau khac", 1), encoding="utf-8")
        self.assertIn("Ho so da doi", self.chay("mo-moi", "P001", ma=1))
        self.chay("duyet-1a", "P001")
        self.chay("mo-moi", "P001")
        self.anh(mau="red")
        self.assertIn("Anh tham chieu da doi", self.chay("mo-lo", "P001", "--bo-qua-pilot", ma=1))

    def test_chot_mau(self):
        self.duyet()
        video = self.video()
        self.assertIn("Chua mo pilot", self.chay("chot-mau", "P001", "--clip", "P001-V0001", "--video", video, ma=1))
        self.chay("mo-moi", "P001")
        self.chay("mo-moi", "P001")   # chay lai khong ton them ma
        self.assertEqual(self.state()["ma_video_tiep_theo"], 2)
        self.chay("chot-mau", "P001", "--clip", "P001-V0001", ma=2)
        self.assertIn("khong phai pilot", self.chay("chot-mau", "P001", "--clip", "P001-V0009", "--video", video, ma=1))
        self.assertIn("Khong tim thay file", self.chay("chot-mau", "P001", "--clip", "P001-V0001", "--video", "x.mp4", ma=1))
        gia = self.root / "gia.mp4"
        gia.write_text("khong phai video", encoding="utf-8")
        self.assertIn("khong doc duoc", self.chay("chot-mau", "P001", "--clip", "P001-V0001", "--video", gia, ma=1))
        anh = self.sp() / "00_goc" / "P001_ai-ref.jpg"
        self.assertIn("khong phai video that", self.chay("chot-mau", "P001", "--clip", "P001-V0001", "--video", anh, ma=1))
        self.assertIn("can 1 video moi", self.chay("mo-lo", "P001", ma=1))
        self.assertFalse(self.state()["pilot_chot_mau"])
        self.chay("chot-mau", "P001", "--clip", "P001-V0001", "--video", video)
        self.chay("mo-lo", "P001", "--so-luong", 2)


@unittest.skipUnless(CO_FFMPEG, "can ffmpeg")
class Lo(RepoTam):
    def setUp(self):
        super().setUp()
        self.duyet()
        self.chay("mo-lo", "P001", "--so-luong", 2, "--bo-qua-pilot")

    def kiem(self, lo=1, ma=0, lenh="kiem-lo"):
        return self.chay(lenh, "P001", "--lo", lo, ma=ma)

    def test_khong_ghi_de_lo_csv(self):
        self.ghi_lo(1)
        truoc = self.lo_csv(1).read_bytes()
        st = self.state()
        st["so_lo_da_mo"] = 0
        (self.sp() / "trang_thai.json").write_text(json.dumps(st), encoding="utf-8")
        self.assertIn("khong ghi de", self.chay("mo-lo", "P001", "--bo-qua-pilot", ma=1))
        self.assertEqual(self.lo_csv(1).read_bytes(), truoc)
        self.assertEqual(self.state(), st)

    def test_ma_lien_tuc(self):
        self.chay("mo-moi", "P001")
        self.chay("mo-lo", "P001", "--so-luong", 1, "--bo-qua-pilot")
        st = self.state()
        self.assertEqual(st["cac_lo"], {"1": ["P001-V0001", "P001-V0002"], "2": ["P001-V0004"]})
        self.assertEqual(st["pilot_ma"], "P001-V0003")
        self.chay("mo-lo", "P001", "--so-luong", 0, "--bo-qua-pilot", ma=1)

    def test_lo_rong_va_sai_cot(self):
        self.ghi_lo(1, lambda r: [])
        self.assertIn("LO-RONG", self.kiem(ma=1))
        self.lo_csv(1).write_text("ma_video;prompt\nP001-V0001;x\n", encoding="utf-8")
        self.assertIn("LO-COT", self.kiem(ma=1))
        self.lo_csv(1).write_text(",".join(lint.COT_LO) + "\nP001-V0001,y,one, two,cap,com\n", encoding="utf-8")
        self.assertIn("lech cot", self.kiem(ma=1))

    def test_ma_trong_lo(self):
        def dat(i, ma):
            def f(rows):
                rows[i]["ma_video"] = ma
                return rows
            return f
        for sua, rule in ((dat(0, ""), "MA-THIEU"), (dat(1, "P002-V0002"), "MA-SP"), (dat(1, "P001-002"), "MA-DANG"),
                          (dat(1, "P001-V0003"), "MA-THUTU"), (dat(1, "P001-V0001"), "TRUNG-MA"),
                          (lambda r: r[::-1], "MA-THUTU"), (lambda r: r[:1], "MA-THIEU")):
            self.ghi_lo(1, sua)
            self.assertIn(rule, self.kiem(ma=1))

    def test_trung_trong_lo(self):
        def chung_prompt(rows):
            rows[1]["prompt"] = "P001-V0002\n" + rows[0]["prompt"].upper().replace("S:", "s:")
            return rows

        def chung_caption(rows):
            rows[1]["caption"] = rows[0]["caption"].replace("Slow", "SLOW")
            return rows
        self.ghi_lo(1, chung_prompt)
        self.assertIn("TRUNG-PROMPT", self.kiem(ma=1))
        self.ghi_lo(1, chung_caption)
        self.assertIn("TRUNG-CAPTION", self.kiem(ma=1))

    def test_trung_giua_cac_lo(self):
        self.ghi_lo(1)
        self.kiem()
        self.kiem()                       # kiem lai chinh lo do
        self.kiem(lenh="chot-giao")
        self.assertEqual(len(json.loads((self.sp() / "da_dung.json").read_text(encoding="utf-8"))["ban_ghi"]), 2)
        with self.lo_csv(1).open(encoding="utf-8-sig", newline="") as f:
            cu = list(csv.DictReader(f))
        self.chay("mo-lo", "P001", "--so-luong", 1, "--bo-qua-pilot")
        for cot, rule in (("prompt", "TRUNG-PROMPT"), ("caption", "TRUNG-CAPTION"), ("ma_video", "TRUNG-MA")):
            self.ghi_lo(2, lambda rows: [{**rows[0], cot: cu[1][cot]}])
            self.assertIn(rule, self.kiem(2, ma=1))
        self.ghi_lo(2)
        self.kiem(2)
        self.kiem(1)

    def test_chu_trong(self):
        self.ghi_lo(1, chu=False)
        self.assertIn("CON THIEU: 2 dong", self.kiem())
        self.assertEqual(self.giao(1)["con_thieu"][0], {"ma_video": "P001-V0001", "thieu": ["caption", "comment"]})
        self.assertFalse(self.giao(1)["san_sang_dang"])
        self.assertIn("CON-THIEU", self.kiem(ma=1, lenh="chot-giao"))
        self.assertFalse(self.giao(1)["dat"])   # phieu cu khong con ghi la dat
        self.ghi_lo(1)
        self.kiem(lenh="chot-giao")
        self.assertTrue(self.giao(1)["san_sang_dang"])

    def loai(self, ma, *args, kq=0):
        return self.chay("loai", "P001", ma, *(args or ["--ly-do", "Hộp méo"]), ma=kq)

    def bo_chu(self, *mas, **them):
        """Lo day du, tru cac ma nay de trong caption/comment."""
        self.ghi_lo(1, lambda rows: [{**r, "caption": "", "comment_link": "", **them} if r["ma_video"] in mas else r
                                     for r in rows])

    def test_loai_video_hong(self):
        self.bo_chu("P001-V0002")
        self.assertIn("CON-THIEU", self.kiem(ma=1, lenh="chot-giao"))
        truoc = self.lo_csv(1).read_bytes()
        self.loai("P001-V0002")
        self.assertEqual(self.state()["video_loai"]["P001-V0002"]["ly_do"], "Hộp méo")
        out = self.kiem(lenh="chot-giao")
        self.assertIn("DAT  (1): P001-V0001", out)
        self.assertIn("LOAI (1): P001-V0002 (Hộp méo)", out)
        g = self.giao(1)
        self.assertEqual((g["san_sang_dang"], g["ma_dat"], g["ma_loai"], g["con_thieu"]),
                         (True, ["P001-V0001"], [{"ma_video": "P001-V0002", "ly_do": "Hộp méo"}], []))
        self.assertEqual(self.lo_csv(1).read_bytes(), truoc)
        self.chay("mo-lo", "P001", "--so-luong", 1, "--bo-qua-pilot")
        self.assertEqual(self.state()["cac_lo"]["2"], ["P001-V0003"])   # khong cap lai ma da loai

    def test_loai_sai_cach(self):
        for ma in ("P001-V0003", "P002-V0001", "abc"):
            self.assertIn("khong thuoc lo", self.loai(ma, kq=1))
        self.loai("P001-V0001", "--ly-do", "  ", kq=1)
        self.loai("P001-V0001", "--bo", kq=1)
        self.chay("loai", "P001", "P001-V0001", ma=2)
        self.assertEqual(self.state()["video_loai"], {})
        self.loai("P001-V0001")
        self.assertIn("da bi loai", self.loai("P001-V0001", kq=1))

    def test_loai_khong_che_loi_khac(self):
        self.loai("P001-V0002")
        self.bo_chu("P001-V0001", "P001-V0002")
        self.assertIn("CON-THIEU", self.kiem(ma=1, lenh="chot-giao"))
        self.ghi_lo(1, lambda rows: rows[:1])                 # dong da loai bien mat
        self.assertIn("MA-THIEU", self.kiem(ma=1, lenh="chot-giao"))
        self.ghi_lo(1, lambda rows: rows[1:])                 # dong con giu bien mat
        self.assertIn("MA-THIEU", self.kiem(ma=1, lenh="chot-giao"))
        self.bo_chu("P001-V0002", prompt=prompt(them="Best price. "))
        self.assertIn("R10-PRICE", self.kiem(ma=1))           # prompt van kiem nhu cu

    def test_loai_ca_lo(self):
        self.ghi_lo(1)
        self.loai("P001-V0001")
        self.loai("P001-V0002")
        self.kiem()
        self.assertFalse(self.giao(1)["san_sang_dang"])
        self.assertIn("LO-LOAI-HET", self.kiem(ma=1, lenh="chot-giao"))
        self.assertFalse(self.giao(1)["san_sang_dang"])

    def test_doi_dau_loai_huy_phieu_cu(self):
        self.ghi_lo(1)
        self.kiem(lenh="chot-giao")
        for args in ((), ("--bo",)):
            self.assertIn("het hieu luc", self.loai("P001-V0002", *args))
            g = self.giao(1)
            self.assertEqual((g["dat"], g["san_sang_dang"], g["ma_dat"]), (False, False, []))
            self.assertIn("het_hieu_luc", g)
            self.assertEqual(self.state()["giai_doan"], "LO_01_CAN_CHOT_LAI")
            self.kiem(lenh="chot-giao")
            self.assertTrue(self.giao(1)["san_sang_dang"])
            self.assertNotIn("het_hieu_luc", self.giao(1))
        self.assertEqual(self.giao(1)["ma_dat"], ["P001-V0001", "P001-V0002"])

    def test_dong_loai_van_chong_trung(self):
        self.ghi_lo(1)
        self.loai("P001-V0002")
        self.kiem(lenh="chot-giao")
        with self.lo_csv(1).open(encoding="utf-8-sig", newline="") as f:
            cu = list(csv.DictReader(f))[1]
        self.ghi_lo(1, lambda rows: [{**rows[0], "caption": cu["caption"]}, rows[1]])
        self.assertIn("TRUNG-CAPTION", self.kiem(ma=1, lenh="chot-giao"))
        self.chay("mo-lo", "P001", "--so-luong", 1, "--bo-qua-pilot")
        for cot, rule in (("prompt", "TRUNG-PROMPT"), ("caption", "TRUNG-CAPTION")):
            self.ghi_lo(2, lambda rows: [{**rows[0], cot: cu[cot]}])
            self.assertIn(rule, self.kiem(2, ma=1))

    def test_thieu_link_affiliate(self):
        self.chay("cap-nhat-sp", "P001", "--link-aff", "")
        self.ghi_lo(1, chu=False)
        self.assertIn("chua co link affiliate", self.kiem())
        self.assertTrue(self.giao(1)["thieu_link_affiliate"])
        self.ghi_lo(1)
        self.assertIn("khong tu ghep", self.kiem(ma=1))

    def test_ghi_so_lieu(self):
        self.chay("ghi-so-lieu", "P001", "P001-V0002", "--views", 5, "--notes", "a\tb")
        for ma in ("P001-V0003", "P002-V0001", "P001-V0000", "abc"):
            self.chay("ghi-so-lieu", "P001", ma, ma=1)


@unittest.skipUnless(CO_FFMPEG, "can ffmpeg")
class VideoVaTronLuong(RepoTam):
    def test_qa_chay_hai_lan(self):
        self.video("Máy ế.mp4")
        for enc in ("utf-8", "cp1252"):
            out = self.chay("--latest", 1, script="qa_video.py", enc=enc)
            try:
                import numpy  # noqa: F401
                self.assertIn("median changed area", out)
            except ImportError:
                self.assertIn("chua co numpy", out)
        self.assertEqual(len(list((self.root / "du-lieu/00_DROP_HERE/_qa_tmp").glob("*grid12.jpg"))), 1)

    def test_qa_bao_dung_loi(self):
        self.chay(self.video(tieng=False), script="qa_video.py")
        # numpy gia lam tempo.py hong vi ly do khac: phai in ly do that, khong do cho thieu numpy.
        (self.root / "src" / "numpy.py").write_text("raise RuntimeError('loi that su')\n", encoding="utf-8")
        out = self.chay("--latest", 1, script="qa_video.py")
        self.assertIn("loi that su", out)
        self.assertNotIn("pip install", out)
        hong = self.root / "hong.mp4"
        hong.write_text("x", encoding="utf-8")
        self.assertIn("Khong QA duoc", self.chay(hong, script="qa_video.py", ma=1))

    def test_tron_luong(self):
        self.duyet()
        self.chay("mo-moi", "P001")
        nhap = self.sp() / "01_moi_pilot" / "P001-V0001_pilot.txt"
        self.assertIn("R0-MAU", self.chay(nhap, script="lint_prompt.py", ma=1))
        nhap.write_text("P001-V0001\n" + prompt(), encoding="utf-8")
        self.chay(nhap, script="lint_prompt.py")
        video = self.video()
        self.chay("--latest", 1, script="qa_video.py")
        self.chay("chot-mau", "P001", "--clip", "P001-V0001", "--video", video, "--ghi-chu", "Góc tĩnh")
        self.chay("mo-moi", "P001", ma=1)
        self.ghi_lo(0)
        self.chay("chot-giao", "P001", "--lo", 0)
        self.chay("mo-lo", "P001", "--so-luong", 3)
        self.ghi_lo(1, chu=False)
        self.chay("kiem-lo", "P001", "--lo", 1)
        self.chay("chot-giao", "P001", "--lo", 1, ma=1)
        self.ghi_lo(1)
        self.chay("chot-giao", "P001", "--lo", 1)
        self.assertEqual(self.state()["cac_lo"], {"0": ["P001-V0001"], "1": ["P001-V0002", "P001-V0003", "P001-V0004"]})
        self.assertEqual(self.state()["giai_doan"], "DA_CHOT_GIAO_LO_01")

    def test_lo_khong_dung_lai_prompt_pilot(self):
        self.duyet()
        self.chay("mo-moi", "P001")
        (self.sp() / "01_moi_pilot" / "P001-V0001_pilot.txt").write_text("P001-V0001\n" + prompt(), encoding="utf-8")
        self.chay("chot-mau", "P001", "--clip", "P001-V0001", "--video", self.video())
        self.chay("mo-lo", "P001", "--so-luong", 1)
        self.ghi_lo(1, lambda rows: [{**rows[0], "prompt": prompt()}])
        self.assertIn("TRUNG-PROMPT", self.chay("kiem-lo", "P001", "--lo", 1, ma=1))

    def test_ghep_anh(self):
        d = self.root / "anh"
        d.mkdir()
        for i, m in enumerate(("red", "blue")):
            self.ffmpeg("-f", "lavfi", "-i", f"color={m}:s=200x200", "-frames:v", 1, d / f"{i}.jpg")
        self.chay("--help", script="ghep_anh.py")
        self.chay(d, self.root / "ra.jpg", script="ghep_anh.py")


class TaiLieu(unittest.TestCase):
    def test_khong_con_luat_cu(self):
        docs = [*REPO.glob("*.md"), *REPO.glob("templates/*.md"), *REPO.glob(".agents/skills/*/*.md"), *REPO.glob("src/*.py")]
        self.assertGreater(len(docs), 12)
        for p in docs:
            m = re.search(r"\bPRD|≤ 600|2\.0 ?(?:s|giây)|2–4 cảnh|[A-Z]:\\", p.read_text(encoding="utf-8"))
            self.assertIsNone(m, f"{p.name}: {m and m.group(0)}")

    def test_lien_ket_noi_bo(self):
        for p in [*REPO.glob("*.md"), *REPO.glob(".agents/skills/*/*.md")]:
            for link in re.findall(r"\]\(([^)#]+)\)", p.read_text(encoding="utf-8")):
                if not link.startswith("http"):
                    self.assertTrue((p.parent / link).exists(), f"{p.name}: {link}")


if __name__ == "__main__":
    unittest.main()
