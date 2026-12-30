---
name: 04-vat-ly-va-prompt-flow
description: Bộ rào chắn thép về Vật lý Sản phẩm, Vật lý Tình huống, Kích thước và Quy trình 2 Pha (Chạy Mồi 1 Video Pilot -> Bung 1 Lô Video Batch lo.csv) cho Google Flow (Omni 1.2 Flash).
---

# Skill 04 — Rào Chắn Thép Vật Lý & Quy Trình 2 Pha (Mồi 1 Video → Bung Lô)

> Sáng tạo kịch bản là **100% tự do**, nhưng khi chuyển kịch bản thành Prompt tiếng Anh cho **Google Flow (`Omni 1.2 Flash`)**, **BẮT BUỘC tuân thủ tuyệt đối các rào chắn vật lý dưới đây** để tránh lỗi hình, méo sản phẩm và tốn credit!

---

## 1. 7 Rào Chắn Thép Vật Lý & Sản Phẩm (Bắt Buộc 100%)
1. **Số cảnh & Độ dài từng cảnh:**
   - Clip `13 giây` mặc định: tối đa **`2–4 cảnh`** *(clip `15 giây`: tối đa `5 cảnh`)*.
   - **CẤM TUYỆT ĐỐI cảnh ngắn hơn `2.0 giây`** (cảnh `0.8s–1.5s` làm AI dính tay, biến hình vật thể và trộn cảnh!).
2. **Độ dài Prompt:**
   - **Trần cứng bắt buộc:** `≤ 600 từ` *(vượt 600 từ Linter đánh trượt `ERROR` ngay!)*.
   - **Điểm ngọt thực chiến:** **`250–450 từ`** để AI không bị quá tải trí nhớ ở giây cuối.
3. **Khóa Kích Thước Đời Thường (`Scale Lock`):**
   - Quy đổi kích thước sản phẩm sang vật quen thuộc (*cỡ hộp khăn giấy mini, nằm gọn lòng bàn tay...*).
   - **CẤM ghi `cm/mm` và CẤM ghi số đo viết bằng chữ** (`twelve centimeters`, `six inches`) để AI không in số đo lên khung hình.
4. **Luật Vật 1 Mặt (`One-Sided Object Lock`):**
   - Với mọi vật chỉ có 1 mặt hiển thị (*ảnh in, khung ảnh, màn hình, điện thoại*): **mặt hiển thị PHẢI quay vào mắt nhân vật khi nhân vật đang nhìn nó**!
   - Nếu camera đặt trước mặt nhân vật → tả rõ **mặt lưng quay ra ngoài**, hoặc đổi sang **góc qua vai (`Over-the-Shoulder`) / góc nhìn chéo bên vai** để nhân vật không bị nhìn chằm chằm vào mặt lưng trắng!
5. **Khóa 1 Góc Máy Tĩnh Khi Demo Sản Phẩm (`Locked Angle`):**
   - Suốt đoạn sản phẩm hoạt động trên bàn/tường, giữ **1 góc máy cố định** (`fixed, locked front-on shot`) để thân máy, logo và chiều đầu ra sản phẩm đứng vững, không bị nhân bản hay méo hình.
   - Tránh in/hiển thị **2 khuôn mặt người nhỏ** bên trong màn hình/ảnh in xuyên qua nhiều cảnh (rất dễ méo mặt); ưu tiên chủ thể rõ nét (phong cảnh, thú cưng, vật thể đơn giản).
6. **Sạch khung hình & Vật lý thật:**
   - Bắt buộc có: `9:16`, thời lượng (`13 seconds` / `15 seconds`), `the uploaded product image`, `deep focus` / `sharply in focus`, `no on-screen text or watermarks, zero icons, zero symbols, zero signal waves, zero graphics, zero captions or subtitles`.
   - Cấm hành động phi vật lý (`levitating`, `floating in mid-air`, `morphing`, ném vật bay qua đám đông, nhồi mở+đóng cửa ngược trong 1 cú POV).
   - Cấm các từ gây giả TVC/lỗi hình: `cinematic`, `studio lighting`, `commercial`, `flagship`, `bokeh`, `blur`, `shallow depth of field`, `optical bloom`, `push-in`, `dolly`, `dissolve`, `crossfade`, `cartoon`, `sticker`.
   - Cảnh cuối không nhắc chữ `camera / lens` để nhân vật không nhìn chằm chằm ống kính.
7. **Âm thanh sạch & Tuân thủ:**
   - Cấm `voiceover / narration`, cấm `choir / singing` (ghi rõ `zero voiceover, zero narration, zero choir, zero singing`).
   - Cấm nêu giá/khuyến mãi, cấm hứa hẹn y tế/chữa bệnh.

---

## 2. Quy Trình 2 Pha: "Mồi 1 Video Chuẩn → Bung 1 Lô Video"

### Pha A — Chạy Mồi 1 Video (`Pilot`)
1. Chạy `python src/viec.py mo-moi <PRD>` tạo file prompt mồi đầu tiên.
2. Viết 1 Prompt chuẩn 7 rào chắn trên → chạy kiểm máy bắt buộc **`0 ERROR`**:
   ```bash
   python src/lint_prompt.py du-lieu/san-pham/<PRD>/01_moi_pilot/<CLIP>_pilot_13s.txt
   ```
3. Người dùng chạy thử 1 video này trên Google Flow → thả vào `du-lieu/00_DROP_HERE/` → QA theo Skill 05.
4. Khi 1 video mồi đã **chạy đẹp, đúng sản phẩm, đúng vật lý**, ghi lại các khóa vật lý vừa thắng và chốt mẫu:
   ```bash
   python src/viec.py chot-mau <PRD> --clip <PRD>-001 --ghi-chu "<Cac khoa vat ly da thang>"
   ```

### Pha B — Bung 1 Lô `N` Video (`Batch lo.csv`)
1. Chạy `python src/viec.py mo-lo <PRD> --so-luong 10` (máy tạo sẵn `lo.csv` 5 cột + `PHIEU_QC_PHIEN_MOI.md`).
2. Kế thừa **100% các khóa sản phẩm & vật lý đã thắng từ clip Pilot**, thỏa sức sáng tạo `N` ý tưởng/bối cảnh khác nhau vào `lo.csv` *(chỉ tạo Caption/Comment cho các dòng đạt, hoặc bổ sung sau khi chốt video tùy nhu cầu người dùng)*.
3. Chạy máy kiểm **100% dòng + chống trùng mã & caption**:
   ```bash
   python src/viec.py kiem-lo <PRD> --lo 1
   ```
   Đạt `0 ERROR` máy tự xuất `giao.json` → chuyển sang **mở hội thoại mới dán `PHIEU_QC_PHIEN_MOI.md`** để QC độc lập trước khi chạy hàng loạt!
