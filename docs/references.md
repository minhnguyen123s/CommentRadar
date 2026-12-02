# Tài liệu tham khảo (tuần 1) — đã đối chiếu nguồn

Định dạng: tác giả (năm). Tên. Nơi công bố. DOI/link. Cột "Đã kiểm" ghi mình đã mở nguồn nào trong phiên làm việc ngày 17/10/2026.

| # | Tài liệu | Đã kiểm |
|---|---|---|
| [1] | Nguyen, K. V., Nguyen, V. D., Nguyen, P. X.-V., Truong, T. T.-H., & Nguyen, N. L.-T. (2018). *UIT-VSFC: Vietnamese Students' Feedback Corpus for Sentiment Analysis.* 2018 10th International Conference on Knowledge and Systems Engineering (KSE). IEEE. https://doi.org/10.1109/KSE.2018.8573337 | Danh sách tác giả: trang nlp.uit.edu.vn/datasets và README repo kietnv/uit-vsfc. DOI: thẻ dữ liệu trên Hugging Face. Số trang: chưa kiểm — bỏ trống hoặc tự điền từ IEEE Xplore |
| [2] | Nguyen, Q.-N., Phan, T. C., Nguyen, D.-V., & Nguyen, K. V. (2023). *ViSoBERT: A Pre-Trained Language Model for Vietnamese Social Media Text Processing.* Proceedings of EMNLP 2023, pp. 5191–5207. https://doi.org/10.18653/v1/2023.emnlp-main.315 | Tiêu đề, năm, trang, DOI: trang ACL Anthology. Họ tên đầy đủ 4 tác giả: mở trang ACL để xác nhận lần cuối |
| [3] | 5CD-AI (năm: lấy theo trang mô hình). *Vietnamese-Sentiment-visobert* (thẻ mô hình). Hugging Face. https://huggingface.co/5CD-AI/Vietnamese-Sentiment-visobert — truy cập 17/10/2026 | Đã đọc thẻ mô hình (xem cảnh báo "zero-shot" bên dưới). Năm: tự điền theo trang |
| [4] | Cohen, J. (1960). A coefficient of agreement for nominal scales. *Educational and Psychological Measurement, 20*(1), 37–46. https://doi.org/10.1177/001316446002000104 | Chưa mở trong phiên này — mở DOI xác nhận trước khi nộp |
| [5] | Landis, J. R., & Koch, G. G. (1977). The measurement of observer agreement for categorical data. *Biometrics, 33*(1), 159–174. https://doi.org/10.2307/2529310 | Chưa mở trong phiên này — dùng để diễn giải mức kappa; xác nhận trước khi nộp |
| [6] | Pedregosa, F. et al. (2011). Scikit-learn: Machine Learning in Python. *Journal of Machine Learning Research, 12*, 2825–2830. https://jmlr.org/papers/v12/pedregosa11a.html | Chưa mở trong phiên này — xác nhận trước khi nộp |
| [7] | Google (2026). *YouTube API Services – Developer Policies.* https://developers.google.com/youtube/terms/developer-policies — trang ghi "Last updated 2026-10-15", truy cập 17/10/2026 | Đã đọc toàn văn |
| [8] | Google (2026). *YouTube Data API — Quota cost for API requests.* https://developers.google.com/youtube/v3/determine_quota_cost — truy cập 17/10/2026 | Đã đọc: mặc định 10.000 đơn vị/ngày, commentThreads.list = 1, search.list = 100, đặt lại 00:00 giờ Thái Bình Dương |
| [9] | Underthesea: Vietnamese NLP Toolkit. https://github.com/undertheseanlp/underthesea — phiên bản dùng: ghi bằng `pip show underthesea` (bản mới nhất trên PyPI ngày 17/10/2026: 9.5.0) | Phiên bản: đã kiểm trên PyPI. Tác giả/trích dẫn: lấy từ mục Citation của repo |
| [10] | Nguyen, P. X. V., Hong, T. T. V., Nguyen, K. V., & Nguyen, N. L.-T. (2018). *Deep learning versus traditional classifiers on Vietnamese students' feedback corpus.* NICS 2018, pp. 75–80. IEEE. (bản arXiv: https://arxiv.org/abs/1911.07223) | Thông tin trích từ README UIT-VSFC và bản arXiv (có số liệu phân bố nhãn UIT-VSFC) |

## Ba điều cần sửa trong đề cương hiện tại

1. **TLTK [1] ghi sai tác giả.** Bản đề cương đang ghi "Vũ L.T., Đinh Đ., Phạm N.T." — không khớp danh sách tác giả công bố trên trang chính thức của UIT NLP Group và README của bộ dữ liệu (Kiet Van Nguyen, Vu Duc Nguyen, Phu Xuan-Vinh Nguyen, Tham Thi-Hong Truong, Ngan Luu-Thuy Nguyen). Ghi chú trong tài liệu kế hoạch của thầy ("Đặng Xuân Hải và cộng sự") cũng không khớp các nguồn này — nên báo thầy khi nộp bản sửa.
2. **UIT-VSFC là phản hồi của sinh viên về giảng dạy/trường học** (bộ có nhãn cảm xúc + chủ đề), không phải "đánh giá sản phẩm/phim". Đoạn tóm tắt trong đề cương nên sửa thành "phản hồi của sinh viên về hoạt động đào tạo" để khỏi bị hỏi vặn.
3. **Mục [4] cũ ("tài liệu underthesea — kèm link")** cần có link và số phiên bản cụ thể như ở [9].

## Cảnh báo về visobert làm baseline "zero-shot"

Thẻ mô hình [3] cho biết mô hình `5CD-AI/Vietnamese-Sentiment-visobert` **đã được fine-tune trên nhiều bộ dữ liệu, trong đó có UIT-VSFC** (bảng dữ liệu trong thẻ liệt kê cả tập train và test của UIT-VSFC). Vì vậy:
- Trên **Bảng 1 (UIT-VSFC)** không thể gọi nó là "zero-shot": nó đã thấy dữ liệu train của đúng bộ này, điểm cao ở đây phản ánh việc đã học bộ đó.
- Trên **Bảng 2 (YouTube nhãn người)** có thể dùng như baseline "mô hình sẵn có, không huấn luyện trên nhãn của em" — nhưng nên gọi là *off-the-shelf pre-fine-tuned baseline* và ghi chú nó từng được huấn luyện trên bình luận mạng xã hội khác.
- Thứ tự nhãn của mô hình này là 0 = tiêu cực, 1 = tích cực, 2 = trung tính, **khác** UIT-VSFC (0 = tiêu cực, 1 = trung tính, 2 = tích cực). Ánh xạ nhầm sẽ làm hỏng toàn bộ kết quả baseline.
Việc này thuộc tuần 6–7, nhưng nên nêu với thầy trong báo cáo định kỳ tới để thống nhất cách gọi tên baseline.
