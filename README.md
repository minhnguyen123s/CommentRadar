# CommentRadar — Phân tích cảm xúc bình luận YouTube tiếng Việt

**Đồ án tốt nghiệp · Nguyễn Hữu Minh**

CommentRadar phân loại bình luận thành **tích cực** (`pos`), **tiêu cực** (`neg`) và **trung tính** (`neu`). Ứng dụng Streamlit cho phép xem từng bình luận, so sánh dự đoán giữa các mô hình và xem tỷ lệ cảm xúc theo video.

Đồ án đánh giá khả năng chuyển miền từ phản hồi sinh viên trong UIT-VSFC sang bình luận YouTube. Bốn mô hình TF-IDF được huấn luyện trên UIT-VSFC. Tập YouTube Gold gồm 687 bình luận do người gán nhãn chỉ dùng để đánh giá.

[Chạy demo](#1-chạy-demo-trên-windows) · [Kiểm tra và lưu log](#2-kiểm-tra-và-lưu-log) · [Kết quả](#3-kết-quả-thực-nghiệm) · [Bảng và ma trận nhầm lẫn](results/tables.md)

## 1. Chạy demo trên Windows

Để xem ngay kết quả đã tính sẵn, chỉ cần cài thư viện và mở Streamlit. Không cần API Key, tải ViSoBERT hoặc huấn luyện lại. Để phân tích một kênh mới, xem mục 5.

### Tải mã nguồn

Dùng **Windows CMD**, Git và Python 3.14 như môi trường gốc của dự án. Mở CMD tại thư mục muốn lưu bản kiểm tra. Lệnh sau tải nhánh mặc định vào một thư mục mới.

```bat
git clone https://github.com/minhnguyen123s/CommentRadar.git CommentRadar_Check
cd CommentRadar_Check
```

**Khi kiểm tra bản bàn giao**, thay lệnh clone ở trên bằng lệnh dưới đây. Chỉ dùng `v1.0.0` khi tag này đã được công bố. Nếu phiên bản bàn giao khác, thay bằng tên tag thực tế.

```bat
git clone --branch v1.0.0 --single-branch https://github.com/minhnguyen123s/CommentRadar.git CommentRadar_Check
cd CommentRadar_Check
```

Nếu tải ZIP, giải nén và mở CMD tại thư mục chứa `README.md`. Có thể chạy demo từ ZIP, nhưng để ghi nhận commit và tag bằng Git cần dùng bản clone.

### Tạo môi trường và cài thư viện

Chạy từng dòng từ thư mục gốc dự án. Giữ nguyên cửa sổ CMD cho các bước tiếp theo. Log được lưu bên ngoài thư mục mã nguồn.

```bat
set "E=%CD%\..\Evidence_CommentRadar"
if not exist "%E%\screenshots" mkdir "%E%\screenshots"
set "PYTHONUTF8=1"
python --version
python -m venv .venv
call .venv\Scripts\activate.bat
python -m pip install -r requirements.txt -r requirements-app.txt -c requirements.lock.txt > "%E%\install.txt" 2>&1
type "%E%\install.txt"
python -m pip check
```

[requirements.lock.txt](requirements.lock.txt) ghi lại phiên bản trong môi trường gốc. Tham số `-c` dùng các phiên bản đó để ràng buộc những gói cần cài. Nếu cài đặt lỗi, xem `install.txt` và kiểm tra phiên bản Python trước khi tiếp tục. Dùng thư mục minh chứng mới cho từng lần kiểm tra để tránh ghi đè log cũ.

### Mở giao diện

```bat
python -m streamlit run app\streamlit_app.py --server.address 127.0.0.1 --server.port 8501 > "%E%\demo.txt" 2>&1
```

Mở [http://localhost:8501](http://localhost:8501), chọn **Kênh đã tính sẵn**, sau đó chọn kênh và mô hình. Nếu trang không mở, xem `demo.txt`. Nhấn **Ctrl+C** trong CMD để dừng ứng dụng.

| Dữ liệu demo ngày 15/12/2026 | Số bình luận | Phương pháp có dự đoán sẵn |
|---|---:|---|
| `demo_data/bienac.json` | 28 | ViSoBERT, từ điển và 4 mô hình TF-IDF |
| `demo_data/realvatvostudio.json` | 100 | ViSoBERT, từ điển và 4 mô hình TF-IDF |

Ứng dụng ẩn nội dung bình luận khi bản lưu quá 30 ngày. Có thể làm mới dữ liệu theo mục 5. Hai kênh này phục vụ trình diễn, tách biệt với tập 687 mẫu dùng để tính F1.

## 2. Kiểm tra và lưu log

Trong cùng cửa sổ CMD, sau khi dừng Streamlit, chạy các lệnh sau. Nếu vừa mở lại CMD, đặt lại biến `E`, `PYTHONUTF8` và kích hoạt môi trường như mục 1.

```bat
git rev-parse HEAD > "%E%\version.txt"
git tag --points-at HEAD >> "%E%\version.txt"
git status --short >> "%E%\version.txt"
python --version > "%E%\environment.txt" 2>&1
python -m pip check >> "%E%\environment.txt" 2>&1
python -m pip freeze >> "%E%\environment.txt"
python tests\test_pipeline.py > "%E%\tests.txt" 2>&1
echo ExitCode=%ERRORLEVEL% >> "%E%\tests.txt"
type "%E%\tests.txt"
copy /Y results\tables.md "%E%\tables_before.md"
python scripts\09_make_tables.py > "%E%\tables.txt" 2>&1
echo ExitCode=%ERRORLEVEL% >> "%E%\tables.txt"
type "%E%\tables.txt"
```

Nếu script 09 kết thúc với `ExitCode=0`, lưu kết quả và đối chiếu với bản trước khi chạy.

```bat
copy /Y results\tables.md "%E%\tables_after.md"
fc /N "%E%\tables_before.md" "%E%\tables_after.md" > "%E%\comparison.txt"
dir /b "%E%\screenshots" > "%E%\screenshots.txt"
```

| Hạng mục | Tiêu chí kiểm tra |
|---|---|
| Phiên bản | Mã commit và tên tag trong `version.txt` trùng phiên bản bàn giao. Kiểm tra mọi thay đổi do `git status` liệt kê. |
| Môi trường | Cài đặt thành công, `pip check` không báo xung đột. |
| Kiểm thử | Ba dòng `OK` và `ExitCode=0`. Hai bài kiểm tra Kappa, một bài kiểm tra phân trang và loại trường tác giả bằng phản hồi API giả lập. |
| Bảng kết quả | Có 4 bảng, 687 mẫu YouTube và số liệu khớp mục 3. Xem `comparison.txt` nếu định dạng hoặc giá trị khác nhau. |
| Giao diện | Mở được hai kênh, đổi được mô hình và xem được các mục **Bình luận theo nhãn**, **So sánh mô hình**, **Theo video**, **Độ tin cậy**. |

Lưu ảnh đã che thông tin cá nhân vào `Evidence_CommentRadar\screenshots\` trước khi chạy lệnh `dir`. Ghi rõ kênh, mô hình và thao tác trong tên ảnh. Rà soát log trước khi chia sẻ.

Script 09 đọc [experiments.csv](results/experiments.csv) để tạo bảng. File `results/predictions.csv` bổ sung dự đoán từng mẫu để tính khoảng tin cậy bootstrap và ma trận nhầm lẫn. Tạo lại bảng chỉ kiểm tra bước tổng hợp. Để kiểm tra huấn luyện, xem mục 4.

## 3. Kết quả thực nghiệm

Các giá trị dưới đây lấy từ [bảng kết quả](results/tables.md) với cấu hình `underthesea-tc-word`. F1 theo lớp ở ba cột cuối được tính trên YouTube Gold. Hai mô hình Dummy và bốn mô hình TF-IDF dùng trung bình ba seed. Từ điển và ViSoBERT dùng một lần đánh giá.

| Phương pháp | F1-macro UIT-VSFC test | F1-macro YouTube | F1 tích cực | F1 tiêu cực | F1 trung tính |
|---|---:|---:|---:|---:|---:|
| Dummy theo lớp đa số | 0,223 | 0,149 | 0,446 | 0,000 | 0,000 |
| Dummy theo tỷ lệ lớp | 0,343 | 0,270 | 0,344 | 0,394 | 0,073 |
| Từ điển cảm xúc | 0,414 | **0,490** | 0,572 | 0,308 | 0,589 |
| ViSoBERT | **0,833** | 0,481 | 0,561 | 0,627 | 0,254 |
| Naive Bayes | 0,655 | 0,297 | 0,338 | 0,536 | 0,016 |
| SVM tuyến tính | 0,731 | 0,312 | 0,264 | 0,540 | 0,131 |
| Logistic Regression | 0,738 | 0,382 | 0,351 | 0,523 | 0,272 |
| Random Forest | 0,712 | 0,398 | 0,258 | 0,518 | 0,419 |

Cả bốn mô hình TF-IDF đều giảm F1-macro khi chuyển từ phản hồi sinh viên sang YouTube. SVM tuyến tính giảm mạnh nhất, từ 0,731 xuống 0,312. Khác biệt về chủ đề, từ vựng và cách diễn đạt có thể góp phần vào mức giảm này.

Lớp trung tính là một nguồn nhầm lẫn lớn. Trong 243 bình luận trung tính, ViSoBERT nhận đúng 39, dự đoán 142 là tích cực và 62 là tiêu cực. Từ điển đạt F1-macro cao nhất trên bộ YouTube này, hơn ViSoBERT 0,009 điểm. Chênh lệch nhỏ này chưa đủ để kết luận từ điển tốt hơn trên các kênh khác.

Checkpoint [5CD-AI/Vietnamese-Sentiment-visobert](https://huggingface.co/5CD-AI/Vietnamese-Sentiment-visobert) đã được tinh chỉnh trên UIT-VSFC. Vì vậy, kết quả UIT-VSFC không phải đánh giá zero-shot. Trên YouTube Gold, đồ án đánh giá chuyển miền mà không tinh chỉnh thêm bằng nhãn YouTube.

### Dữ liệu và độ đồng thuận

- **UIT-VSFC** gồm 11.426 mẫu train, 1.583 mẫu dev và 3.166 mẫu test. Bốn mô hình TF-IDF học trên train, chọn cấu hình trên dev và đánh giá trên test.
- **YouTube** có 1.639 bình luận ban đầu, còn 1.472 sau lọc. Tách riêng 30 mẫu hiệu chỉnh. Trong 900 mẫu ứng viên, 700 mẫu chính được gán nhãn độc lập và 200 mẫu dự phòng chưa gán nhãn.
- **Độ đồng thuận** trên 672 mẫu mà cả hai người đều chọn một trong ba lớp đạt 75,1%. Cohen’s κ bằng 0,629, khoảng tin cậy bootstrap 95% từ 0,579 đến 0,678. Khi tính cả `unclear`, κ bằng 0,595 trên 700 mẫu.
- **YouTube Gold** gồm 505 mẫu đồng thuận và 182 mẫu qua phân xử. Sau khi loại 13 mẫu chưa xác định, còn 197 tích cực, 247 tiêu cực và 243 trung tính.

Xem [thống kê UIT-VSFC](reports/uit_vsfc_stats.md), [quy trình lọc](reports/youtube_filter_report.md) và [báo cáo Kappa](reports/kappa_report.md).

## 4. Huấn luyện lại và đối chiếu mô hình

Từ thư mục gốc, dùng cấu hình [đã chốt](results/config_chosen_underthesea-tc-word.json) và hai tệp `data/processed/uit_vsfc_train.csv`, `data/processed/youtube_gold.csv`. Lệnh sau ghi mô hình mới vào thư mục minh chứng để giữ nguyên bản demo.

```bat
python scripts\10_train_final_models.py --out "%E%\models_check" > "%E%\train.txt" 2>&1
echo ExitCode=%ERRORLEVEL% >> "%E%\train.txt"
type "%E%\train.txt"
```

Kiểm tra từng dòng của Naive Bayes, Linear SVM, Logistic Regression và Random Forest. Cả bốn phải báo **KHỚP** với F1-macro YouTube của seed 0 trong `experiments.csv`. Script có thể ghi mô hình ngay cả khi báo **LỆCH**, nên cần đọc log. Các điểm seed 0 có thể khác trung bình ba seed ở mục 3.

Để chạy lại toàn bộ thực nghiệm, dùng bản sao riêng với thư mục `results` trống nhằm tránh trộn kết quả mới với kết quả bàn giao. Cần đủ các tập UIT-VSFC đã xử lý, YouTube Gold và thư viện ViSoBERT ở mục 5.

```bat
python scripts\06_train_eval_models.py
python scripts\06_train_eval_models.py --tokenizer whitespace
python scripts\06b_dummy_baseline.py
python scripts\07_baseline_lexicon.py
python scripts\08_baseline_visobert.py
python scripts\09_make_tables.py
```

**Giới hạn tái lập từ dữ liệu thô.** Bản bàn giao có sẵn bộ nhãn cuối. Các script 01–05 phụ trách chuẩn bị dữ liệu, thu thập, chọn mẫu và gán nhãn. Lệnh `python scripts\05_compute_kappa.py --finalize` cần thêm `data/processed/youtube_sample.csv` của đúng đợt gán nhãn để ghép UID với video. Tệp này không có trong bản hiện tại. Cần lấy lại bản gốc được phép sử dụng nếu muốn chạy lại bước đó. Thu thập lại ở thời điểm khác có thể cho tập mẫu khác.

## 5. Phân tích kênh mới

Chế độ này cần kết nối mạng và biến môi trường `YOUTUBE_API_KEY`. Đặt khóa riêng trên máy trước khi khởi động ứng dụng. Chỉ nạp các tệp `.joblib` có nguồn gốc tin cậy. Bốn mô hình cổ điển được đọc từ `models/`.

Để dùng thêm ViSoBERT, cài các thư viện sau. Lần chạy đầu cần tải checkpoint.

```bat
python -m pip install -r requirements-visobert.txt sentencepiece -c requirements.lock.txt
```

Trong Streamlit, chọn **Nhập kênh mới**, nhập tên kênh dạng `@handle` hoặc URL kênh và bấm **Phân tích**. Để chuẩn bị trước một kênh bằng CMD, thay `@TEN_KENH` bằng handle thực tế.

```bat
python scripts\11_precompute_demo.py --channels @TEN_KENH --total 100
```

Có thể thêm `--no-visobert` để chạy từ điển và các mô hình cổ điển. Xem danh sách mô hình thực sự chạy và đường dẫn JSON trong đầu ra. Tải lại trang rồi chọn **Kênh đã tính sẵn**. Số bình luận thực tế có thể ít hơn 100.

## 6. Quyền riêng tư và phạm vi sử dụng

- Không đưa API Key, tệp bí mật hay log chứa khóa vào Git. Kiểm tra cả nội dung bình luận, ảnh chụp và dữ liệu tách từ trước khi chia sẻ. UID vẫn có thể liên kết các bản ghi giữa nhiều tệp.
- Ứng dụng chỉ ẩn nội dung quá hạn trên giao diện. Cần quản lý riêng các tệp JSON, bản sao và lịch sử Git.
- Chưa xác minh đầy đủ giấy phép gốc của UIT-VSFC, giấy phép của checkpoint ViSoBERT và phạm vi được phép phân phối lại dữ liệu dẫn xuất YouTube. Chỉ chia sẻ tài nguyên trong phạm vi đã được phép.
