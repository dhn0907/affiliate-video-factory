---
name: 04-vat-ly-va-prompt-flow
description: Bộ rào chắn thép về Vật lý Sản phẩm, Vật lý Tình huống, Kích thước và Quy trình 2 Pha (Chạy Mồi 1 Video Pilot -> Bung 1 Lô Video Batch lo.csv) cho Google Flow (Omni 1.2 Flash).
---

# Skill 04 — Rào Chắn Thép Vật Lý & Quy Trình 2 Pha (Mồi 1 Video → Bung Lô)

> Sáng tạo kịch bản là **100% tự do**, nhưng khi chuyển kịch bản thành Prompt tiếng Anh cho **Google Flow (`Omni 1.2 Flash`)**, **BẮT BUỘC tuân thủ tuyệt đối các rào chắn vật lý dưới đây** để tránh lỗi hình, méo sản phẩm và tốn credit!

> **Đọc [Sổ lỗi Flow](so-loi-flow.md) trước khi viết prompt**: các lỗi đã gặp thật và câu khoá để tránh.
>
> Lệnh dưới đây viết cho Windows (`python`). Trên macOS gõ `python3`.

---

## 1. 7 Rào Chắn Thép Vật Lý & Sản Phẩm (Bắt Buộc 100%)
1. **Số cảnh & Độ dài từng cảnh:**
   - Clip `13 giây` mặc định (và `15 giây`): **tối đa `5 cảnh`**, mỗi cảnh một việc.
   - **Cảnh ngắn nhất `1.2 giây`**; ngắn hơn thì Linter báo `ERROR`. Cảnh dưới 2 giây chỉ nên có một thao tác đơn giản.
2. **Độ dài Prompt:**
   - **Nên trong `600 từ`**; trên 600 từ Linter cảnh báo (`WARN`), vẫn cho chạy.
   - **Trần cứng `900 từ`**; trên 900 từ là `ERROR`.
   - Khi rút gọn, bỏ chữ thừa nhưng **giữ nguyên từng chữ các câu đã chạy đạt**.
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
   - Cảnh cuối **không để nhân vật nhìn vào ống kính** (`smiles at the camera` là `ERROR`). Tả máy quay (`locked static camera`) hoặc câu phủ định (`never looks at the camera`) thì được.
7. **Âm thanh sạch & Tuân thủ:**
   - Cấm `voiceover / narration`, cấm `choir / singing` (ghi rõ `zero voiceover, zero narration, zero choir, zero singing`).
   - Cấm nêu giá/khuyến mãi, cấm hứa hẹn y tế/chữa bệnh, ở cả prompt, caption và comment.

---

## 2. Quy Trình 2 Pha: "Mồi 1 Video Chuẩn → Bung 1 Lô Video"

### Pha A — Chạy Mồi 1 Video (`Pilot`)
1. Sau khi người dùng đã duyệt Cổng 1A (`duyet-1a`, xem Skill 02), chạy `python src/viec.py mo-moi <MA_SP>` để tạo file prompt mồi. Máy cấp mã video, VD `P001-V0001`.
2. Viết 1 Prompt chuẩn 7 rào chắn trên → chạy kiểm máy bắt buộc **`0 ERROR`**:
   ```bash
   python src/lint_prompt.py du-lieu/san-pham/<MA_SP>/01_moi_pilot/<MA_VIDEO>_pilot.txt
   ```
3. Người dùng chạy thử 1 video này trên Google Flow → thả vào `du-lieu/00_DROP_HERE/` → QA theo Skill 05.
4. Khi 1 video mồi đã **chạy đẹp, đúng sản phẩm, đúng vật lý** và **người dùng đã nói chốt** (AI không tự chốt), ghi lại các khóa vật lý vừa thắng:
   ```bash
   python src/viec.py chot-mau <MA_SP> --clip <MA_VIDEO> --video "<file .mp4 da tai ve>" --ghi-chu "<Cac khoa vat ly da thang>"
   ```
   Máy chỉ nhận đúng mã video mồi đã mở và file video đọc được. Video mồi trở thành **lô 0** (`01_moi_pilot/lo.csv`).

### Pha B — Bung 1 Lô `N` Video (`Batch lo.csv`)
1. Chạy `python src/viec.py mo-lo <MA_SP> --so-luong 10` (máy tạo sẵn `lo.csv` 5 cột, đã điền mã video nối tiếp, + `PHIEU_QC_PHIEN_MOI.md`). Không sửa, đổi chỗ hay xoá mã trong cột `ma_video`; video hỏng thì đánh dấu loại (Skill 05), không xoá dòng. Chỉ thêm `--bo-qua-pilot` khi **người dùng chủ động yêu cầu** bỏ qua video mồi.
2. Kế thừa **100% các khóa sản phẩm & vật lý đã thắng từ clip Pilot**, thỏa sức sáng tạo `N` ý tưởng/bối cảnh khác nhau vào `lo.csv` *(Caption/Comment có thể để trống lúc này và viết sau khi chốt video, theo luật ở Skill 05)*.
3. Chạy máy kiểm **100% dòng**, chống trùng mã, prompt và caption trong lô lẫn với các lô trước:
   ```bash
   python src/viec.py kiem-lo <MA_SP> --lo 1
   ```
   Đạt `0 ERROR` máy tự xuất `giao.json` (ghi rõ dòng nào còn thiếu caption/comment) → chuyển sang **mở hội thoại mới dán `PHIEU_QC_PHIEN_MOI.md`** để QC độc lập trước khi chạy hàng loạt!
