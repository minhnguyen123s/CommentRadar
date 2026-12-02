# Quy trình gán nhãn cảm xúc bình luận YouTube tiếng Việt (CommentRadar)

*Phiên bản 1.0 — chốt TRƯỚC khi gán. Không sửa định nghĩa/ngưỡng sau khi đã xem kết quả; nếu buộc sửa, ghi lý do và gán lại toàn bộ.*

## 1. Đơn vị gán nhãn
Mỗi **bình luận cấp cao nhất** (không phải reply) là một đơn vị. Gán theo **thái độ của người viết đối với nội dung/video/người làm video**, dựa trên **chính văn bản bình luận** (không tra thêm video hay ngữ cảnh ngoài).

## 2. Bốn nhãn

| Nhãn | Mã | Định nghĩa |
|-------|-------|-----------------------------------|
| Tích cực | `pos` | Thể hiện rõ hài lòng, khen ngợi, vui vẻ, biết ơn, đồng tình, ủng hộ |
| Tiêu cực | `neg` | Thể hiện rõ không hài lòng, chê trách, giận dữ, thất vọng, chỉ trích, mỉa mai chê |
| Trung tính | `neu` | Không thể hiện rõ thái độ đánh giá: câu hỏi thuần tuý, mô tả/thông tin khách quan, spam/quảng cáo, bình luận vô nghĩa |
| Không xác định | `unclear` | Không đọc hiểu được (teencode/viết tắt không đoán nổi, ngôn ngữ khác, ký tự rời rạc không có ý) → **loại khỏi bộ nhãn chính thức** |

## 3. Quy tắc cho các trường hợp biên (thống nhất trước khi gán)

| Trường hợp | Ví dụ (tự soạn) | Gán | Lý do |
|----------|----------------|-----|-----------|
| Mỉa mai (từ khen, ý chê) | "Hay quá nhỉ, xem xong chả hiểu gì 🙂" | `neg` | Theo ý nghĩa thực tế, không theo từ bề mặt |
| Emoji thuần, thể hiện ủng hộ | "❤️❤️❤️", "👍", "😂😂" (video hài) | `pos` | Biểu cảm ủng hộ/thích |
| Emoji thuần, thể hiện chê | "👎", "😡", "🙄" | `neg` | Biểu cảm chê/bực |
| Emoji thuần, mơ hồ | "😮", "😐", "🤔" | `neu` | Không rõ đánh giá |
| Emoji buồn chia sẻ với nội dung buồn | "😢😢" dưới video tưởng niệm | `neu` | Đồng cảm với nội dung, không đánh giá video |
| Câu hỏi thuần tuý | "Quay ở đâu vậy ad?" | `neu` | Không có đánh giá |
| Câu hỏi kèm đánh giá | "Hay vậy, quay ở đâu vậy ad?" | `pos` | Có đánh giá rõ |
| Spam/quảng cáo/số điện thoại/link | "Ib zalo ... nhận quà" | `neu` | Không đánh giá nội dung |
| Vừa khen vừa chê | "Video hay nhưng giọng đọc hơi chán" | Theo ý chính (thường mệnh đề sau "nhưng"); ngang nhau → `neu` | Ghi `mixed` vào cột note |
| Chửi thề nhắm vào người khác trong video | (nội dung chửi, không nhắm vào video) | Theo thái độ với **video/nội dung**; nếu chỉ chửi nhau → `neu`, ghi note `toxic` | Tránh nhầm "độc hại" với "tiêu cực về video" |
| Teencode đoán được | "hk hay, nờ ờ" | Gán theo nghĩa đoán được | Ghi `teencode` vào note |
| Teencode không đoán được | (chuỗi viết tắt vô nghĩa) | `unclear` | Không đoán mò |

> Gợi ý: cột `note` dùng các thẻ `mixed`, `teencode`, `sarcasm`, `spam`, `emoji`, `toxic` để Chương 4 phân tích lỗi theo nhóm. Thẻ chỉ là ghi chú, không thay đổi nhãn.

## 4. Quy trình
1. **Hai người gán độc lập** (A, B), cùng tập bình luận, thứ tự xáo khác nhau, không thấy cờ gợi ý/video/lượt thích, **không trao đổi** trong lúc gán.
2. **Buổi hiệu chuẩn** (trước khi gán chính thức): A và B cùng gán thử 30 bình luận *không thuộc* tập chính, thảo luận chỗ khác nhau, bổ sung ví dụ vào mục 3. Các bình luận này không dùng để tính kappa.
3. **Tính Cohen's kappa** (script `05_compute_kappa.py`) trên **nhãn thô** của A và B (trước phân xử):
   - Chỉ số chính: kappa 3 lớp, chỉ với bình luận cả hai không gán `unclear`.
   - Báo cáo kèm: tỷ lệ `unclear`, kappa khi coi `unclear` là lớp thứ 4, độ đồng thuận thô, khoảng tin cậy bootstrap 95%.
4. **Ngưỡng nghiệm thu: kappa ≥ 0,6.** Nếu thấp hơn: rà lại mục 3 (thường lỗi ở mỉa mai/emoji/teencode), bổ sung ví dụ, gán lại **phần bất đồng**; nếu vẫn thấp, báo GVHD (phương án đã nêu: thu hẹp còn 2 lớp và ghi rõ lý do).
5. **Phân xử**: các bình luận A và B gán khác nhau (kể cả liên quan `unclear`) được gửi cho **người thứ ba**, chỉ thấy văn bản bình luận (không thấy nhãn của A, B). Nhãn của người thứ ba là nhãn cuối.
6. **Khoá bộ nhãn** (`--finalize`): nhãn cuối = nhãn A=B + nhãn phân xử; loại `unclear`. Ghi số ca phân xử và số bình luận còn lại (mục tiêu ≥ 600; nếu hụt thì ghi rõ).

## 5. Quy tắc cứng
- Nhãn của tập đánh giá **do người gán**, không do mô hình gán, kể cả "gợi ý rồi người sửa".
- Không xem kết quả mô hình trước khi khoá bộ nhãn.
- Không công bố tên tài khoản người bình luận; khi trích ví dụ vào báo cáo chỉ trích văn bản, không kèm danh tính.

## 6. Điều cần ghi vào Chương 3
Số bình luận thô → sau lọc → được gán; số video/kênh nguồn và thể loại; ngày thu thập; số quota đã dùng (từ `quota_log.csv`); kappa + khoảng tin cậy; số ca bất đồng và phân xử; phân bố nhãn cuối; giới hạn (thể loại video, bình luận trùng bị gộp làm giảm tỷ lệ spam trong mẫu, người gán là sinh viên không phải chuyên gia ngôn ngữ).
