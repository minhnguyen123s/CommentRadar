# Báo cáo lọc & chọn mẫu bình luận YouTube

- Bình luận thô: **1639**
- Loại (Bình luận rỗng): **2**; còn lại: **1637**
- Loại (Bình luận nhiều dòng): **83**; còn lại: **1554**
- Loại (Bình luận dài hơn 60 token): **48**; còn lại: **1506**
- Loại (Bình luận trùng sau chuẩn hóa): **34**; còn lại: **1472**
- Còn lại sau 4 bước lọc: **1472**
- Tách calibration: **30**
- Còn lại sau calibration: **1442**
- Ứng viên sau trần 60/video: **934**
- Không được chọn vào pool: **34**
- Pool được chọn: **900**
- Mẫu chính để gán nhãn A/B: **700**
- Mẫu dự phòng, chưa gán nhãn: **200**
- Seed: **42**

## Phân bố theo video trong pool 900

| video_id    |   count |
|:------------|--------:|
| Oa-mVxGS4cw |      60 |
| jrnGl43pQl8 |      60 |
| nWG_nEXA78I |      59 |
| -KlPVqlei0Y |      59 |
| pIkwhHgokdU |      58 |
| _6cxkKyBz8Y |      58 |
| wKEI9n_Xs5Q |      58 |
| 3t9jkDJ35Cw |      58 |
| R24W6lALFxs |      58 |
| EEOjEUSIbAw |      58 |
| jXcEXLF4P7U |      57 |
| cuH8QUARqQ0 |      57 |
| whTy6i5tcZc |      56 |
| 09vluHtbezc |      56 |
| cLsdMcc3rfg |      46 |
| dc47p_z1SSo |      42 |

## Phân bố theo video trong mẫu chính 700

| video_id    |   count |
|:------------|--------:|
| nWG_nEXA78I |      53 |
| -KlPVqlei0Y |      48 |
| EEOjEUSIbAw |      48 |
| wKEI9n_Xs5Q |      48 |
| Oa-mVxGS4cw |      46 |
| jrnGl43pQl8 |      45 |
| whTy6i5tcZc |      44 |
| 09vluHtbezc |      44 |
| R24W6lALFxs |      43 |
| pIkwhHgokdU |      43 |
| _6cxkKyBz8Y |      43 |
| 3t9jkDJ35Cw |      43 |
| cuH8QUARqQ0 |      42 |
| jXcEXLF4P7U |      41 |
| cLsdMcc3rfg |      38 |
| dc47p_z1SSo |      31 |

## Cờ gợi ý trong mẫu chính (không phải nhãn cảm xúc)

- flag_has_emoji: 147 (21.0%)
- flag_emoji_only: 9 (1.3%)
- flag_has_url_or_phone: 0 (0.0%)
- flag_very_short: 39 (5.6%)
- flag_no_diacritics: 43 (6.1%)

## Kiểm tra tính toàn vẹn

- Main 700 và reserve 200 không giao nhau theo UID: **ĐẠT**
- Hợp của main 700 và reserve 200 bằng pool 900: **ĐẠT**
- Calibration không giao với pool 900: **ĐẠT**

## Các file đầu ra

- `data/processed/youtube_pool_900.csv`
- `data/processed/youtube_sample.csv`
- `data/processed/youtube_reserve_200.csv`
- `data/labeling/calibration.csv`
- `reports/youtube_filter_counts.csv`
