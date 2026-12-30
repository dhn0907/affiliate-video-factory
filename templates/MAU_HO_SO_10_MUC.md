# HỒ SƠ SỰ THẬT SẢN PHẨM (10 MỤC CÓ NGUỒN) — `{{MA_SP}}`

- **Tên sản phẩm:** {{TEN_SP}}
- **ASIN:** `{{ASIN}}` · **Link Amazon gốc:** https://www.amazon.com/dp/{{ASIN}}
- **Ngày đọc & xác minh trang Amazon:** {{NGAY}}
- **Link Affiliate:** lưu trong `trang_thai.json` bằng lệnh `cap-nhat-sp --link-aff` (người dùng cung cấp — AI không tự ghép, không đoán tag)

> Điền hết mọi ô `<...>` ở Mục 1–9 rồi mới trình duyệt Cổng 1A; mục không áp dụng thì ghi "Không có". Mục 10 điền sau video mồi.

---

## 1. Biến Thể & Màu Sắc Đang Chạy *(Chống lỗi Amazon tự nhảy màu)*
- **Tên biến thể chính xác đang chọn:** `<Màu sắc / Dung tích / Phiên bản>`
- **Cảnh báo khác biệt với biến thể khác (nếu có):** `<Ghi rõ để không nhầm ảnh của màu/bản khác>`

## 2. Số Món Trong Bộ & Phụ Kiện Đi Kèm *(Chống mâu thuẫn mô tả)*
- **Danh sách đầy đủ trong hộp (đối chiếu cả tiêu đề + ảnh + mục What's in the box):** `<Thân máy, dây nguồn, remote, hộp mực/giấy...>`

## 3. Ngoại Hình, Chất Liệu & Vị Trí Logo Thật
- **Hình dáng & chất liệu bề mặt:** `<Nhựa nhám / kim loại mờ / vải / kính...>`
- **Vị trí logo, nút bấm, đèn báo:** `<Logo nằm góc nào, màu gì, có hay KHÔNG có màn hình>`
- **Vỏ hộp bán lẻ nguyên seal:** `<Màu hộp, chữ chính, bố cục mặt hộp>`

## 4. Thông Số & Khóa Kích Thước Bằng Vật Đời Thường (`Scale Lock`)
- **Thông số thật trên Amazon (chỉ để tra cứu — CẤM ghi `cm/mm` hay số đo viết bằng chữ vào Prompt):** `<Rộng × Sâu × Cao>`
- **Câu khóa kích thước bằng vật đời thường (dùng trực tiếp cho Prompt):**
  - *Tiếng Việt:* `<VD: Nhỏ gọn cỡ hộp khăn giấy mini / Nằm gọn trong lòng bàn tay người lớn>`
  - *Tiếng Anh:* `<compact size of a small tissue box / fits snugly in an adult palm>`

## 5. Hướng Quay, Mặt Ăn Tiền & Chi Tiết Mặt Sau Cần Giấu (`Orientation Lock`)
- **Mặt ăn tiền (hướng về góc quay chính):** `<Mặt trước / góc 3/4 trên...>`
- **Chi tiết mặt sau / hông cần giấu (nếu có):** `<Cổng nguồn, dây điện, tem thông số...>`
- **Sản phẩm có mặt hiển thị 1 chiều không (màn hình / ảnh in / khung)?** `<Có / Không — nếu Có bắt buộc áp Luật Vật 1 Mặt>`

## 6. Cơ Chế Hoạt Động & Trạng Thái Vật Lý Thật
- **Trạng thái TẮT / Chưa dùng:** `<...>`
- **Thao tác kích hoạt thật:** `<Bấm nút / kết nối không dây / kéo trượt...>`
- **Trạng thái BẬT / Kết quả vật lý thật:** `<...>`

## 7. Những Điều Sản Phẩm KHÔNG BAO GIỜ Làm Ngoài Đời Thật *(Chặn AI bịa)*
- `<VD: Không có màn hình trên nóc · Không phun khói giả · Không lem nước · Đầu ra đi theo hướng X chứ không phải hướng Y>`

## 8. Nỗi Đau & Đánh Giá Thật Của Khách Mua (Kèm Nguồn)
- **Điểm khách khen nhất (Reviews Amazon):** `<...>`
- **Điểm khách nghi ngờ / cần thấy chứng minh bằng mắt:** `<...>`

## 9. Bẫy Vật Lý AI Dự Đoán Trên Sản Phẩm Này
1. `<Bẫy 1 + câu khóa khẳng định trong Prompt>`
2. `<Bẫy 2 + câu khóa khẳng định trong Prompt>`

## 10. Nhật Ký Khóa Vật Lý Sau Video Mồi (Pilot) & Số Liệu 48h
- **Clip Pilot đã chốt mẫu:** `<Chưa có>`
- **Các khóa vật lý đã chứng minh chạy mượt (kế thừa sang toàn bộ Lô Batch):** `<...>`
