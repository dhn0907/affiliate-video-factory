# HƯỚNG DẪN NGƯỜI MỚI — `affiliate-video-factory` v3.1

Tài liệu này giúp người mới hiểu rõ **Repo làm được gì**, **bước nào AI tự làm**, **bước nào Người làm**, và cách đi từ **1 link Amazon → 1 video mồi đẹp → bung ra cả 1 lô video** mà không bị lỗi vật lý!

> **Lệnh theo máy:** Windows gõ `python src/...`, macOS gõ `python3 src/...`. Bình thường AI tự chạy lệnh, bạn chỉ cần nhắn tin.

---

## 1. Repo này giữ chặt cái gì & thả tự do cái gì?
- **🔒 KHÓA THÉP (Bắt buộc để video không bị hỏng/méo/tốn credit):**
  1. **Sản phẩm thật 100%:** Hồ sơ 10 mục bắt chặt lỗi nhảy biến thể màu, lệch số món và ghi rõ điều sản phẩm **không bao giờ làm**.
  2. **Ảnh tham chiếu 1 tấm duy nhất:** 3 cột tách nền trắng studio, **0% chữ thông số / banner / mặt mẫu**.
  3. **Vật lý sản phẩm, tình huống & kích thước:** Tối đa `5 cảnh / 13s`, mỗi cảnh từ `1.2s`, prompt nên trong `600 từ` (trên `900 từ` là lỗi), khóa kích thước bằng vật đời thường (`0 cm/mm`), Luật Vật 1 Mặt (không nhìn vào lưng ảnh/màn hình), khóa 1 góc tĩnh lúc demo, không nhắc giá/hứa hẹn y tế.
- **🎨 THẢ TỰ DO 100% (Để bạn tự do sáng tạo):**
  - **Kịch bản, Hook, phong cách kể chuyện** (hài, drama, cảm xúc, ASMR, có thoại hay không thoại, bối cảnh nào) → **HOÀN TOÀN DO BẠN QUYẾT ĐỊNH**, Repo không ép khuôn!

---

## 2. Quy Trình 6 Bước (Phân Vai Rõ AI vs. Người)

### Bước 1 — Lập Hồ Sơ 10 Mục & Ảnh Tham Chiếu
- **👤 Bạn làm:** Nhắn cho AI: *"Làm video affiliate cho sản phẩm này, mã P001: `<link Amazon>`, link affiliate: `<link của bạn>`"*. Mã sản phẩm do bạn đặt (`P001`, `P002`…); chưa có link affiliate thì đưa sau cũng được.
- **🤖 AI tự làm:** Chạy `python src/viec.py tao-sp`, đọc trực tiếp trang Amazon điền đủ **Hồ sơ 10 mục** (`ho_so_P001.md`) và tạo **1 tấm ảnh tham chiếu 3 cột nền trắng** (`P001_ai-ref.jpg`).
- **🚦 CỔNG DUYỆT 1A (Bạn duyệt):** Xem nhanh hồ sơ & ảnh xem có đúng 100% hàng thật chưa rồi nhắn **"duyệt"**. AI chỉ chạy `viec.py duyet-1a P001` sau khi bạn nhắn duyệt. Nếu ảnh hoặc hồ sơ đổi sau đó, AI phải hỏi bạn duyệt lại.

### Bước 2 — Pha Mồi: Chạy Thử ĐÚNG 1 Video (`Pilot`)
- **👤 Bạn làm:** Nói ý tưởng kịch bản bạn thích *(hoặc nhờ AI gợi ý vài hướng mở để chọn)*.
- **🤖 AI tự làm:** Chạy `python src/viec.py mo-moi P001` → viết **1 Prompt tiếng Anh chuẩn vật lý** → tự kiểm bằng `python src/lint_prompt.py` đạt **`0 ERROR`**.
- **👤 Bạn làm:** Copy Prompt + đính tấm ảnh tham chiếu dán lên **Google Flow (`Omni 1.2 Flash`, `9:16`, `13s`)** bấm chạy → tải `.mp4` thả vào thư mục `du-lieu/00_DROP_HERE/`.

