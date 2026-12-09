Trong thư mục Báo cáo có Rubic gán nhãn và giải trình quy trình lọc dữ liệu, Báo cáo Kappa, experiments.csv trong result/experiments.csv 
# BÁO CÁO TIẾN ĐỘ ĐỒ ÁN COMMENTRADAR

**Tên đề tài:** Xây dựng hệ thống phân tích cảm xúc bình luận YouTube bằng xử lý ngôn ngữ tự nhiên.

## 1. Mục tiêu đồ án

Đồ án hướng đến xây dựng một hệ thống có khả năng thu thập và phân tích cảm xúc của bình luận trên YouTube bằng các phương pháp xử lý ngôn ngữ tự nhiên và học máy.

Hệ thống phân loại bình luận thành ba nhãn:
- **Positive (pos):** Tích cực.
- **Negative (neg):** Tiêu cực.
- **Neutral (neu):** Trung tính.

Kết quả phân tích được sử dụng để thống kê tỷ lệ cảm xúc và hỗ trợ người dùng đánh giá phản hồi của khán giả đối với nội dung trên YouTube.

## 2. Các công việc đã thực hiện

### 2.1. Thu thập và xử lý dữ liệu YouTube

Đã xây dựng các chương trình Python để thu thập bình luận từ YouTube và lưu dữ liệu phục vụ quá trình nghiên cứu.

Kết quả thu thập ban đầu:
- Thu thập được **1.639 bình luận** từ 16 video.
- Thực hiện các bước làm sạch dữ liệu: loại bỏ bình luận rỗng, bình luận nhiều dòng, bình luận quá dài và các bình luận trùng lặp sau chuẩn hóa.
- Tiếp tục giới hạn số lượng bình luận theo từng video và lấy mẫu phục vụ giai đoạn gán nhãn.
- Tạo tập dữ liệu gồm 900 bình luận ứng viên, trong đó 700 bình luận được đưa vào tập gán nhãn chính và 200 bình luận dự phòng.

Các chương trình xử lý dữ liệu đã được tổ chức thành những script riêng để thuận tiện cho việc chạy lại và kiểm tra kết quả.

### 2.2. Xây dựng quy trình gán nhãn dữ liệu

Đã xây dựng hướng dẫn gán nhãn cảm xúc cho bình luận YouTube với ba nhãn chính: tích cực, tiêu cực và trung tính. Bổ sung nhãn `unclear` để đánh dấu những trường hợp khó xác định.

Quy trình thực hiện:
- Xây dựng bộ quy tắc gán nhãn và các trường hợp cần lưu ý.
- Thực hiện gán nhãn độc lập bởi hai người trên cùng tập dữ liệu.
- Sử dụng 30 bình luận hiệu chỉnh để thống nhất cách hiểu quy tắc gán nhãn.
- Tổng hợp kết quả gán nhãn và tính toán mức độ đồng thuận giữa hai người.

Kết quả đánh giá độ đồng thuận:
- Số bình luận trong tập gán nhãn chính: 700.
- Tỷ lệ đồng thuận thô: 75,1%.
- Cohen's Kappa với ba nhãn cảm xúc: **0,629**.
- Khoảng tin cậy bootstrap 95% của Kappa ba nhãn: **[0,579; 0,678]**.
- Cohen's Kappa khi tính cả nhãn `unclear`: **0,595**.

Kết quả Kappa ba nhãn đạt ngưỡng 0,6 theo tiêu chí đang sử dụng trong đồ án. Các trường hợp bất đồng được tổng hợp để phục vụ bước phân xử và xây dựng tập dữ liệu chuẩn. Đã phân xử xong

Sau khi loại các trường hợp không đủ điều kiện sử dụng, tập YouTube Gold hiện có **687 bình luận**, gồm:
- Tích cực: 197 bình luận.
- Tiêu cực: 247 bình luận.
- Trung tính: 243 bình luận.

### 2.3. Chuẩn bị dữ liệu UIT-VSFC

Sử dụng bộ dữ liệu UIT-VSFC làm dữ liệu tham chiếu để huấn luyện, lựa chọn cấu hình và đánh giá các mô hình.

Dữ liệu được chia thành các tập train, dev và test theo cấu trúc của bộ dữ liệu:
- Train: sử dụng để huấn luyện các mô hình học máy.
- Dev: sử dụng để lựa chọn cấu hình mô hình.
- Test: sử dụng để đánh giá kết quả trên dữ liệu kiểm thử.

Tập YouTube Gold được giữ riêng để đánh giá khả năng chuyển miền từ dữ liệu UIT-VSFC sang bình luận YouTube.

### 2.4. Xây dựng các mô hình phân loại cảm xúc

Đã triển khai và đánh giá các nhóm phương pháp sau:

**a. Baseline đơn giản**
- Dummy Most Frequent: dự đoán nhãn xuất hiện nhiều nhất.
- Dummy Stratified: dự đoán theo phân phối nhãn của dữ liệu huấn luyện.

**b. Baseline từ điển cảm xúc**
- Xây dựng từ điển cảm xúc tiếng Việt gồm 297 từ/cụm từ.
- Trong đó có 140 mục tích cực và 157 mục tiêu cực.
- Sử dụng từ điển để dự đoán cảm xúc bình luận và làm mốc so sánh với các mô hình học máy.

**c. Các mô hình học máy TF-IDF**
Đã triển khai bốn mô hình:
- Naive Bayes (NB).
- Support Vector Machine (SVM).
- Logistic Regression.
- Random Forest (RF).

