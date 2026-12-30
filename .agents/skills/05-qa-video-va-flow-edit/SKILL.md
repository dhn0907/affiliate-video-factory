---
name: 05-qa-video-va-flow-edit
description: Kiểm định video thành phẩm bằng 12 khung hình + MP3 + đo giây chết (tempo.py), chấm nghiêm vật lý không nới tay, xuất lệnh Flow Edit vá 2 giây cuối và quy trình QC độc lập ở hội thoại mới.
---

# Skill 05 — Kiểm Định Video (QA), Vá Flow Edit & QC Độc Lập

## 1. Soi Video Thành Phẩm (Chạy bằng `src/qa_video.py`)
Khi người dùng tải `.mp4` từ Google Flow thả vào `du-lieu/00_DROP_HERE/`:
```bash
python src/qa_video.py --latest 1
```
Script tự động xuất:
- Độ phân giải & thời lượng (`ffprobe`) — cảnh báo ngay nếu chỉ là bản xem trước `< 720p`.
- Lưới **12 khung hình (`_grid12.jpg`)** + file **âm thanh (`.mp3`)**.
- Báo cáo đoạn đứng hình / giây chết từ **`src/tempo.py`**.

## 2. Kỷ Luật Chấm Vật Lý Nghiêm (Cấm Chấm Nới Tay!)
AI bắt buộc **xem đủ 12 khung VÀ nghe trọn file `.mp3`**, kiểm tra 4 chốt cứng:
1. **Sản phẩm (đối chiếu `ho_so_<PRD>.md`):** Đúng số lượng (0 nhân đôi), đúng màu/logo, đúng chiều đầu ra, không mọc thêm màn hình/chi tiết mặt lưng.
2. **Vật lý & Vật 1 mặt:** Không vật bay lơ lửng, không xuyên cửa/xuyên tay, đủ ngón tay/4 chân thú, **mặt ảnh/màn hình phải hướng về mắt nhân vật** (không nhìn vào mặt lưng trắng!).
3. **Sạch khung hình:** Không chữ rác, không icon loa/sóng Wi-Fi.
4. **Âm thanh (`.mp3`):** Không tiếng thở/hát `choir`, không cụt đuôi cuối clip, SFX khớp hình.

> **Luật cứng:** Dính **bất kỳ 1 lỗi vật lý rõ ràng nào** → **KHÔNG ĐƯỢC CHẤM CAO**, bắt buộc báo **`LOẠI`** hoặc đề xuất **Flow Edit**!

## 3. Tiết Kiệm Credit Bằng Flow Edit
Nếu `8–10 giây` đầu đã hoàn hảo mà chỉ lỗi nhẹ `2–3 giây` cuối (VD: hướng mặt ảnh ở cảnh kết, 1 chi tiết thừa nhỏ) → ưu tiên viết **1 câu lệnh Flow Edit ngắn bằng tiếng Anh** để người dùng vá trực tiếp trên chính clip đó thay vì chạy lại từ đầu.

## 4. QC Độc Lập Cho Lô Video (Không Tự Chấm Mình!)
Trước khi chạy hàng loạt `lo.csv`, **mở 1 hội thoại AI hoàn toàn mới** và dán file `PHIEU_QC_PHIEN_MOI.md` (do `viec.py mo-lo` tạo sẵn) để một AI khác phiên chấm khách quan 100%.

## 5. Bảo Toàn Dữ Liệu
- **Không tự ý xóa file video gốc** khi chưa có lệnh xác nhận của người dùng.
- Chỉ xuất bộ **Caption & Comment ghim** (có công bố `#ad` / `#commissionsearned` theo chuẩn Amazon Associates & FTC hiện hành) **sau khi người dùng chốt video** (hoặc khi người dùng yêu cầu).
