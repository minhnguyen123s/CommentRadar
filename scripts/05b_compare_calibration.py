"""Buổi hiệu chuẩn rubric: so sánh nhãn của A và B trên 30 bình luận hiệu chuẩn.

Chạy (sau khi cả hai đã điền cột label trong calibration_A.csv / calibration_B.csv):
    python scripts/05b_compare_calibration.py

Kết quả in ra màn hình và lưu vào reports/calibration_disagreements.md để dùng khi thảo luận.
Lưu ý: 30 bình luận là quá ít để tính kappa đáng tin; con số chỉ để tham khảo. Các bình luận hiệu chuẩn
KHÔNG dùng để tính kappa chính thức và không nằm trong bộ 700 bình luận chính.
"""
import sys
from pathlib import Path

import pandas as pd
from sklearn.metrics import cohen_kappa_score

LAB = Path("data/labeling")
VALID = ["pos", "neg", "neu", "unclear"]


def load(name):
    df = pd.read_csv(LAB / f"calibration_{name}.csv", encoding="utf-8-sig", dtype=str).fillna("")
    df["label"] = df["label"].str.strip().str.lower()
    empty = (df["label"] == "").sum()
    bad = (~df["label"].isin(VALID) & (df["label"] != "")).sum()
    if empty or bad:
        sys.exit(f"Người gán {name}: {empty} dòng chưa gán, {bad} dòng nhãn không hợp lệ (chỉ dùng {VALID}).")
    return df


def main():
    A, B = load("A"), load("B")
    m = A.merge(B, on="uid", suffixes=("_A", "_B"))
    if not (len(m) == len(A) == len(B)):
        sys.exit("Hai file hiệu chuẩn không cùng tập uid.")
    diff = m[m.label_A != m.label_B]
    agree = 1 - len(diff) / len(m)
    both3 = m[m.label_A.isin(["pos", "neg", "neu"]) & m.label_B.isin(["pos", "neg", "neu"])]
    kappa = cohen_kappa_score(both3.label_A, both3.label_B, labels=["pos", "neg", "neu"]) if len(both3) else float("nan")

    L = ["# Hiệu chuẩn rubric: A so với B", "",
         f"- Số bình luận: {len(m)}",
         f"- Độ đồng thuận thô (4 nhãn): {agree:.1%} ({len(m) - len(diff)}/{len(m)})",
         f"- Kappa 3 lớp (chỉ tham khảo, n = {len(both3)} quá nhỏ): {kappa:.2f}",
         f"- Số bình luận bất đồng: {len(diff)}", "",
         "## Các cặp nhãn bất đồng (A → B)", ""]
    pairs = (diff.label_A + " → " + diff.label_B).value_counts()
    L += [f"- {k}: {v}" for k, v in pairs.items()] or ["- (không có)"]
    L += ["", "## Chi tiết từng bình luận bất đồng (để thảo luận và bổ sung ví dụ vào rubric)", ""]
    for i, r in enumerate(diff.itertuples(), 1):
        text = r.text_A.replace("\n", " ")
        L += [f"**{i}.** \"{text}\"", f"   - A: `{r.label_A}` (note: {r.note_A or '-'}) | B: `{r.label_B}` (note: {r.note_B or '-'})", ""]
    L += ["## Gợi ý quyết định",
          "- Mỗi bất đồng: thống nhất nhãn đúng theo rubric, rồi hỏi 'rubric hiện có trả lời được chưa?'.",
          "- Nếu một kiểu bất đồng lặp lại (vd. giận chủ đề, emoji, mỉa mai) thì bổ sung quy tắc/ví dụ và ghi rubric v1.1.",
          "- Nếu sửa rubric thì nộp lại thầy; đồng thời dùng đúng một phiên bản cho cả A và B ở bước gán chính."]
    out = Path("reports/calibration_disagreements.md")
    out.parent.mkdir(exist_ok=True)
    out.write_text("\n".join(L) + "\n", encoding="utf-8")
    print("\n".join(L))


if __name__ == "__main__":
    main()