Các mô hình sử dụng đặc trưng TF-IDF và quy trình tiền xử lý tiếng Việt. Cấu hình được lựa chọn dựa trên kết quả đánh giá ở tập UIT-VSFC dev.

**d. Mô hình ViSoBERT**

Đã triển khai mô hình có sẵn `5CD-AI/Vietnamese-Sentiment-visobert` để đánh giá khả năng phân loại cảm xúc.

Mô hình được sử dụng trực tiếp, không huấn luyện bổ sung trên dữ liệu của đồ án. Cần lưu ý rằng ViSoBERT đã được fine-tune trên UIT-VSFC từ trước, vì vậy kết quả trên UIT-VSFC không phải là kết quả zero-shot độc lập.

Trên tập YouTube Gold, mô hình được đánh giá mà không fine-tune thêm bằng nhãn YouTube Gold.

### 2.5. Đánh giá và tổng hợp kết quả

Đã xây dựng chương trình tự động tổng hợp kết quả thực nghiệm từ file `experiments.csv` và xuất các bảng so sánh vào `tables.md`.

Các chỉ số đánh giá chính:
- Accuracy.
- Macro F1-score.
- Precision, Recall và F1-score theo từng lớp cảm xúc.
- Mức độ suy giảm hiệu năng khi chuyển từ UIT-VSFC sang YouTube Gold.

Kết quả nổi bật:

| Mô hình | F1-macro UIT-VSFC Test | F1-macro YouTube Gold |
|---|---:|---:|
| Dummy Most Frequent | 0,223 | 0,149 |
| Dummy Stratified | 0,343 | 0,270 |
| Lexicon | 0,414 | 0,490 |
| ViSoBERT | **0,833** | 0,481 |
| Naive Bayes | 0,655 | 0,297 |
| SVM | 0,731 | 0,312 |
| Logistic Regression | 0,738 | 0,382 |
| Random Forest | 0,712 | 0,398 |

Nhận xét sơ bộ:
- ViSoBERT đạt kết quả tốt nhất trên UIT-VSFC Test với Macro F1-score 0,833.
- Khi chuyển sang YouTube Gold, hiệu năng của các mô hình có sự suy giảm.
- ViSoBERT đạt Macro F1-score 0,481 trên YouTube Gold, thấp hơn đáng kể so với kết quả trên UIT-VSFC.
- Baseline từ điển đạt Macro F1-score 0,490 trên YouTube Gold, nhỉnh hơn ViSoBERT trong lần đánh giá này.
- Kết quả cho thấy sự khác biệt về miền dữ liệu có ảnh hưởng đáng kể đến hiệu năng phân loại cảm xúc.

Ngoài ra, đã tổng hợp kết quả theo từng lớp cảm xúc và ma trận nhầm lẫn của ViSoBERT để phân tích sâu hơn các trường hợp mô hình dự đoán sai.

### 2.6. Xây dựng cấu trúc và quản lý mã nguồn

Đã tổ chức mã nguồn dự án thành các thư mục và script riêng cho từng công đoạn:
- Thu thập bình luận YouTube.
- Làm sạch và lấy mẫu dữ liệu.
- Tạo biểu mẫu gán nhãn.
- Tính toán Cohen's Kappa.
- Hoàn thiện tập dữ liệu Gold.
- Chạy các baseline và mô hình học máy.
- Chạy đánh giá ViSoBERT.
- Tổng hợp bảng kết quả thực nghiệm.

Dự án đã được khởi tạo Git và đưa mã nguồn lên GitHub để quản lý phiên bản và phục vụ quá trình kiểm tra, phát triển tiếp theo.

## 3. Công việc đang tiếp tục thực hiện

Các công việc tiếp theo tập trung vào:
2. Rà soát lại quy trình thực nghiệm, bảo đảm các kết quả trong `experiments.csv` và `tables.md` có thể tái lập.
3. Hoàn thiện phần phân tích kết quả, đặc biệt là nguyên nhân suy giảm hiệu năng khi chuyển từ UIT-VSFC sang YouTube Gold.
4. Hoàn thiện ứng dụng Streamlit: nhập kênh YouTube, lấy hoặc tải bình luận, dự đoán cảm xúc và hiển thị biểu đồ thống kê cùng bảng kết quả.
5. Kiểm thử ứng dụng, hoàn thiện README và tài liệu hướng dẫn sử dụng.

## 4. Kết luận tiến độ

Đến thời điểm hiện tại, đồ án đã hoàn thành các phần việc quan trọng gồm thu thập và xử lý dữ liệu YouTube, xây dựng quy trình gán nhãn, đánh giá độ đồng thuận giữa người gán nhãn, chuẩn bị dữ liệu UIT-VSFC, triển khai các baseline và mô hình phân loại cảm xúc, đồng thời tổng hợp kết quả thực nghiệm.

Kết quả bước đầu cho thấy các mô hình đạt hiệu năng khác nhau giữa hai miền dữ liệu UIT-VSFC và YouTube Gold. Đây là cơ sở để tiếp tục phân tích khả năng tổng quát hóa của mô hình và hoàn thiện hệ thống CommentRadar.

**Trạng thái chung:** Đã hoàn thành phần lớn công việc thu thập dữ liệu, gán nhãn và thực nghiệm mô hình; đang tiếp tục hoàn thiện dữ liệu chuẩn, phân tích kết quả và ứng dụng Streamlit.
