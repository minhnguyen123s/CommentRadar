"""Tạo bảng gán nhãn riêng cho từng người gán (A, B). Người thứ 3 (phân xử) nhận file khác ở bước 05.

- Mỗi người nhận cùng tập bình luận nhưng THỨ TỰ KHÁC NHAU (giảm hiệu ứng thứ tự), chỉ có cột: uid, text, label, note.
- Không có cờ gợi ý, không có video/lượt thích -> tránh làm lệch phán đoán.
- Nhãn hợp lệ: pos | neg | neu | unclear  (định nghĩa trong rubric)
- KHÔNG ghi đè file đã tồn tại (tránh mất nhãn đang gán); thêm --force nếu thật sự muốn tạo lại.

Lô chính:        python scripts/04_make_label_sheets.py
Lô bổ sung:      python scripts/04_make_label_sheets.py --topup    (sau khi chạy 03 --topup 200)
                 -> annotator_A_topup.csv, annotator_B_topup.csv (05_compute_kappa.py tự gộp vào lô chính)
Hai người KHÔNG trao đổi trong lúc gán.
"""
import argparse
from pathlib import Path

import pandas as pd

OUT = Path("data/labeling")


def write(df, path, seed, force):
    if path.exists() and not force:
        print(f"BỎ QUA {path} (đã tồn tại, có thể đang gán dở). Dùng --force nếu thật sự muốn tạo lại.")
        return
    sheet = df.sample(frac=1, random_state=seed).reset_index(drop=True)
    if "label" not in sheet:
        sheet["label"] = ""
    if "note" not in sheet:
        sheet["note"] = ""
    sheet[["uid", "text", "label", "note"]].to_csv(path, index=False, encoding="utf-8-sig")  # utf-8-sig: Excel mở đúng tiếng Việt
    print(f"Đã tạo {path} ({len(sheet)} dòng)")


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--topup", action="store_true")
    ap.add_argument("--force", action="store_true")
    a = ap.parse_args()
    OUT.mkdir(parents=True, exist_ok=True)

    if a.topup:
        df = pd.read_csv("data/processed/youtube_topup.csv", dtype={"uid": str})[["uid", "text"]]
        write(df, OUT / "annotator_A_topup.csv", 301, a.force)
        write(df, OUT / "annotator_B_topup.csv", 302, a.force)
        return

    df = pd.read_csv("data/processed/youtube_sample.csv", dtype={"uid": str})[["uid", "text"]]
    write(df, OUT / "annotator_A.csv", 101, a.force)
    write(df, OUT / "annotator_B.csv", 202, a.force)
    cal = OUT / "calibration.csv"
    if cal.exists():
        c = pd.read_csv(cal, encoding="utf-8-sig", dtype=str).fillna("")
        write(c, OUT / "calibration_A.csv", 101, a.force)
        write(c, OUT / "calibration_B.csv", 202, a.force)


if __name__ == "__main__":
    main()
