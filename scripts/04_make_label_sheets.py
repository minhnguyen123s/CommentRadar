"""Tuần 3: tạo bảng gán nhãn riêng cho từng người gán (A, B). Người thứ 3 (phân xử) nhận file khác ở bước 05.

- Mỗi người nhận cùng tập bình luận nhưng THỨ TỰ KHÁC NHAU (giảm hiệu ứng thứ tự), chỉ có cột: uid, text, label, note.
- Không có cờ gợi ý, không có video/lượt thích -> tránh làm lệch phán đoán.
- Nhãn hợp lệ: pos | neg | neu | unclear  (định nghĩa trong docs/labeling_protocol.md)

Chạy: python scripts/04_make_label_sheets.py
Sau đó gửi từng file cho từng người; hai người KHÔNG trao đổi trong lúc gán.
"""
from pathlib import Path
import pandas as pd

SRC = Path("data/processed/youtube_sample.csv")
OUT = Path("data/labeling")

df = pd.read_csv(SRC)[["uid", "text"]]
for name, seed in (("annotator_A", 101), ("annotator_B", 202)):
    sheet = df.sample(frac=1, random_state=seed).reset_index(drop=True)
    sheet["label"] = ""
    sheet["note"] = ""
    sheet.to_csv(OUT / f"{name}.csv", index=False, encoding="utf-8-sig")  # utf-8-sig để Excel mở đúng tiếng Việt
    print(f"Đã tạo {OUT / f'{name}.csv'} ({len(sheet)} dòng)")
