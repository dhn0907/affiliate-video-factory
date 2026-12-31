# Sổ Lỗi Google Flow (dùng chung cho mọi sản phẩm)

Đọc **trước khi viết prompt** và **trước khi soi video**. Các lỗi dưới đây đều đã gặp thật; cột nguyên nhân phần lớn là phỏng đoán vì mỗi lần sửa thường đổi nhiều thứ cùng lúc. Câu khoá là mẫu: thay chỗ trong `[ngoặc vuông]` cho đúng sản phẩm và cảnh của bạn.

## 1. Ba luật bắt buộc
1. **Lấy vật nào thì chỗ đó phải trống.** Tả đủ ba ý: trước có mấy hộp, hộp trong tay là chính hộp đó, sau còn mấy hộp và chỗ trống ở đâu cho tới hết cảnh.
2. **Thấy sản phẩm trước, phản ứng sau.** Người xem phải thấy sản phẩm trước hoặc cùng lúc với nhân vật; lúc phản ứng, mắt nhân vật nhìn vào sản phẩm.
3. **Câu đã chạy đạt thì giữ nguyên từng chữ.** Chỉ sửa cảnh bị lỗi. Trước khi chạy lại, so từng dòng với bản đạt gần nhất và giải thích được mọi chữ đã đổi hoặc bỏ. Ngoại lệ: câu cũ tả sai vật lý hoặc sai sản phẩm thì vẫn phải sửa.

## 2. Hộp, kệ, đồ vật
| Lỗi | Nguyên nhân | Câu khoá |
|---|---|---|
| Lấy hộp rồi mà kệ vẫn đầy | Không tả kệ sau khi lấy | `A single row of only three boxes: left, middle, right. She takes the middle box. The box in her arms is that same middle box. The shelf now holds only two boxes, left and right, with a wide empty space between them until the cut.` |
| Hộp phía sau tan mất hoặc tự sinh thêm | Kệ nhiều lớp, quá nhiều hộp | `one single row, with the plain shelf back visible between the boxes` (tối đa 3–4 hộp) |
| Hộp sai dáng, thành hộp đứng | Không tả tỷ lệ | `wide, low, flat-topped carton, much wider than tall` |
| Kệ trống trơn hoặc hiện nhãn giá | Không tả hàng xung quanh và mép kệ | `shelves packed full of plain, solid-colored boxes with no words; every shelf edge is bare` |
| Đồ vừa rơi mà tay vẫn cầm một cái y hệt | Không tả tay sau khi rơi | `the only [cup] in the scene; both her hands are now open and completely empty` |
| Vật phụ bị nhân đôi giữa các cảnh | Không ghi số lượng, không gọi lại đúng vật cũ | `the same one single [tray] as before` |
| 2 lớp vật lồng nhau bị lộ lõi sớm hoặc chồng sai chỗ | Lớp vỏ ngoài và lõi bên trong trùng màu nhau nên AI không phân biệt được ranh giới | Tạo độ tương phản màu rõ rệt giữa lớp ngoài và lớp trong: `a [contrasting pastel/dark] outer [shell] completely enclosing the [pure-white] inner [object]` |

## 3. Sản phẩm và chữ
| Lỗi | Nguyên nhân | Câu khoá |
|---|---|---|
| Logo bị nhân đôi, sai mặt, sai chữ | Chỉ tả logo ở đầu prompt; chữ trên ảnh tham chiếu bị méo | Soi kỹ chữ trên ảnh tham chiếu, rồi nhắc lại ngay trong cảnh cận: `exactly one small logo reading "[NAME]" at the [bottom left of the front face], the only logo` |
| Sản phẩm mang hoạ tiết của vỏ hộp | Hộp và sản phẩm lẫn vào nhau | `the top of the product is completely blank` |
| Sản phẩm quá nhỏ hoặc quá to | Không so với vật quen | So với bàn tay hoặc bề ngang khung hình, không ghi số đo |
| Sản phẩm / thành phẩm bị phình to khổng lồ ở cảnh kết | Đặt vật sát tiền cảnh phía trước nhân vật mà không khóa cùng mặt phẳng độ sâu với vật đối chiếu | Đặt ngang hàng cùng khoảng cách tới máy quay ngay cạnh vật đối chiếu thật: `standing side by side at the exact same distance from the camera as the [reference object], true life-size and clearly shorter than the [reference object] beside it` |
| Nhãn viết hoa trong prompt bị in lên hình | AI hiểu nhãn là chữ cần hiện | Gọi vật bằng chữ thường: `the beach picture`; thêm `no title and no other words` |
| Sản phẩm biến dạng ở cảnh không cần nó | Nhắc tên sản phẩm thừa | Cảnh cận vật nào chỉ tả vật đó: `Only [her phone] on the table fills the frame.` |

