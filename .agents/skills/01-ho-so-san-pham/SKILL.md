---
name: 01-ho-so-san-pham
description: Lập Hồ sơ Sự thật Sản phẩm 10 mục có nguồn từ trang Amazon thật, chống lỗi nhảy biến thể màu, lệch số món và khóa chặt kích thước/vật lý trước khi làm ảnh và video.
---

# Skill 01 — Hồ Sơ Sự Thật Sản Phẩm (10 Mục Có Nguồn)

## Khi nào dùng
Chạy đầu tiên ngay khi người dùng gửi 1 link Amazon mới.

> Lệnh dưới đây viết cho Windows (`python`). Trên macOS gõ `python3`.

## Các bước bắt buộc
1. **Hỏi mã sản phẩm nếu người dùng chưa đưa** (dạng `P001`). AI không tự đặt mã, không đoán số kế tiếp. Có mã rồi mới khởi tạo:
   ```bash
   python src/viec.py tao-sp P001 <ASIN> "<Ten san pham>" --link-aff "<link nguoi dung dua>" --hashtag TenSanPham
   ```
   - `--link-aff`: chỉ dùng đúng link affiliate người dùng cung cấp. Chưa có thì bỏ trống và báo còn thiếu; bổ sung sau bằng `cap-nhat-sp P001 --link-aff "<link>"`.
   - `--hashtag`: hashtag tên sản phẩm, bắt buộc có trong mọi caption. Bỏ trống thì máy suy từ tên; tên dài thì nên tự đặt cho ngắn.
   - Mã đã có thì máy từ chối tạo lại để không mất dữ liệu.
2. Mở trực tiếp trang Amazon thật, đọc toàn bộ thông tin gốc (tiêu đề, mục `About this item`, bảng thông số kỹ thuật, mục `What's in the box`, và đánh giá thật) + chụp 1 ảnh đầu trang để xác minh đúng màu sắc đang chọn.
3. **Kiểm tra 3 bẫy thực tế trên Amazon:**
   - Trang có tự nhảy sang **màu/biến thể khác** không?
   - Ảnh sản phẩm có bị **lẫn ảnh của biến thể khác** không?
   - Số lượng phụ kiện trên tiêu đề có **khớp với ảnh & mô tả hộp** không?
4. Điền đầy đủ **10 mục** trong file `du-lieu/san-pham/<MA_SP>/ho_so_<MA_SP>.md`:
   - Đặc biệt chú trọng **Mục 4 (Khóa kích thước bằng vật đời thường — 0 `cm/mm`)**, **Mục 5 (Hướng quay & Vật 1 mặt)**, **Mục 7 (Điều sản phẩm KHÔNG BAO GIỜ làm)** và **Mục 9 (Bẫy vật lý AI dự đoán)**.
5. **Không để lại ô mẫu `<...>` nào ở Mục 1–9.** Mục nào không áp dụng thì ghi rõ "Không có"; thông tin chưa tìm thấy thì hỏi người dùng. Còn ô trống, máy không cho duyệt Cổng 1A. Mục 10 điền sau video mồi.
6. **Trung thực tuyệt đối:** Không đoán link Affiliate, không bịa tính năng không có trên trang sản phẩm, không ghi giá bán/khuyến mãi vào nội dung video.
