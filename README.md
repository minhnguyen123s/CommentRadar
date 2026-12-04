Trong thư mục Báo cáo có Rubic gán nhãn và giải trình quy trình lọc dữ liệu, Báo cáo Kappa
# CommentRadar – Phân tích cảm xúc bình luận YouTube tiếng Việt

## 1. Giới thiệu dự án

**CommentRadar** là ứng dụng phân tích cảm xúc bình luận YouTube bằng tiếng Việt, sử dụng các phương pháp xử lý ngôn ngữ tự nhiên (NLP) và học máy để phân loại bình luận thành ba nhãn:

- `positive`: Tích cực
- `negative`: Tiêu cực
- `neutral`: Trung tính

Mục tiêu của dự án là xây dựng hệ thống có khả năng thu thập, xử lý, phân loại và trực quan hóa cảm xúc của người xem thông qua bình luận trên YouTube.

Dự án sử dụng bộ dữ liệu UIT-VSFC làm dữ liệu huấn luyện và đánh giá ban đầu, đồng thời xây dựng bộ dữ liệu bình luận YouTube có gán nhãn thủ công để đánh giá khả năng áp dụng mô hình trên dữ liệu thực tế.

## 2. Những công việc đã thực hiện

### 2.1. Thu thập và xử lý dữ liệu YouTube

- Xây dựng quy trình thu thập bình luận từ video YouTube.
- Thu thập dữ liệu từ 16 video, ban đầu có 1.639 bình luận.
- Xây dựng các bước lọc dữ liệu:
  - Loại bỏ bình luận rỗng.
  - Loại bỏ bình luận nhiều dòng theo tiêu chí đã xác định.
  - Loại bỏ bình luận quá dài.
  - Chuẩn hóa và loại bỏ bình luận trùng lặp.
  - Giới hạn số lượng bình luận lấy từ mỗi video.
- Thiết lập seed để bảo đảm khả năng tái lập quá trình lấy mẫu.

### 2.2. Xây dựng bộ dữ liệu gán nhãn thủ công

Quy trình gán nhãn được thiết kế nhằm hạn chế sự chủ quan và tăng độ tin cậy của dữ liệu:

- Tạo pool gồm 900 bình luận.
- Chia thành 700 bình luận chính và 200 bình luận dự phòng.
- Hai người gán nhãn độc lập trên tập 700 bình luận chính.
- Sử dụng rubric gán nhãn phiên bản 1.1 với ba nhãn chính: `pos`, `neg`, `neu`; đồng thời có nhãn `unclear` cho trường hợp không đủ cơ sở phân loại.
- Các trường hợp bất đồng được tổng hợp để phục vụ bước phân xử.

Các tài liệu và dữ liệu đã đưa lên GitHub:

- [Rubric gán nhãn CommentRadar v1.1](Báo%20cáo%20File%20Docx/Rubric_gan_nhan_CommentRadar_v1.1%20bản%20cuối.docx)
- [Giải trình quy trình lọc dữ liệu bình luận YouTube](Báo%20cáo%20File%20Docx/Giải%20trình%20quy%20trình%20lọc%20dữ%20liệu%20bình%20luận%20YouTube.docx)
- [Danh sách các trường hợp bất đồng cần phân xử](data/labeling/disagreements_for_adjudicator.csv)

### 2.3. Đánh giá độ tin cậy của người gán nhãn

Đã xây dựng script `scripts/05_compute_kappa.py` để tính toán Cohen's Kappa và tổng hợp các trường hợp bất đồng.

Kết quả báo cáo hiện tại:

| Chỉ số | Kết quả |
|---|---:|
| Raw agreement | 75,1% |
| Cohen's Kappa (3 lớp) | 0,629 |
| Cohen's Kappa (4 lớp) | 0,610 |
| Khoảng tin cậy bootstrap 95% cho Kappa 3 lớp | [0,579; 0,677] |

Các kết quả này được sử dụng để đánh giá mức độ nhất quán giữa hai người gán nhãn trước khi hoàn thiện bộ dữ liệu Gold.

### 2.4. Hoàn thiện bộ dữ liệu YouTube Gold

Đã hoàn thiện file:

[`data/processed/youtube_gold.csv`](data/processed/youtube_gold.csv)

Thông tin bộ dữ liệu:

- 687 bình luận hợp lệ.
- 13 trường hợp `unclear` được loại khỏi tập Gold dùng cho đánh giá mô hình.
- Ba nhãn cuối cùng: `pos`, `neg`, `neu`.
- Phân bố nhãn:
  - Negative: 247
  - Neutral: 243
  - Positive: 197

Bộ dữ liệu này được sử dụng để đánh giá khả năng tổng quát hóa của các mô hình trên bình luận YouTube thực tế.

## 3. Các mô hình và phương pháp đang triển khai

