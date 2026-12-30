---
name: 02-anh-tham-chieu
description: Tạo đúng 1 tấm ảnh tham chiếu duy nhất (16:9, 3 cột tách nền trắng studio, 0% chữ thông số, 0% banner, 0% mặt người mẫu) để Google Flow nhận diện chuẩn 100% sản phẩm thật.
---

# Skill 02 — Ảnh Tham Chiếu Sản Phẩm Chuẩn Studio (Cổng Duyệt 1A)

## Luật cứng không ngoại lệ
- **Chỉ ĐÚNG 1 TẤM ẢNH DUY NHẤT (`16:9`, nền trắng tinh)** lưu tại `du-lieu/san-pham/<MA_SP>/00_goc/<MA_SP>_ai-ref.jpg`.
- **CẤM TUYỆT ĐỐI trên ảnh tham chiếu:**
  - `0%` chữ thông số kỹ thuật, `0%` bảng thông tin, `0%` mũi tên kích thước, `0%` giá tiền/banner quảng cáo của Amazon.
  - `0%` mặt người mẫu in sẵn trên màn hình hoặc trên ảnh mẫu (tránh AI copy nhầm mặt mẫu sang video!).
  - **Nếu sản phẩm có màn hình:** để màn hình **trống 100%**.
  - **Nếu clip chỉ quay mặt trước:** bỏ ảnh mặt lưng có cổng cắm/công tắc để AI không gắn nhầm ra mặt trước.

## Bố cục 3 cột chuẩn Studio (khuyên dùng AI Image Generator tách nền trắng)
1. **Cột Trái (50%):** 4 góc sản phẩm tách nền trắng tinh *(góc 3/4, chính diện bật hoạt động, góc hông/chi tiết, phụ kiện rời)*.
2. **Cột Giữa (25%):** 2 góc vỏ hộp bán lẻ nguyên seal trên nền trắng *(chỉ dùng cho cảnh mở hộp/siêu thị)*.
3. **Cột Phải (25%):** 2 ảnh bối cảnh đời thật gọn sạch *(1 ảnh đặt cạnh vật quen thuộc để khóa kích thước + 1 ảnh bàn tay người lớn thao tác thật)*.

*(Phương án dự phòng khi không có công cụ vẽ ảnh AI: lọc bỏ sạch mọi ảnh có chữ/banner của Amazon, giữ 2–4 ảnh sản phẩm thuần túy rồi chạy `python src/ghep_anh.py <thu-muc-anh-goc> <file-dau-ra>` — macOS dùng `python3`.)*

## Dừng tại Cổng Duyệt 1A
Trình người dùng kiểm tra **Hồ sơ 10 mục + Ảnh tham chiếu 1 tấm** đối chiếu hàng thật. Chỉ đi tiếp sau khi người dùng xác nhận đạt!

**Chỉ sau khi người dùng nói duyệt**, AI mới chạy (Windows `python`, macOS `python3`):
```bash
python src/viec.py duyet-1a <MA_SP>
```
- AI không tự chạy lệnh này, không coi im lặng hay một câu hỏi là lời duyệt.
- Máy từ chối nếu thiếu ảnh tham chiếu, có hơn 1 ảnh, hoặc Mục 1–9 còn ô mẫu.
- Ảnh hoặc hồ sơ (Mục 1–9) đổi sau khi duyệt thì các bước sau bị chặn: trình lại cho người dùng và chờ họ duyệt lại.