### Bước 3 — Soi Video (QA) & Chốt Mẫu Pilot
- **🤖 AI tự làm:** Chạy `python src/qa_video.py --latest 1` → tự xuất **12 khung hình + file `.mp3` + đo đoạn đứng hình (`tempo.py`)** → soi nghiêm vật lý & sản phẩm. Nếu chỉ lỗi nhẹ 2 giây cuối, AI viết **1 câu Flow Edit ngắn** để bạn vá tiết kiệm credit.
- **🚦 CỔNG DUYỆT 2 (Bạn chốt mẫu):** Khi 1 video mồi đã đẹp, đúng sản phẩm & đúng vật lý → bạn xác nhận để AI chạy:
  ```bash
  python src/viec.py chot-mau P001 --clip P001-V0001 --video "<file .mp4>" --ghi-chu "<Cac khoa vat ly da thang>"
  ```

### Bước 4 — Pha Bung Lô: Nhân Bản Ra 1 Lô `N` Video (`lo.csv`)
Khi đã có 1 video mồi chuẩn làm gốc, bạn không cần dò lại vật lý nữa — bung luôn 1 lô `10–20` video:
- **🤖 AI tự làm:**
  1. Chạy `python src/viec.py mo-lo P001 --so-luong 10` → tạo `lo.csv` và `PHIEU_QC_PHIEN_MOI.md`.
  2. Kế thừa **100% khóa sản phẩm & vật lý đã thắng từ clip mồi**, viết `10` ý tưởng/bối cảnh khác nhau vào `lo.csv`.
  3. Chạy `python src/viec.py kiem-lo P001 --lo 1` → máy kiểm **100% dòng** (`0 ERROR` + chống trùng mã, prompt, caption với cả các lô trước) rồi xuất `giao.json`.
- **👤 Bạn làm (QC Độc Lập):** Mở **1 hội thoại AI mới hoàn toàn**, dán nội dung file `PHIEU_QC_PHIEN_MOI.md` để 1 AI khác phiên chấm kiểm tra lô trước khi bạn mang đi chạy hàng loạt!

### Bước 5 — Caption, Comment & Chốt Giao
- **👤 Bạn làm:** Chọn video đạt, nói rõ video nào loại và vì sao; đưa link affiliate nếu chưa đưa.
- **🤖 AI tự làm:** Đánh dấu video bạn loại (không cần viết caption cho video đó; loại nhầm thì thêm `--bo` thay cho `--ly-do`):
  ```bash
  python src/viec.py loai P001 P001-V0003 --ly-do "Hộp bị méo"
  ```
- **🤖 AI tự làm:** Viết caption (dưới `110` ký tự, đúng `5` hashtag, có `#ad` và hashtag tên sản phẩm) và comment (có `(paid link)` ngay trước link), rồi chạy bước kiểm cuối:
  ```bash
  python src/viec.py chot-giao P001 --lo 1
  ```
  Còn trống caption/comment, sai link hay nhắc giá thì máy chặn. Video mồi là lô 0: `--lo 0`.

### Bước 6 — Vòng Học Số Liệu 48 Giờ *(Tùy chọn)*
- **👤 Bạn làm:** Sau khi đăng 48h, chụp ảnh chỉ số thật (View, giữ chân 3s, Thời gian xem TB, Comment, Click link, Đơn Amazon) gửi vào chat.
- **🤖 AI tự làm:** Ghi vào `so_lieu_48h.tsv` bằng `viec.py ghi-so-lieu` và rút 1–2 dòng kinh nghiệm thật cho lô kế tiếp.

---

## 3. Lưu ý an toàn dữ liệu
- Thư mục `du-lieu/` (chứa sản phẩm, link affiliate, ảnh và video của riêng bạn) đã được chặn trong `.gitignore` — **không tự đẩy thư mục `du-lieu/` lên GitHub công khai**.
- Chỉ cần xuất Caption & Comment gắn link Affiliate sau khi bạn đã chốt video. Công bố `#ad` và `(paid link)` là bắt buộc.