| STT | Phương pháp | Trạng thái |
|---|---|---|
| 1 | Dummy Classifier | Chưa hoàn thiện |
| 2 | TF-IDF + Naive Bayes | Đã triển khai và đánh giá |
| 3 | TF-IDF + Linear SVM | Đã triển khai và đánh giá |
| 4 | TF-IDF + Logistic Regression | Đã triển khai và đánh giá |
| 5 | TF-IDF + Random Forest | Đã triển khai và đánh giá |
| 6 | Sentiment Lexicon | Đã triển khai và chạy đánh giá |
| 7 | ViSoBERT | Đang xử lý vấn đề tương thích thư viện |

Các mô hình TF-IDF được lựa chọn tham số dựa trên tập validation (dev), sau đó đánh giá trên tập test UIT-VSFC và tập YouTube Gold.

Đối với phương pháp Sentiment Lexicon, đã xây dựng từ điển cảm xúc tiếng Việt và triển khai quy tắc xử lý phủ định, từ tăng cường cảm xúc, từ nối tương phản và emoji.

Kết quả chạy Sentiment Lexicon hiện tại:

| Tập dữ liệu | Accuracy | F1-macro |
|---|---:|---:|
| UIT-VSFC Dev | 0,498 | 0,410 |
| UIT-VSFC Test | 0,496 | 0,414 |
| YouTube Gold | 0,518 | 0,490 |

**Lưu ý về ViSoBERT:** Mô hình được lựa chọn là `5CD-AI/Vietnamese-Sentiment-visobert`. Theo thông tin model, mô hình đã được fine-tune trên UIT-VSFC. Vì vậy, kết quả trên UIT-VSFC sẽ được xem là đánh giá mô hình đã huấn luyện sẵn, không phải zero-shot trên UIT-VSFC. Việc chạy thử nghiệm hiện đang gặp vấn đề tương thích giữa phiên bản Python và thư viện tokenizer.

## 4. Cấu trúc dự án

```text
CommentRadar/
│
├── appStreamlit.py
│
├── scripts/
│   ├── 02_collect_youtube_comments.py
│   ├── 03_filter_and_sample.py
│   ├── 04_make_label_sheets.py
│   ├── 05_compute_kappa.py
│   ├── 06_train_eval_models.py
│   ├── 07_baseline_lexicon.py
│   ├── 08_baseline_visobert.py
│   └── 09_make_tables.py
│
├── data/
│   ├── raw/
│   │   ├── uit_vsfc/
│   │   └── youtube/
│   ├── labeling/
│   │   └── disagreements_for_adjudicator.csv
│   └── processed/
│       └── youtube_gold.csv
│
├── resources/
│   └── lexicon_builtin_vi.csv
│
├── results/
│
├── Báo cáo File Docx/
│   ├── Giải trình quy trình lọc dữ liệu bình luận YouTube.docx
│   └── Rubric_gan_nhan_CommentRadar_v1.1 bản cuối.docx
│
└── README.md
```

*Lưu ý: Cấu trúc trên mô tả các thành phần chính của dự án; một số file kết quả và tài nguyên vẫn đang được hoàn thiện hoặc bổ sung lên repository.*

## 5. Ứng dụng Streamlit

Dự án có giao diện thử nghiệm xây dựng bằng Streamlit, với các chức năng chính:

- Nhập thông tin kênh hoặc video YouTube.
- Thu thập hoặc nạp danh sách bình luận.
- Phân loại cảm xúc bình luận.
- Trực quan hóa tỷ lệ cảm xúc.
- Hiển thị bảng bình luận và kết quả dự đoán.

Khởi chạy ứng dụng:

```bash
streamlit run appStreamlit.py
```

## 6. Công việc đang tiếp tục hoàn thiện

Các công việc tiếp theo:

1. Hoàn thiện Dummy Classifier để có baseline tham chiếu.
2. Khắc phục vấn đề môi trường và chạy thử nghiệm ViSoBERT.
3. Tổng hợp kết quả các mô hình trên UIT-VSFC và YouTube Gold.
4. Tạo bảng so sánh F1-macro, F1 theo từng lớp và confusion matrix.
5. Phân tích mức độ suy giảm hiệu năng khi chuyển từ UIT-VSFC sang dữ liệu YouTube.
6. Hoàn thiện và kiểm tra lại ứng dụng Streamlit.
7. Hoàn thiện báo cáo thực nghiệm.

## 7. Khả năng tái lập

Các script xử lý dữ liệu, tính Cohen's Kappa và huấn luyện/đánh giá mô hình được lưu trong thư mục `scripts/`.

Các tham số lấy mẫu và seed được thiết lập nhằm hỗ trợ tái lập quy trình. Dữ liệu Gold và tài liệu rubric được cung cấp trong repository để giảng viên có thể kiểm tra quy trình xây dựng dữ liệu.

Các kết quả thực nghiệm và tài nguyên cần thiết sẽ tiếp tục được cập nhật trong quá trình hoàn thiện dự án.

---

**Trạng thái:** Dự án đang trong giai đoạn hoàn thiện thực nghiệm và ứng dụng MVP.
