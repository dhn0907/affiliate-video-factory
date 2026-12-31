---
name: 05-qa-video-va-flow-edit
description: Kiểm định video thành phẩm bằng 12 khung hình + MP3 + đo giây chết (tempo.py), chấm nghiêm vật lý không nới tay, xuất lệnh Flow Edit vá 2 giây cuối, QC độc lập ở hội thoại mới, viết caption/comment và chốt giao.
---

# Skill 05 — Kiểm Định Video (QA), Vá Flow Edit & QC Độc Lập

## 1. Soi Video Thành Phẩm (Chạy bằng `src/qa_video.py`)
Khi người dùng tải `.mp4` từ Google Flow thả vào `du-lieu/00_DROP_HERE/`:
```bash
python src/qa_video.py --latest 1     # macOS: python3
```
Script tự động xuất:
- Độ phân giải & thời lượng (`ffprobe`) — cảnh báo ngay nếu chỉ là bản xem trước `< 720p`.
- Lưới **12 khung hình (`_grid12.jpg`)** + file **âm thanh (`.mp3`)**.
- Báo cáo đoạn đứng hình / giây chết từ **`src/tempo.py`**.

## 2. Kỷ Luật Chấm Vật Lý Nghiêm (Cấm Chấm Nới Tay!)
AI bắt buộc **xem đủ 12 khung VÀ nghe trọn file `.mp3`**, đối chiếu [Sổ lỗi Flow](../04-vat-ly-va-prompt-flow/so-loi-flow.md), kiểm tra 4 chốt cứng:
1. **Sản phẩm (đối chiếu `ho_so_<MA_SP>.md`):** Đúng số lượng (0 nhân đôi), đúng màu/logo, đúng chiều đầu ra, không mọc thêm màn hình/chi tiết mặt lưng.
2. **Vật lý & Vật 1 mặt:** Không vật bay lơ lửng, không xuyên cửa/xuyên tay, đủ ngón tay/4 chân thú, **mặt ảnh/màn hình phải hướng về mắt nhân vật** (không nhìn vào mặt lưng trắng!). Lấy hộp thì kệ phải bớt đúng hộp đó; nhân vật thấy sản phẩm trước rồi mới phản ứng, mắt nhìn sản phẩm.
3. **Sạch khung hình:** Không chữ rác, không icon loa/sóng Wi-Fi.
4. **Âm thanh (`.mp3`):** Không tiếng thở/hát `choir`, không cụt đuôi cuối clip, SFX khớp hình.

> **Luật cứng:** Dính **bất kỳ 1 lỗi vật lý rõ ràng nào** → **KHÔNG ĐƯỢC CHẤM CAO**, bắt buộc báo **`LOẠI`** hoặc đề xuất **Flow Edit**!

## 3. Tiết Kiệm Credit Bằng Flow Edit
Nếu `8–10 giây` đầu đã hoàn hảo mà chỉ lỗi nhẹ `2–3 giây` cuối (VD: hướng mặt ảnh ở cảnh kết, 1 chi tiết thừa nhỏ) → ưu tiên viết **1 câu lệnh Flow Edit ngắn bằng tiếng Anh** để người dùng vá trực tiếp trên chính clip đó thay vì chạy lại từ đầu.

Nếu phải chạy lại: **giữ nguyên từng chữ các cảnh đã đạt, chỉ sửa cảnh lỗi.** Lỗi mới gặp thì thêm một dòng vào Sổ lỗi Flow.

## 4. QC Độc Lập Cho Lô Video (Không Tự Chấm Mình!)
Trước khi chạy hàng loạt `lo.csv`, **mở 1 hội thoại AI hoàn toàn mới** và dán file `PHIEU_QC_PHIEN_MOI.md` (do `viec.py mo-lo` tạo sẵn) để một AI khác phiên chấm khách quan 100%.

## 5. Bảo Toàn Dữ Liệu
- **Không tự ý xóa file video gốc** khi chưa có lệnh xác nhận của người dùng.

## 6. Caption, Comment & Chốt Giao
Viết **sau khi người dùng chốt video** (hoặc sớm hơn nếu họ yêu cầu), điền vào `lo.csv`. Video mồi là lô 0.

**Video hỏng trong lô:** khi **người dùng quyết định loại** (AI chỉ đề xuất), đánh dấu; không xoá dòng trong `lo.csv`, không viết caption giả:
```bash
python src/viec.py loai <MA_SP> <MA_VIDEO> --ly-do "<vi sao loai>"     # macOS: python3
python src/viec.py loai <MA_SP> <MA_VIDEO> --bo                       # bo danh dau neu loai nham
```
Mã đã loại không cấp lại; prompt và caption của nó vẫn tính khi chống trùng. Đánh dấu hoặc bỏ đánh dấu làm phiếu giao cũ hết hiệu lực, phải chạy lại `chot-giao`.

**Caption**
- Dưới `110` ký tự (109 đạt, 110 trượt), tính cả emoji, khoảng trắng và hashtag.
- Đúng `5` hashtag, không lặp *(không bắt buộc `#ad` hay hashtag tên sản phẩm ở caption)*.

**Comment**
- **Bắt buộc đặt `#ad` ngay ở đầu comment.**
- Mỗi link phải có `(paid link)` ngay trước. VD: `#ad Here it is: (paid link) <link affiliate>`.
- Link phải trùng đúng link người dùng đã cung cấp. Chưa có link thì báo thiếu và hỏi, không tự ghép hay đoán.

**Cả hai:** không ghi mã video, không nhắc giá/khuyến mãi, không hứa hẹn y tế.

Bước cuối trước khi đăng, máy kiểm lại toàn bộ; video không bị loại mà còn trống caption hoặc comment là `ERROR`. Phiếu giao ghi rõ mã đạt và mã loại; chỉ đăng mã đạt:
```bash
python src/viec.py chot-giao <MA_SP> --lo 1     # macOS: python3
```
