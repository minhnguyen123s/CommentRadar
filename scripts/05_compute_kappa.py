"""Tuần 3: tính Cohen's kappa giữa hai người gán, xuất danh sách bất đồng cho người phân xử, và khoá bộ nhãn cuối.

Quy ước tính (chốt TRƯỚC khi gán, ghi trong docs/labeling_protocol.md):
  - Chỉ số chính: kappa trên 3 lớp (pos/neg/neu), chỉ với các bình luận mà CẢ HAI không gán 'unclear'.
  - Báo cáo thêm: tỷ lệ 'unclear', kappa khi coi 'unclear' là lớp thứ 4, độ đồng thuận thô, khoảng tin cậy bootstrap 95%.
  - Kappa tính trên NHÃN THÔ của hai người (trước phân xử).
  - Ngưỡng nghiệm thu: kappa >= 0,6.

Bước 1:  python scripts/05_compute_kappa.py
         -> reports/kappa_report.md + data/labeling/disagreements_for_adjudicator.csv (không có nhãn của A, B)
Bước 2 (sau khi người thứ 3 điền cột `label` trong file trên):
         python scripts/05_compute_kappa.py --finalize
         -> data/processed/youtube_gold.csv (nhãn cuối: 'agree' hoặc 'adjudicated')
"""
import argparse
import sys
from pathlib import Path

import numpy as np
import pandas as pd
from sklearn.metrics import cohen_kappa_score, confusion_matrix

LAB = Path("data/labeling")
VALID = ["pos", "neg", "neu", "unclear"]
THREE = ["pos", "neg", "neu"]
THRESHOLD = 0.6


def load(name):
    df = pd.read_csv(LAB / f"{name}.csv", encoding="utf-8-sig", dtype=str).fillna("")
    df["label"] = df["label"].str.strip().str.lower()
    return df


def bootstrap_ci(a, b, n=2000, seed=0):
    rng = np.random.default_rng(seed)
    a, b = np.asarray(a), np.asarray(b)
    ks = []
    for _ in range(n):
        idx = rng.integers(0, len(a), len(a))
        if len(set(a[idx])) < 2 and len(set(b[idx])) < 2:
            continue
        ks.append(cohen_kappa_score(a[idx], b[idx], labels=THREE))
    return float(np.percentile(ks, 2.5)), float(np.percentile(ks, 97.5))


def report():
    A, B = load("annotator_A"), load("annotator_B")
    for nm, d in (("A", A), ("B", B)):
        empty, bad = (d["label"] == "").sum(), (~d["label"].isin(VALID) & (d["label"] != "")).sum()
        if empty or bad:
            sys.exit(f"Người gán {nm}: {empty} dòng chưa gán, {bad} dòng nhãn không hợp lệ (chỉ {VALID}).")
    m = A.merge(B, on="uid", suffixes=("_A", "_B"))
    if not (len(m) == len(A) == len(B)):
        sys.exit("Hai file không cùng tập uid.")
    both = m[m.label_A.isin(THREE) & m.label_B.isin(THREE)]
    kappa = cohen_kappa_score(both.label_A, both.label_B, labels=THREE)
    lo, hi = bootstrap_ci(both.label_A, both.label_B)
    k4 = cohen_kappa_score(m.label_A, m.label_B, labels=VALID)
    agree = (both.label_A == both.label_B).mean()
    cm = pd.DataFrame(confusion_matrix(both.label_A, both.label_B, labels=THREE),
                      index=[f"A:{x}" for x in THREE], columns=[f"B:{x}" for x in THREE])
    unclear_rate = ((m.label_A == "unclear") | (m.label_B == "unclear")).mean()
    verdict = "ĐẠT" if kappa >= THRESHOLD else "CHƯA ĐẠT — rà soát rubric, gán lại phần bất đồng"

    dis = m[(m.label_A != m.label_B)]
    for_adj = dis[["uid", "text_A"]].rename(columns={"text_A": "text"}).assign(label="", note="")
    for_adj.to_csv(LAB / "disagreements_for_adjudicator.csv", index=False, encoding="utf-8-sig")
    dis.to_csv(LAB / "disagreements_full.csv", index=False, encoding="utf-8-sig")  # để bạn phân tích; KHÔNG gửi người phân xử

    L = ["# Báo cáo độ đồng thuận (Cohen's kappa)", "",
         f"- Tổng số bình luận được gán: **{len(m)}**",
         f"- Số bình luận cả hai đều gán 3 lớp (dùng tính kappa chính): **{len(both)}**",
         f"- Tỷ lệ có ít nhất một người gán 'unclear': {unclear_rate:.1%}",
         f"- Độ đồng thuận thô (3 lớp): {agree:.1%}",
         f"- **Cohen's kappa (3 lớp): {kappa:.3f}** (khoảng tin cậy bootstrap 95%: {lo:.3f} – {hi:.3f})",
         f"- Kappa khi coi 'unclear' là lớp thứ 4: {k4:.3f}",
         f"- Ngưỡng nghiệm thu {THRESHOLD}: **{verdict}**",
         f"- Số bình luận bất đồng (kể cả liên quan 'unclear'): {len(dis)} -> chuyển người thứ 3 phân xử", "",
         "## Ma trận nhầm lẫn (A theo hàng, B theo cột)", "", cm.to_markdown(), "",
         "> Ghi kết quả này + quy trình vào Chương 3. Không đổi định nghĩa nhãn/ngưỡng sau khi đã xem kết quả."]
    (Path("reports") / "kappa_report.md").write_text("\n".join(L) + "\n", encoding="utf-8")
    print("\n".join(L))


def finalize():
    A, B = load("annotator_A"), load("annotator_B")
    m = A.merge(B, on="uid", suffixes=("_A", "_B"))
    adj = load_adj()
    agree = m[m.label_A == m.label_B][["uid", "text_A", "label_A"]].rename(
        columns={"text_A": "text", "label_A": "label"}).assign(source="agree")
    ad = adj[["uid", "text", "label"]].assign(source="adjudicated")
    gold = pd.concat([agree, ad], ignore_index=True)
    n_unclear = int((gold.label == "unclear").sum())
    gold = gold[gold.label.isin(THREE)]
    meta = pd.read_csv("data/processed/youtube_sample.csv", dtype=str)[["uid", "video_id"]]
    gold = gold.merge(meta, on="uid", how="left")
    gold.to_csv("data/processed/youtube_gold.csv", index=False, encoding="utf-8")
    print(f"Bộ nhãn cuối: {len(gold)} bình luận (loại {n_unclear} 'unclear'); "
          f"{(gold.source == 'adjudicated').sum()} do người thứ 3 phân xử.")
    print(gold["label"].value_counts().to_string())
    if len(gold) < 600:
        print("\nCẢNH BÁO: dưới 600 bình luận có nhãn. Gán thêm mẫu (tăng --n ở bước 03) hoặc ghi rõ lý do hạ số lượng.")


def load_adj():
    adj = load("disagreements_for_adjudicator")
    if (adj["label"] == "").any() or (~adj["label"].isin(VALID)).any():
        sys.exit("Người phân xử chưa điền đủ cột label hợp lệ.")
    return adj


if __name__ == "__main__":
    ap = argparse.ArgumentParser()
    ap.add_argument("--finalize", action="store_true")
    finalize() if ap.parse_args().finalize else report()
