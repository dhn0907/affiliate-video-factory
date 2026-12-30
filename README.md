# Affiliate Video Factory v3.0

> **Người mới bắt đầu đọc ngay:** [HUONG_DAN_NGUOI_MOI.md](HUONG_DAN_NGUOI_MOI.md)

Bộ khung gọn nhẹ, đa nền tảng (**Windows & macOS**) giúp sản xuất video **AI Affiliate Amazon** trên **Google Flow (`Omni 1.2 Flash`, `9:16`, mặc định `13 giây`)** theo triết lý:
- **Khóa thép:** Đúng sản phẩm thật (Hồ sơ 10 mục) · Ảnh tham chiếu 1 tấm sạch 0% chữ · Rào chắn Vật lý sản phẩm, tình huống & kích thước · Linter tự động (`0 ERROR`) · QC độc lập ở phiên mới.
- **Tự do 100%:** Không ép khuôn kịch bản hay công thức Hook — người mới hoàn toàn tự do sáng tạo theo phong cách riêng.
- **Quy trình 2 Pha thực chiến:** **Chạy Mồi 1 Video chuẩn vật lý (`Pilot`)** → chốt mẫu → **Bung 1 Lô `N` video (`lo.csv`)** kế thừa toàn bộ khóa vật lý đã thắng!

## Cài đặt nhanh trong 1 phút
1. Yêu cầu máy có **Python 3** và **ffmpeg** *(tùy chọn cài thêm `pip install numpy` nếu muốn bật máy đo giây chết `tempo.py`)*.
2. Mở thư mục gốc repo này bằng **Antigravity** (hoặc AI Agent hỗ trợ `.agents/skills/`).
3. Chạy kiểm tra công cụ cục bộ:
   ```bash
   python src/viec.py cai-dat
   ```
4. Nhắn cho AI: **`"Làm video affiliate cho sản phẩm này, mã PRD0001: <link Amazon>"`** — AI sẽ tự chạy từng bước và dừng đúng 2 cổng duyệt!

## Cấu trúc Repo (Siêu gọn — 100% đa nền tảng)
- `AGENTS.md` — Luật điều phối tổng (AI tự nạp khi mở thư mục).
- `HUONG_DAN_NGUOI_MOI.md` — Hướng dẫn từng bước cho người mới (AI làm gì · Người làm gì).
- `.agents/skills/` — **6 skill tinh gọn** (`01-ho-so-san-pham` → `06-hoc-so-lieu-48h`).
- `src/` — Bộ công cụ Python chạy cả Windows & macOS:
  - `viec.py` — Quản lý sản phẩm, 2 cổng duyệt, chuyển từ Pha Mồi sang Pha Bung Lô (`lo.csv`), chống trùng và lưu số liệu 48h.
  - `lint_prompt.py` — Bộ kiểm tra Vật lý & Tuân thủ cho 1 prompt hoặc cả lô `lo.csv` (`≤ 600 từ`, `2–4 cảnh`, `≥ 2.0s/cảnh`, `0 cm/mm`, `0 giá/y tế/phi vật lý`).
  - `qa_video.py` + `tempo.py` + `study.py` — Cắt 12 khung hình + tách `.mp3` + phát hiện đoạn đứng hình.
  - `ghep_anh.py` — Công cụ dự phòng ghép ảnh tham chiếu 16:9 nền trắng.
- `templates/MAU_HO_SO_10_MUC.md` — Khuôn Hồ sơ Sự thật Sản phẩm 10 mục.
- `du-lieu/` — Nơi chứa dữ liệu sản phẩm và video riêng của bạn *(đã đưa vào `.gitignore`, không bị lộ khi đẩy Git)*.
