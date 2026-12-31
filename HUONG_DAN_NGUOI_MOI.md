# HƯỚNG DẪN NGƯỜI MỚI — `affiliate-video-factory` v3.1

Tài liệu này giúp người mới hiểu rõ **Repo làm được gì**, **bước nào AI tự làm**, **bước nào Người làm**, và cách đi từ **1 link Amazon → 1 video mồi đẹp → bung ra cả 1 lô video** mà không bị lỗi vật lý!

> **Lệnh theo máy:** Windows gõ `python src/...`, macOS gõ `python3 src/...`. Bình thường AI tự chạy lệnh, bạn chỉ cần nhắn tin.
>
> **Trạng thái kiểm thử:** Đã chạy kiểm tra tự động **52/52 ĐẠT** trên Windows 11 (Python 3.12 + ffmpeg 9.1 + Antigravity) và macOS. Các nút bấm trong Google Flow có thể thay đổi theo bản cập nhật web — nếu màn hình của bạn khác hướng dẫn thì tin màn hình.

**Mục lục:** [1. Repo giữ gì, thả gì](#muc-1) · [2. Chuẩn bị](#muc-2) · [3. Cài đặt](#muc-3) · [4. Quy trình 6 bước](#muc-4) · [5. Gặp lỗi thì làm gì](#muc-5) · [6. An toàn dữ liệu](#muc-6)

---

<a id="muc-1"></a>

## 1. Repo này giữ chặt cái gì & thả tự do cái gì?
- **🔒 KHÓA THÉP (Bắt buộc để video không bị hỏng/méo/tốn credit):**
  1. **Sản phẩm thật 100%:** Hồ sơ 10 mục bắt chặt lỗi nhảy biến thể màu, lệch số món và ghi rõ điều sản phẩm **không bao giờ làm**.
  2. **Ảnh tham chiếu 1 tấm duy nhất:** 3 cột tách nền trắng studio, **0% chữ thông số / banner / mặt mẫu**.
  3. **Vật lý sản phẩm, tình huống & kích thước:** Tối đa `5 cảnh / 13s`, mỗi cảnh từ `1.2s`, prompt nên trong `600 từ` (trên `900 từ` là lỗi), khóa kích thước bằng vật đời thường (`0 cm/mm`), Luật Vật 1 Mặt (không nhìn vào lưng ảnh/màn hình), khóa 1 góc tĩnh lúc demo, không nhắc giá/hứa hẹn y tế.
- **🎨 THẢ TỰ DO 100% (Để bạn tự do sáng tạo):**
  - **Kịch bản, Hook, phong cách kể chuyện** (hài, drama, cảm xúc, ASMR, có thoại hay không thoại, bối cảnh nào) → **HOÀN TOÀN DO BẠN QUYẾT ĐỊNH**, Repo không ép khuôn!

---

<a id="muc-2"></a>

## 2. Chuẩn bị trước khi bắt đầu
- [ ] Máy **Windows 10 (64-bit) / Windows 11** hoặc **macOS 13** trở lên *(yêu cầu của Antigravity)*.
- [ ] Tài khoản Google để đăng nhập Antigravity và Google Flow.
- [ ] **Gói Google AI Plus, Pro hoặc Ultra** nếu làm video `13 giây`. Theo [trang trợ giúp Flow](https://support.google.com/flow/answer/16352836), tài khoản không có gói chỉ làm được video 3–10 giây.
- [ ] Link sản phẩm trên Amazon.
- [ ] Link affiliate của bạn. Chưa có thì đưa sau, nhưng phải có trước khi đăng.
- [ ] **Mã sản phẩm**, dạng chữ `P` và 3 chữ số:
  - Làm một mình: tự đặt lần lượt `P001`, `P002`…
  - Làm trong nhóm có bảng mã chung: **lấy mã từ bảng đó, không tự đặt**, để khỏi trùng với người khác.

---

<a id="muc-3"></a>

## 3. Cài đặt từng bước
Chỉ làm một lần. Làm theo đúng máy của bạn.

**Terminal là gì?** Là cửa sổ để gõ lệnh. Dán từng dòng lệnh vào, bấm **Enter**, chờ chạy xong rồi mới dán dòng tiếp.

### 3A. Windows
1. **Mở Terminal:** bấm nút **Start**, gõ `Terminal` rồi mở ứng dụng Terminal. Không thấy thì gõ `PowerShell` và mở Windows PowerShell.
2. **Cài Python:** vào [python.org/downloads](https://www.python.org/downloads/), tải **Python install manager**, bấm đúp vào file vừa tải và chọn **Install**. Mở Terminal mới, gõ:
   ```powershell
   python --version
   ```
   Lần đầu máy có thể tự tải Python, chờ một chút. Hiện `Python 3.9` hoặc số lớn hơn là được.
3. **Cài ffmpeg:** trong Terminal, gõ:
   ```powershell
   winget install --id Gyan.FFmpeg -e
   ```
   Nếu máy hỏi có đồng ý điều khoản không, đọc rồi trả lời. Xong thì **đóng Terminal, mở lại**, gõ `ffmpeg -version`. Hiện dòng bắt đầu bằng `ffmpeg version` là được.
   *Máy báo không có `winget`: cài hoặc cập nhật **App Installer** từ Microsoft Store.*

### 3B. macOS
1. **Mở Terminal:** bấm biểu tượng kính lúp trên thanh menu, gõ `Terminal`, rồi mở ứng dụng Terminal.
2. **Cài Python:** gõ `python3 --version`. Hiện `Python 3.9` hoặc số lớn hơn thì bỏ qua bước này. Nếu chưa có, vào [python.org/downloads](https://www.python.org/downloads/), tải bản cho macOS, mở file `.pkg` và bấm theo các bước. Cài xong, mở thư mục Python trong Applications, bấm đúp **Install Certificates.command**. Mở Terminal mới rồi kiểm lại.
3. **Cài ffmpeg** bằng Homebrew:
   - Gõ `brew --version`. Nếu máy báo `command not found` thì cài Homebrew bằng lệnh trên trang chính thức [brew.sh](https://brew.sh/):
     ```bash
     /bin/bash -c "$(curl -fsSL https://raw.githubusercontent.com/Homebrew/install/HEAD/install.sh)"
     ```
     Máy sẽ hỏi mật khẩu đăng nhập Mac; khi gõ không hiện chữ nào là bình thường. Cài xong, **chạy các lệnh máy in dưới dòng `Next steps`**. Homebrew hiện hỗ trợ macOS 15 trở lên; máy cũ hơn thì xem [trang tải của ffmpeg](https://ffmpeg.org/download.html).
   - Cài ffmpeg:
     ```bash
     brew install ffmpeg
     ```
     Gõ `ffmpeg -version`. Hiện dòng bắt đầu bằng `ffmpeg version` là được.

### 3C. Tải repo về máy (cả hai máy)
1. Mở [trang repo trên GitHub](https://github.com/dhn0907/affiliate-video-factory).
2. Bấm **Code** (phía trên danh sách file) → **Download ZIP**.
3. Giải nén. Windows: bấm chuột phải vào file, chọn **Extract All…**. macOS: bấm đúp vào file.
4. Tìm **thư mục gốc**: là thư mục nhìn vào thấy ngay `AGENTS.md`, `src` và `du-lieu`. Giải nén xong có thể có hai thư mục `affiliate-video-factory-main` lồng nhau; hãy lấy thư mục bên trong.

*Đã biết dùng Git thì chạy:* `git clone https://github.com/dhn0907/affiliate-video-factory.git`

### 3D. Mở bằng Antigravity
1. Tải bản cho máy bạn ở [antigravity.google/download](https://antigravity.google/download), cài đặt rồi đăng nhập bằng tài khoản Google.
2. Bấm **New Project** (hình thư mục có dấu cộng, ở cột bên trái) → **Add Folder** → chọn đúng **thư mục gốc** ở bước 3C → **Create**.
3. Nếu được hỏi chế độ, chọn **Local mode**. Đừng chọn *New worktree mode*: chế độ đó làm trên một bản sao Git, không có dữ liệu trong `du-lieu/`.

*(Nguồn: [Antigravity — Getting started](https://antigravity.google/docs/getting-started/).)*

### 3E. Kiểm tra lần cuối
Nhắn cho AI trong Antigravity: *"Chạy lệnh kiểm tra cài đặt cai-dat giúp mình"*.

Muốn tự chạy: mở Terminal, gõ `cd` và một dấu cách, dán đường dẫn thư mục gốc trong ngoặc kép rồi bấm Enter. macOS có thể kéo thư mục thả vào cửa sổ Terminal thay cho dán. Sau đó gõ:
```bash
python src/viec.py cai-dat      # Windows
python3 src/viec.py cai-dat     # macOS
```
Kết quả đúng trông gần như sau (đường dẫn mỗi máy mỗi khác):
```text
  [OK]   python   -> ... (3.15.3)
  [OK]   ffmpeg   -> ...
  [OK]   ffprobe  -> ...
  [THIEU] yt-dlp  -> Chua tim thay (tuy chon, can khi tai clip mau)
  [TUY CHON] numpy -> Chay '... -m pip install numpy' neu muon bat giay chet bang tempo.py

San sang! Buoc tiep theo: ...
```
**Bắt buộc** có `[OK]` ở `python`, `ffmpeg` và `ffprobe`. `yt-dlp`, `rea-video` và `numpy` là công cụ bổ trợ (thiếu vẫn chạy trọn quy trình được). Dòng `San sang!` luôn hiện, nên hãy nhìn ba dòng `[OK]`.

**Công cụ bổ trợ nâng cao (tùy chọn — khi muốn tải & mổ sâu clip viral mẫu):**
- Cài `yt-dlp` (tải clip mẫu từ link TikTok/Reels/Shorts): `pip install -U yt-dlp`
- Cài `rea-video` (mổ sâu từng mốc cắt cảnh, góc máy & nhịp dựng của clip mẫu từ [JuneYaooo/rea-video](https://github.com/JuneYaooo/rea-video)): sau khi cài, chạy chế độ nhanh (~23 giây) bằng lệnh:
  ```bash
  rea-video --lang en decompose <file_clip.mp4> --no-stems --no-packaging --no-ocr --no-asr --no-speakers
  ```

---

<a id="muc-4"></a>

## 4. Quy Trình 6 Bước (Phân Vai Rõ AI vs. Người)

### Bước 1 — Lập Hồ Sơ 10 Mục & Ảnh Tham Chiếu
- **👤 Bạn làm:** Nhắn cho AI: *"Làm video affiliate cho sản phẩm này, mã P001: `<link Amazon>`, link affiliate: `<link của bạn>`"*. Thay `P001` bằng mã của bạn (xem [Mục 2](#muc-2)); chưa có link affiliate thì đưa sau cũng được.
- **🤖 AI tự làm:** Chạy `python src/viec.py tao-sp`, đọc trực tiếp trang Amazon điền đủ **Hồ sơ 10 mục** (`ho_so_P001.md`) và tạo **1 tấm ảnh tham chiếu 3 cột nền trắng** (`P001_ai-ref.jpg`).
- **🚦 CỔNG DUYỆT 1A (Bạn duyệt):** Xem nhanh hồ sơ & ảnh xem có đúng 100% hàng thật chưa rồi nhắn **"duyệt"**. AI chỉ chạy `viec.py duyet-1a P001` sau khi bạn nhắn duyệt. Nếu ảnh hoặc hồ sơ đổi sau đó, AI phải hỏi bạn duyệt lại.

### Bước 2 — Pha Mồi: Chạy Thử ĐÚNG 1 Video (`Pilot`)
- **👤 Bạn làm:** Nói ý tưởng kịch bản bạn thích *(hoặc nhờ AI gợi ý vài hướng mở để chọn)*.
- **🤖 AI tự làm:** Chạy `python src/viec.py mo-moi P001` → viết **1 Prompt tiếng Anh chuẩn vật lý** → tự kiểm bằng `python src/lint_prompt.py` đạt **`0 ERROR`**.
- **👤 Bạn làm:** Chạy prompt đó trên Google Flow:
  1. Mở [Google Flow](https://labs.google/flow), mở một dự án hoặc tạo dự án mới. Dùng ô nhập prompt thường, không bật **Agent**.
  2. Bấm **tên model** trong ô prompt → **Video** → **Ingredients**.
  3. Chọn: model **Omni 1.2 Flash** (trang trợ giúp ghi là *Omni Flash 1.2*), tỉ lệ **9:16**, thời lượng **13 giây**, số bản tạo **x1**, độ phân giải **360p** cho bản nháp.
  4. Đính **đúng 1 ảnh tham chiếu** `P001_ai-ref.jpg`: kéo ảnh từ máy vào Flow. Không đính thêm ảnh khác.
  5. Mở file prompt AI đưa. Dòng đầu là mã video (`P001-V0001`): **không dán dòng này**, chỉ dán phần bên dưới.
  6. **Xem số credit hiện trên màn hình**, đồng ý thì mới bấm **Generate**.
  7. Video xong: rê chuột lên video → **More** → **Download**, rồi chép file `.mp4` vào `du-lieu/00_DROP_HERE/`.

  | Omni 1.2 Flash, 13 giây, x1 | Credit thấy ngày 29/12/2026 |
  |---|---|
  | 360p | 16 |
  | 720p | 48 |

  Giá có thể đổi, **luôn tin con số trên màn hình**.

  **Mẹo đỡ tốn credit:** chạy nháp `360p` để xem kịch bản và chuyển động; ưng rồi mới chạy `720p`. Lưu ý: chạy lại là tạo video mới, **có thể khác bản nháp** dù prompt giữ nguyên, nên vẫn phải soi lại bản 720p. Khi soi bản 360p, máy báo `CANH BAO: BAN XEM TRUOC (<720p)` là đúng.

  *(Nguồn: [Tạo video trong Flow](https://support.google.com/flow/answer/16353334) · [Model và tính năng](https://support.google.com/flow/answer/16352836) · [Tải video](https://support.google.com/flow/answer/16935308). Bảng credit là số đã thấy trên màn hình, không lấy từ trang trợ giúp.)*

### Bước 3 — Soi Video (QA) & Chốt Mẫu Pilot
- **🤖 AI tự làm:** Chạy `python src/qa_video.py --latest 1` → tự xuất **12 khung hình + file `.mp3` + đo đoạn đứng hình (`tempo.py`)** → soi nghiêm vật lý & sản phẩm. Nếu chỉ lỗi nhẹ 2 giây cuối, AI viết **1 câu Flow Edit ngắn** để bạn vá tiết kiệm credit.
- **🚦 CỔNG DUYỆT 2 (Bạn chốt mẫu):** Khi 1 video mồi đã đẹp, đúng sản phẩm & đúng vật lý → bạn xác nhận để AI chạy:
  ```bash
  python src/viec.py chot-mau P001 --clip P001-V0001 --video "<file .mp4>" --ghi-chu "<Cac khoa vat ly da thang>"
  ```

### Bước 4 — Pha Bung Lô: Nhân Bản Ra 1 Lô `N` Video (`lo.csv`)
Khi đã có 1 video mồi chuẩn làm gốc, bạn không cần dò lại vật lý nữa — bung luôn 1 lô `10–20` video:
- **🤖 AI tự làm:**
  1. Chạy `python src/viec.py mo-lo P001 --so-luong 10` → tạo `lo.csv` và `PHIEU_QC_PHIEN_MOI.md`.
  2. Kế thừa **100% khóa sản phẩm & vật lý đã thắng từ clip mồi**, viết `10` ý tưởng/bối cảnh khác nhau vào `lo.csv`.
  3. Chạy `python src/viec.py kiem-lo P001 --lo 1` → máy kiểm **100% dòng** (`0 ERROR` + chống trùng mã, prompt, caption với cả các lô trước) rồi xuất `giao.json`.
- **👤 Bạn làm (QC Độc Lập):** Mở **1 hội thoại AI mới hoàn toàn**, dán nội dung file `PHIEU_QC_PHIEN_MOI.md` để 1 AI khác phiên chấm kiểm tra lô trước khi bạn mang đi chạy hàng loạt!

### Bước 5 — Caption, Comment & Chốt Giao
- **👤 Bạn làm:** Chọn video đạt, nói rõ video nào loại và vì sao; đưa link affiliate nếu chưa đưa.
- **🤖 AI tự làm:** Đánh dấu video bạn loại (không cần viết caption cho video đó; loại nhầm thì thêm `--bo` thay cho `--ly-do`):
  ```bash
  python src/viec.py loai P001 P001-V0003 --ly-do "Hộp bị méo"
  ```
- **🤖 AI tự làm:** Viết caption (dưới `110` ký tự, đúng `5` hashtag, không cần `#ad` hay hashtag tên sản phẩm) và comment (**bắt buộc đặt `#ad` ngay đầu comment** và `(paid link)` ngay trước link), rồi chạy bước kiểm cuối:
  ```bash
  python src/viec.py chot-giao P001 --lo 1
  ```
  Còn trống caption/comment, sai link hay nhắc giá thì máy chặn. Video mồi là lô 0: `--lo 0`.

### Bước 6 — Vòng Học Số Liệu 48 Giờ *(Tùy chọn)*
- **👤 Bạn làm:** Sau khi đăng 48h, chụp ảnh chỉ số thật (View, giữ chân 3s, Thời gian xem TB, Comment, Click link, Đơn Amazon) gửi vào chat.
- **🤖 AI tự làm:** Ghi vào `so_lieu_48h.tsv` bằng `viec.py ghi-so-lieu` và rút 1–2 dòng kinh nghiệm thật cho lô kế tiếp.

---

<a id="muc-5"></a>

## 5. Gặp lỗi này thì làm gì
Máy in chữ không dấu. Tìm câu giống nhất trong bảng. Không rõ thì chép nguyên câu lỗi gửi cho AI.

### Lỗi cài đặt
| Máy báo | Làm gì |
|---|---|
| macOS: `command not found: python` | Gõ `python3` thay cho `python`. |
| Windows: không tìm thấy lệnh `python`, hoặc tự mở Microsoft Store | Làm lại bước 2 mục 3A. Vẫn lỗi: bấm Start, mở **Manage app execution aliases**, bật các dòng **Python (default)**, rồi mở Terminal mới. |
| `[THIEU] ffmpeg` hoặc `[THIEU] ffprobe`<br>`Khong tim thay ffmpeg/ffprobe`<br>`Khong tim thay ffprobe`<br>`Can ffprobe de kiem anh tham chieu` | Cài ffmpeg theo mục 3A hoặc 3B (có sẵn ffprobe). Cài rồi vẫn báo thiếu: đóng hẳn Terminal và Antigravity, mở lại. |
| `TEMPO: (bo qua — chua co numpy; ...)` | Không bắt buộc, các bước khác vẫn chạy. Muốn đo đoạn đứng hình thì chạy đúng lệnh `pip install numpy` mà máy in trong câu đó. |

### Lỗi khi làm sản phẩm và video mồi
| Máy báo | Làm gì |
|---|---|
| `Ma san pham '...' sai dang` | Mã phải là chữ `P` và đúng 3 chữ số, như `P001`. |
| `Chua duyet Cong 1A` | Xem hồ sơ và ảnh tham chiếu. Đúng hàng thật thì nhắn AI **"duyệt"**. |
| `Ho so con ... cho chua dien` | Máy liệt kê các chỗ còn trống. Nhờ AI điền từ trang Amazon thật; mục không áp dụng thì ghi "Không có". |
| `Ho so da doi sau khi duyet`<br>`Anh tham chieu da doi sau khi duyet` | Xem lại bản mới. Đúng thì nhắn AI **"duyệt"** lần nữa. |
| `Chua duoc bung lo: can 1 video moi dat chuan vat ly truoc` | Làm xong video mồi và nhắn AI **"chốt"** trước khi làm cả lô. |

### Lỗi khi làm lô
| Máy báo | Làm gì |
|---|---|
| `MA-THIEU` … `Lo thieu ma: ...` | Có dòng bị xoá khỏi `lo.csv`. Nhờ AI thêm lại đúng mã, đúng thứ tự. Video hỏng thì nhờ AI đánh dấu **loại**, không xoá dòng. |
| `COMMENT-LINK` … `khong trung link nguoi dung da cung cap` | Link trong comment khác link bạn đưa. Link cũ đúng: nhờ AI sửa comment. Bạn đổi link: gửi link mới cho AI lưu bằng `cap-nhat-sp`. |
| `CAPTION-DAI` … `(phai duoi 110, ...)` | Nhờ AI rút ngắn còn tối đa 109 ký tự, tính cả emoji, khoảng trắng và hashtag. |
| `CAPTION-TAG` … `(phai dung 5)` | Caption phải có đúng 5 hashtag, không lặp. |
| `COMMENT-AD` … `dat '#ad' ngay o dau comment` | Đặt `#ad` lên ngay đầu dòng comment (VD: `#ad Here it is: (paid link) <link>`). |

### AI báo không đọc hoặc không ghi được `du-lieu/`
Thư mục này nằm trong `.gitignore`, và một số cài đặt của Antigravity chặn AI đụng vào file như vậy. Thử lần lượt:
1. Kiểm tra đã mở đúng thư mục gốc và chọn **Local mode** (mục 3D).
2. Dùng **Antigravity IDE**: vào Settings xem **Strict mode**. [Tài liệu Antigravity](https://antigravity.google/docs/settings/) ghi: khi bật Strict mode, AI tuân theo `.gitignore` và không truy cập được file trong đó. Tắt Strict mode sẽ bỏ phần chặn này, nhưng cũng bỏ luôn các lớp bảo vệ khác của nó. Chỉ tắt nếu bạn hiểu điều đó.
3. Dùng **Antigravity App**: [tài liệu quyền truy cập](https://antigravity.google/docs/permissions/) ghi mức mặc định **Request Review** cho AI đọc và ghi trong thư mục dự án. Tài liệu không nói rõ file trong `.gitignore` có bị chặn ở bản App hay không: **chưa xác nhận được**.
4. Vẫn không được: tự chạy lệnh trong Terminal, rồi dán kết quả cho AI.

> **Tuyệt đối không xoá `du-lieu/` khỏi `.gitignore`.** Repo này công khai. Bỏ dòng đó ra thì link affiliate, ảnh và video của bạn có thể bị đẩy lên mạng.

---

<a id="muc-6"></a>

## 6. Lưu ý an toàn dữ liệu
- Thư mục `du-lieu/` (chứa sản phẩm, link affiliate, ảnh và video của riêng bạn) đã được chặn trong `.gitignore` — **không tự đẩy thư mục `du-lieu/` lên GitHub công khai**.
- Chỉ cần xuất Caption & Comment gắn link Affiliate sau khi bạn đã chốt video. Công bố `#ad` và `(paid link)` là bắt buộc.
