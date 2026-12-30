---
name: 06-hoc-so-lieu-48h
description: Vòng học tùy chọn từ số liệu thật sau 48 giờ đăng bài (Views, 3s hold, Avg watch, Comments, Link Clicks, Amazon Orders) để tối ưu các lô video tiếp theo.
---

# Skill 06 — Vòng Học Số Liệu Thật 48 Giờ (Tùy Chọn)

## Khi nào dùng
Sau khi đăng video khoảng 48 giờ, người dùng chụp ảnh màn hình chỉ số thật (TikTok/Facebook Insights + Amazon Associates) gửi vào chat.

## Cách ghi nhận
AI đọc số liệu từ ảnh và chạy lệnh lưu thẳng vào `du-lieu/san-pham/<MA_SP>/so_lieu_48h.tsv`:
```bash
python src/viec.py ghi-so-lieu <MA_SP> <MA_VIDEO> --views 2500 --hold3s 52.5 --avg 6.4 --comments 4 --clicks 38 --orders 2 --notes "Ghi chu ngan"     # macOS: python3
```

## Cách rút bài học thực tế (lấy ngưỡng từ chính kênh của bạn)
- Không áp cứng ngưỡng của kênh người khác — so sánh trực tiếp **các video trên chính kênh của bạn** sau 5–10 clip:
  - **Giữ chân 3 giây (`hold_3s_pct`) thấp:** Cần đổi cách mở đầu `0–2.5s` mạnh/rõ hơn.
  - **Thời gian xem TB (`avg_watch_s`) thấp:** Kiểm tra đoạn giữa có bị đứng hình/chậm nhịp không.
  - **View cao nhưng ít `link_clicks` / `amazon_orders`:** Sản phẩm chưa đủ nổi bật hoặc chưa chứng minh rõ công dụng khiến người xem muốn mua.
- Cập nhật ngắn 1–2 dòng bài học thực chiến vào **Mục 10** của `ho_so_<MA_SP>.md` để áp dụng cho lô tiếp theo!
