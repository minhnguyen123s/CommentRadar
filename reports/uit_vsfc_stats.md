# Thống kê UIT-VSFC

Tổng số mẫu: **16,175**

| split | số mẫu | neg | neu | pos | tỷ lệ neu | độ dài TB (token) |
|---|---|---|---|---|---|---|
| train | 11,426 | 5,325 (46.6%) | 458 (4.0%) | 5,643 (49.4%) | 4.0% | 14.3 |
| dev | 1,583 | 705 (44.5%) | 73 (4.6%) | 805 (50.9%) | 4.6% | 13.7 |
| test | 3,166 | 1,409 (44.5%) | 167 (5.3%) | 1,590 (50.2%) | 5.3% | 14.2 |
| ALL | 16,175 | 7,439 (46.0%) | 698 (4.3%) | 8,038 (49.7%) | 4.3% | 14.2 |

## Trùng lặp

- Câu trùng nguyên văn trong cùng split: {'dev': 0, 'test': 0, 'train': 1}
- Số mẫu dev/test có câu trùng với train: {'dev': 0, 'test': 0}

> Ghi các con số này vào Chương 3 (mục dữ liệu). Nếu số trùng train↔test đáng kể,
> báo cáo thêm kết quả sau khi loại các mẫu trùng khỏi test.

## Giấy phép / điều khoản

- Ghi lại nguyên văn điều khoản sử dụng trên trang nguồn bạn tải (UIT NLP Group / Hugging Face) và ngày truy cập.
- Trích dẫn bài báo gốc (xem docs/references.md, mục [1]).
