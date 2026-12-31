# AFFILIATE VIDEO FACTORY v3.1 — Bộ Khung Sản Xuất Video AI Affiliate (Google Flow)

> **Triết lý lõi:** **Khóa thép Sản phẩm, Ảnh tham chiếu & Vật lý AI** — **Thả tự do 100% Sáng tạo Kịch bản & Hook** — **Chạy Mồi 1 Video Chuẩn (`Pilot`) rồi mới Bung 1 Lô Video (`Batch lo.csv`)**.
> Chạy đa nền tảng (**Windows & macOS**) bằng Python 3.9+ và `ffmpeg`, thiết kế sẵn cho Antigravity (và mọi AI Agent hỗ trợ `.agents/skills/`).

> **Lệnh theo máy:** Windows gõ `python src/...`, macOS gõ `python3 src/...`. Tài liệu viết `python`; trên macOS thay bằng `python3`. Lệnh máy in ra màn hình đã đúng với trình Python đang chạy.

---

## Nguyên Tắc Điều Phối Bắt Buộc
1. **Giữ 2 Cổng Duyệt của Con Người:**
   - **Cổng 1A (Sau Hồ sơ 10 mục + Ảnh tham chiếu):** Dừng chờ người dùng xác nhận sản phẩm & ảnh chuẩn 100% hàng thật rồi mới sang bước viết Prompt. **AI chỉ chạy `duyet-1a` sau khi người dùng nói duyệt.** Ảnh hoặc hồ sơ đổi sau đó thì phải xin duyệt lại.
   - **Cổng 2 (Chốt Video Mồi / Chốt Lô):** Chỉ bung 1 lô `lo.csv` sau khi **1 video mồi (`Pilot`) đã chạy đẹp, đúng sản phẩm & đúng vật lý** trên Google Flow (trừ khi người dùng chủ động yêu cầu bỏ qua). **AI chỉ chạy `chot-mau` sau khi người dùng nói chốt**, kèm file video thật; chỉ dùng `--bo-qua-pilot` khi chính người dùng yêu cầu.
2. **Không tự ý xóa file gốc:** Không xóa video người dùng tải về khi chưa có lệnh xác nhận.
3. **Không bịa dữ liệu:** Không đoán link Affiliate, không bịa tính năng, không ghi giá/khuyến mãi hay hứa hẹn y tế vào video, caption, comment.
4. **Mã sản phẩm do người dùng đưa** (dạng `P001`). Thiếu thì hỏi, không tự đặt. Mã video (`P001-V0001`) do máy cấp, nối tiếp theo từng sản phẩm, pilot và lô chung một dãy; không sửa tay, không đưa vào caption hay comment.
5. **Tách bạch Khóa Vật Lý vs. Tự Do Sáng Tạo:**
   - **Bắt buộc tuân thủ 100%:** Skill `01-ho-so-san-pham`, `02-anh-tham-chieu`, `04-vat-ly-va-prompt-flow`, `05-qa-video-va-flow-edit`.
   - **Tự do sáng tạo tối đa:** Skill `03-kich-ban-tu-do` — không ép khuôn kịch bản hay công thức Hook cố định cho người dùng.

---

## Bản Đồ 6 Skill Trong `.agents/skills/` & Công Cụ Python `src/`
1. **[01-ho-so-san-pham](.agents/skills/01-ho-so-san-pham/SKILL.md):** Chạy `python src/viec.py tao-sp <MA_SP> <ASIN> "<Ten SP>"` → lập Hồ sơ Sự thật 10 mục (chống nhảy màu, lệch phụ kiện, khóa kích thước đời thường & điều SP không làm).
2. **[02-anh-tham-chieu](.agents/skills/02-anh-tham-chieu/SKILL.md):** Xuất đúng **1 tấm ảnh tham chiếu `16:9` 3 cột nền trắng studio** (`0%` chữ thông số/banner/mặt mẫu) → dừng xin duyệt **Cổng 1A** → người dùng duyệt thì chạy `viec.py duyet-1a <MA_SP>`.
3. **[03-kich-ban-tu-do](.agents/skills/03-kich-ban-tu-do/SKILL.md):** Người dùng & AI tự do nghĩ kịch bản/Hook theo phong cách riêng (hài, drama, ASMR, cảm xúc, có thoại hoặc không thoại).
4. **[04-vat-ly-va-prompt-flow](.agents/skills/04-vat-ly-va-prompt-flow/SKILL.md):**
   - **Pha Mồi (1 Video):** `viec.py mo-moi` → viết 1 Prompt chuẩn 7 rào chắn vật lý (tối đa `5 cảnh / 13s`, mỗi cảnh từ `1.2s`, trên `600 từ` cảnh báo, trên `900 từ` là lỗi, `0 cm/mm`, Luật Vật 1 Mặt, khóa 1 góc tĩnh) và [Sổ lỗi Flow](.agents/skills/04-vat-ly-va-prompt-flow/so-loi-flow.md) → chạy `python src/lint_prompt.py` đạt **`0 ERROR`** → chạy Google Flow & QA → người dùng chốt thì chạy `viec.py chot-mau`.
   - **Pha Bung Lô (`lo.csv`):** `viec.py mo-lo <MA_SP> --so-luong N` → sinh `N` prompt kế thừa khóa vật lý từ clip Pilot → chạy `viec.py kiem-lo` (`0 ERROR` + chống trùng mã/prompt/caption với cả lô cũ + xuất `giao.json`).
5. **[05-qa-video-va-flow-edit](.agents/skills/05-qa-video-va-flow-edit/SKILL.md):** Chạy `python src/qa_video.py --latest 1` (12 khung + MP3 + `tempo.py` đo giây chết) → chấm vật lý nghiêm / vá 2s cuối bằng Flow Edit / **mở hội thoại mới dán `PHIEU_QC_PHIEN_MOI.md` để QC lô độc lập** → viết caption/comment (caption dưới 110 ký tự + đúng 5 hashtag; comment đặt `#ad` ngay đầu + `(paid link)` trước mỗi link) → người dùng loại video hỏng nào thì chạy `viec.py loai <MA_SP> <MA_VIDEO> --ly-do "..."` (không xoá dòng, AI không tự loại) → `viec.py chot-giao` đạt `0 ERROR` mới đăng các mã đạt.
6. **[06-hoc-so-lieu-48h](.agents/skills/06-hoc-so-lieu-48h/SKILL.md):** *(Tùy chọn)* Chạy `viec.py ghi-so-lieu` lưu chỉ số thật 48h (Views, 3s hold, Avg watch, Comments, Link Clicks, Amazon Orders).
