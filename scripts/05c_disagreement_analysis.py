"""Phân tích bất đồng giữa A và B (dùng cho Chương 3/4 và để sửa rubric nếu cần).

Chạy sau 05_compute_kappa.py:   python scripts/05c_disagreement_analysis.py
Đọc data/labeling/disagreements_full.csv (có nhãn cả hai người; KHÔNG gửi người phân xử) và annotator_A/B.csv.
Ghi reports/disagreement_analysis.md: phân bố nhãn từng người, các cặp bất đồng (A -> B), thẻ ghi chú đi kèm bất đồng,
và vài ví dụ cho mỗi cặp lớn nhất.
"""
from pathlib import Path

import pandas as pd

LAB = Path("data/labeling")


def read(p):
    d = pd.read_csv(p, encoding="utf-8-sig", dtype=str).fillna("")
    return d


def tags(s):
    return [t for t in str(s).split() if t]


def main():
    dis = read(LAB / "disagreements_full.csv")
    A, B = read(LAB / "annotator_A.csv"), read(LAB / "annotator_B.csv")
    top = LAB / "annotator_A_topup.csv"
    if top.exists():
        A = pd.concat([A, read(top)])
        B = pd.concat([B, read(LAB / "annotator_B_topup.csv")])
    L = ["# Phân tích bất đồng giữa A và B", "", f"- Tổng bình luận: {len(A)} | bất đồng: {len(dis)} ({len(dis) / len(A):.1%})", "",
         "## Phân bố nhãn từng người", "",
         pd.DataFrame({"A": A["label"].value_counts(), "B": B["label"].value_counts()}).fillna(0).astype(int).to_markdown(), ""]
    dis = dis.assign(pair=dis["label_A"] + " → " + dis["label_B"])
    pairs = dis["pair"].value_counts()
    L += ["## Các cặp bất đồng (A → B)", "", pairs.to_markdown(), ""]
    all_tags = pd.Series([t for n in pd.concat([dis["note_A"], dis["note_B"]]) for t in tags(n)]).value_counts()
    base_tags = pd.Series([t for n in pd.concat([A["note"], B["note"]]) for t in tags(n)]).value_counts()
    cmp_ = pd.DataFrame({"trong bất đồng": all_tags, "trên toàn bộ": base_tags}).fillna(0).astype(int)
    cmp_["tỷ lệ thẻ nằm trong bất đồng"] = (cmp_["trong bất đồng"] / cmp_["trên toàn bộ"].replace(0, pd.NA)).astype(float).round(2)
    L += ["## Thẻ ghi chú (so sánh trong bất đồng và toàn bộ; tính trên số lần gắn thẻ của cả hai người)", "", cmp_.to_markdown(), ""]
    L += ["## Ví dụ cho các cặp lớn nhất (tối đa 8 câu mỗi cặp)", ""]
    for pair in pairs.index[:3]:
        L += [f"### {pair} ({pairs[pair]} câu)", ""]
        for _, r in dis[dis["pair"] == pair].head(8).iterrows():
            L += [f"- \"{r['text_A'][:160]}\"  (A: {r['note_A'] or '-'} | B: {r['note_B'] or '-'})"]
        L += [""]
    L += ["> Dùng để: (1) mô tả giới hạn gán nhãn ở Chương 3; (2) kiểm tra xem bất đồng tập trung ở quy tắc nào của rubric "
          "(ví dụ ngưỡng của lớp neu); (3) phân tích lỗi mô hình theo nhóm ở Chương 4."]
    Path("reports").mkdir(exist_ok=True)
    out = "\n".join(L) + "\n"
    Path("reports/disagreement_analysis.md").write_text(out, encoding="utf-8")
    print(out)


if __name__ == "__main__":
    main()
