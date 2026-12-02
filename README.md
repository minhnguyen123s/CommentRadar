# CommentRadar — Tuần 1–3 (thu thập & gán nhãn)

Phân loại cảm xúc bình luận YouTube tiếng Việt: 4 mô hình học máy cổ điển (Naive Bayes, SVM, Logistic Regression, Random Forest, TF-IDF) huấn luyện trên UIT-VSFC, kiểm tra trên bình luận YouTube **do người gán nhãn**.

**Cửa thoát tuần 3 (theo kế hoạch của thầy):** ≥ 600 bình luận YouTube do 2 người gán **độc lập**, kappa ≥ 0,6. Chưa đạt thì dừng lại sửa và chạy lại, không sang giai đoạn sau.

## Cài đặt
```bash
python -m venv .venv && source .venv/bin/activate      # Windows: .venv\Scripts\activate
pip install -r requirements.txt
python tests/test_pipeline.py                          # 3 dòng "OK" là mã chạy đúng
```

## Thứ tự làm (mỗi bước ghi kết quả vào Chương 3)

| Bước | Việc | Lệnh / sản phẩm |
|---|---|---|
| 1 | Chốt TLTK ≥ 5 nguồn, sửa tác giả [1] | `docs/references.md` → cập nhật đề cương |
| 2 | Tải UIT-VSFC, đặt vào `data/raw/uit_vsfc/` (xem hướng dẫn đầu file script), ghi điều khoản trang nguồn | `python scripts/01_prepare_uit_vsfc.py` → `reports/uit_vsfc_stats.md` |
| 3 | Tạo API key, chọn 15–20 video đa thể loại, điền `config/videos.csv`. **Chạy thử 1 video trước** | `python scripts/02_collect_youtube_comments.py --max-per-video 80` → `quota_log.csv` |
| 4 | Tìm **người gán B** và **người phân xử C** ngay (đây là điểm nghẽn thật) | — |
| 5 | Buổi hiệu chuẩn: A và B gán `calibration.csv` (sau bước 6), thảo luận chỗ khác nhau, bổ sung ví dụ vào rubric | `docs/labeling_protocol.md` |
| 6 | Lọc, tách 30 bình luận hiệu chuẩn, chọn mẫu ~700, tạo bảng gán nhãn | `python scripts/03_filter_and_sample.py --n 700` (ra thêm `data/labeling/calibration.csv`) rồi `python scripts/04_make_label_sheets.py` |
| 7 | A và B gán độc lập (ước ~15–20 giây/bình luận, 3–4 giờ mỗi người) | `data/labeling/annotator_A.csv`, `annotator_B.csv` |
| 8 | Tính kappa; nếu ≥ 0,6 chuyển ca bất đồng cho C | `python scripts/05_compute_kappa.py` → `reports/kappa_report.md` |
| 9 | C phân xử, khoá bộ nhãn | `python scripts/05_compute_kappa.py --finalize` → `data/processed/youtube_gold.csv` |

Từ 30 ngày sau lần thu thập đầu: `python scripts/02b_refresh_youtube_comments.py` (xem mục chính sách bên dưới).

## Ước lượng quota (số liệu từ tài liệu chính thức của Google)
- Mặc định 10.000 đơn vị/ngày/project; `commentThreads.list` = 1 đơn vị/request, tối đa 100 bình luận/request; `search.list` = 100 đơn vị (**không dùng**); đặt lại lúc 00:00 giờ Thái Bình Dương.
- 20 video × 80 bình luận = 1.600 bình luận ≈ 20–40 request ≈ **20–40 đơn vị** — quota không phải điểm nghẽn. Nếu hết quota giữa chừng, script dừng và giữ phần đã lấy; chạy lại hôm sau.

## ⚠️ Ba điểm trong điều khoản YouTube cần hỏi thầy trước khi thu thập hàng loạt
Đọc từ *YouTube API Services – Developer Policies* (cập nhật 15/10/2026). Đây là cách mình đọc, không phải tư vấn pháp lý:
1. **Giới hạn lưu 30 ngày (mục III.E.4.d):** dữ liệu công khai lấy bằng API key chỉ được lưu tạm tối đa 30 ngày dương lịch, sau đó phải xoá hoặc làm mới từ API. Đề tài giữ dữ liệu đến tuần 15 → script `02b` làm mới mỗi ≤ 30 ngày (bình luận bị xoá thì loại khỏi bộ nhãn) và xoá dữ liệu thô khi nộp bản cuối. Hỏi thầy xem khoa có hướng khác không (trang chính sách có nhắc *YouTube Researcher Program* cho người nghiên cứu — thử xem em có đủ điều kiện).
2. **Cấm cào dữ liệu (III.E.6, III.I.14):** chỉ dùng API chính thức. **Không dùng `youtube-comment-downloader`** hay công cụ cào tương tự. (Mình từng gợi ý nó làm phương án dự phòng khi hết quota — đó là gợi ý sai, cần gỡ khỏi bản GĐ0 nếu em đã nộp.) Dự phòng đúng: chia thu thập nhiều ngày.
3. **Dữ liệu dẫn xuất/gộp nhiều kênh (III.E.4.h, III.E.2):** nên hỏi thầy việc gán nhãn cảm xúc và so sánh bình luận từ nhiều kênh có vướng điều khoản không, và **không công khai bộ dữ liệu có văn bản bình luận** (kể cả trên GitHub) khi chưa được đồng ý.

## Quyền riêng tư
- Không lưu tên tài khoản/channel id/ảnh đại diện. File có `comment_id` (`comments_raw.csv`) đã `.gitignore`; các file xử lý chỉ dùng `uid` băm một chiều.
- Thư mục `data/labeling/` cũng `.gitignore` (chứa nội dung bình luận). Khi trích ví dụ vào báo cáo: chỉ trích văn bản, che mọi định danh.

## Cấu trúc
`scripts/` (01 → 05, 02b) · `docs/` (quy trình gán nhãn, TLTK) · `reports/` (thống kê, kappa) · `data/{raw,processed,labeling}` · `tests/`
