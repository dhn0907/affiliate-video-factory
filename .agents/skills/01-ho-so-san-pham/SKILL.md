---
name: 01-ho-so-san-pham
description: Lập Hồ sơ Sự thật Sản phẩm 10 mục có nguồn từ trang Amazon thật, chống lỗi nhảy biến thể màu, lệch số món và khóa chặt kích thước/vật lý trước khi làm ảnh và video.
---

# Skill 01 — Hồ Sơ Sự Thật Sản Phẩm (10 Mục Có Nguồn)

## Khi nào dùng
Chạy đầu tiên ngay khi người dùng gửi 1 link Amazon mới.

## Các bước bắt buộc
1. Khởi tạo thư mục sản phẩm sạch bằng lệnh:
   ```bash
   python src/viec.py tao-sp PRD0001 <ASIN> "<Ten san pham>"
   ```
2. Mở trực tiếp trang Amazon thật, đọc toàn bộ thông tin gốc (tiêu đề, mục `About this item`, bảng thông số kỹ thuật, mục `What's in the box`, và đánh giá thật) + chụp 1 ảnh đầu trang để xác minh đúng màu sắc đang chọn.
3. **Kiểm tra 3 bẫy thực tế trên Amazon:**
   - Trang có tự nhảy sang **màu/biến thể khác** không?
   - Ảnh sản phẩm có bị **lẫn ảnh của biến thể khác** không?
   - Số lượng phụ kiện trên tiêu đề có **khớp với ảnh & mô tả hộp** không?
4. Điền đầy đủ **10 mục** trong file `du-lieu/san-pham/<PRD>/ho_so_<PRD>.md`:
   - Đặc biệt chú trọng **Mục 4 (Khóa kích thước bằng vật đời thường — 0 `cm/mm`)**, **Mục 5 (Hướng quay & Vật 1 mặt)**, **Mục 7 (Điều sản phẩm KHÔNG BAO GIỜ làm)** và **Mục 9 (Bẫy vật lý AI dự đoán)**.
5. **Trung thực tuyệt đối:** Không đoán link Affiliate, không bịa tính năng không có trên trang sản phẩm, không ghi giá bán/khuyến mãi vào nội dung video.