## 4. Thao tác
| Lỗi | Nguyên nhân | Câu khoá |
|---|---|---|
| Ngón tay chạm vào khoảng trống | Chỉ ghi "taps the screen" | Ghi nút gì, màu gì, ở đâu, ngón nào: `Her index finger comes in from the bottom edge and lands in the middle of the wide blue button.` |
| Hiện vòng sáng lạ khi chạm | Không tả phản hồi thật | `the button turns darker blue under her fingertip` |
| Kết quả hiện ra trước khi thao tác | Hai bước nằm chung một cảnh | Bấm xong mới cắt sang kết quả; tả trạng thái trống trước đó: `the [tray] is empty` |
| Bỏ bước, tay rối | Nhồi nhiều thao tác | Mỗi cảnh một thao tác, có điểm cầm và điểm đến |
| Chỉ nhúng hờ đầu ngón tay thay vì ngập cả bàn tay | Ghi chung chung "holding/dipping" mà không tả điểm nắm và độ sâu kết thúc | Tả rõ nắm kín cả 5 ngón thành nắm đấm và điểm kết thúc chìm ngập tới cổ tay: `his entire right hand tightly clenched into a closed fist... plunges his whole closed fist straight down until his entire hand disappears completely below the surface up to his wrist` |
| Bóc/mở vật bị đẻ thêm bàn tay thứ 3 | Tả "two hands peel" mà không phân vai tay giữ – tay bóc | Phân vai 1 đôi tay của 1 người: `One single pair of adult hands: the left hand steadies the base while the right hand peels away...` |
| Vật đang úp/giấu bên trong tự lật hiện ra ở cảnh giữa | Nhắc lại tên phần bị giấu (dù có chữ "hidden/zero") làm AI bị nhiễu xuyên cảnh | Ở cảnh giữa **không nhắc tên phần bị giấu**, chỉ tả đúng phần đang lộ ra ngoài (VD: `only the thin bare stem sticking straight up out of the deep dark cavity`) |
| Trạng thái giữa 2 cảnh bị gãy hoặc thao tác rót/chờ bị đứng hình | Cảnh trước cắt trước khi hoàn tất điểm dừng, hoặc chuỗi úp ngược → giấu → lật 180° làm rối bộ nhớ chung của Flow | Đóng khớp rõ điểm kết cảnh trước với khung mở đầu cảnh sau; cắt bỏ các bước rót/chờ trung gian dài dễ gây đứng hình (`tempo.py`) |

## 5. Người và ánh mắt
| Lỗi | Nguyên nhân | Câu khoá |
|---|---|---|
| Nhân vật giật mình mà người xem không hiểu vì sao | Sản phẩm chỉ hiện sau phản ứng | `She turns her head and sees the [product] on the shelf, already in frame. Then she gasps, eyes locked on the [product].` |
| Mắt nhìn nhầm chỗ khi có vật rơi | Một cảnh ôm cả vật rơi lẫn gương mặt | Tách hai cảnh: vật rơi quay thấp, rồi cận mặt nhìn về phía sản phẩm |
| Đầu cảnh đứng yên, cười với ống kính | Không tả hành động ở khung đầu | `In the very first frame she is already mid-step, eyes on the shelf.` |
| Cảnh vắng người rồi mới có tay thò vào | Ghi "runs in from the left" | `She is already in frame, one hand reaching for the [product].` |
| Mặt mếu dù đang vui | Dùng chữ "teary" | `a big open smile and bright, dry, happy eyes` |
| Nhân vật quay lại ở cảnh cuối biến thành người khác hẳn | Vắng mặt >3 giây ở các cảnh cận tay giữa clip, sang cảnh cuối chỉ gọi tắt `"the boy / the woman"` nên AI quên mặt | Bắt buộc nhắc lại gọn 3 điểm neo nhận diện khi quay lại: `the exact same [person] with [same hair] wearing the [same color/style top]` *(với trẻ em không ghi số tuổi cụ thể)* |
| Bị bộ lọc an toàn Google Flow chặn video | Ghi số tuổi cụ thể của trẻ em (`5-year-old / five-year-old`) đi kèm động từ mạnh (`plunge / submerge / bury / rip / tear`), đồ ngủ (`pajamas`), hoặc phòng tối + `"close your eyes"` | Mặc định dùng **100% nhân vật người lớn** (đặc biệt khi bung lô hàng loạt); nếu bắt buộc có trẻ em thì **cấm ghi số tuổi cụ thể**, chỉ dùng động từ nhẹ nhàng, trang phục thường ngày kín đáo trong phòng sáng |

## 6. Vật có mặt trước, mặt sau (ảnh, màn hình, thiệp)
| Lỗi | Nguyên nhân | Câu khoá |
|---|---|---|
| Mặt có hình quay ra ngoài khi nhân vật đang nhìn | Không ghi mặt nào hướng về ai | `picture side toward her own eyes, so the camera sees only its plain white back` |
| Đang dọc thành ngang | Các cảnh tả chiều khác nhau | Ghi chiều ở mọi cảnh có vật đó: `upright, clearly taller than wide, without turning, tilting or flipping` |
| Hình trên giấy khác hình trên màn hình | Tả hai lần bằng hai câu khác nhau | Tả một lần ở đầu, chỗ sau gọi lại: `an exact copy of the picture on the phone screen` |

## 7. Bối cảnh và âm thanh
| Lỗi | Nguyên nhân | Câu khoá |
|---|---|---|
| Cảnh sau nhảy về bối cảnh cũ | Không nhắc lại nơi chốn | `the same [light oak table] at home against the same plain wall` |
| Tường hoặc nền tự đổi giữa cảnh | Nền không được tả, cảnh dài gần như đứng yên | `The wall and light look identical from the first frame to the last.` |
| Tiếng reo lặp hai lần hoặc lệch hình | Chỉ liệt kê tiếng, không gắn với hình | `one single gasp, exactly as she [raises her hands]; no voice before that` |
| Nhạc quá nhỏ hoặc sai nhịp | Chỉ dùng tính từ | `music clearly audible, steady beat around [100] BPM` |

## 8. Thêm lỗi mới
Mỗi lỗi một dòng **Lỗi → Nguyên nhân → Câu khoá**, viết chung cho mọi sản phẩm. Lỗi chỉ đúng với một sản phẩm thì ghi vào Mục 10 của hồ sơ sản phẩm đó.
