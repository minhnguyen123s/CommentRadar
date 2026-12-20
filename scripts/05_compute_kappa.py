"""Tính Cohen's kappa giữa hai người gán, xuất danh sách bất đồng cho người phân xử, và khoá bộ nhãn cuối.

Quy ước tính (chốt TRƯỚC khi gán, ghi trong rubric):
  - Kappa 3 lớp (pos/neg/neu), chỉ với bình luận mà CẢ HAI không gán 'unclear'  -> chỉ số nghiệm thu (>= 0,6).
  - Kappa 4 lớp (coi 'unclear' là lớp thứ 4), trên mọi bình luận.
  - Cả hai kèm khoảng tin cậy bootstrap 95%; kèm tỷ lệ unclear của từng người và của cặp.
  - Kappa tính trên NHÃN THÔ của hai người (trước phân xử).
  - Nếu có lô bổ sung (annotator_X_topup.csv) thì được gộp tự động vào lô chính.

Bước 1:  python scripts/05_compute_kappa.py
         -> reports/kappa_report.md + data/labeling/disagreements_for_adjudicator.csv (KHÔNG có nhãn của A, B)
Bước 2 (sau khi người thứ 3 điền cột `label`):
         python scripts/05_compute_kappa.py --finalize
         -> data/processed/youtube_gold.csv (nhãn cuối: 'agree' hoặc 'adjudicated')

An toàn: nếu file phân xử đã có nhãn của người thứ 3, bước 1 KHÔNG ghi đè; các bất đồng mới (vd. từ lô bổ sung)
được ghi sang disagreements_for_adjudicator_round2.csv.
"""
import argparse
import sys
import warnings
from pathlib import Path

import numpy as np
import pandas as pd
from sklearn.metrics import cohen_kappa_score, confusion_matrix

LAB = Path("data/labeling")
VALID = ["pos", "neg", "neu", "unclear"]
THREE = ["pos", "neg", "neu"]
THRESHOLD = 0.6
ADJ = LAB / "disagreements_for_adjudicator.csv"
ADJ2 = LAB / "disagreements_for_adjudicator_round2.csv"


def read(path):
    df = pd.read_csv(path, encoding="utf-8-sig", dtype=str).fillna("")
    df["label"] = df["label"].str.strip().str.lower()
    return df


def load(name):
    """Lô chính + (nếu có) lô bổ sung của một người gán."""
    main = read(LAB / f"annotator_{name}.csv")
    top = LAB / f"annotator_{name}_topup.csv"
    parts = [main]
    if top.exists():
        parts.append(read(top))
    df = pd.concat(parts, ignore_index=True)
    return df, len(main), (len(parts[1]) if len(parts) > 1 else 0)


def validate(name, d):
    empty, bad = (d["label"] == "").sum(), (~d["label"].isin(VALID) & (d["label"] != "")).sum()
    if empty or bad:
        sys.exit(f"Người gán {name}: {empty} dòng chưa gán, {bad} dòng nhãn không hợp lệ (chỉ {VALID}).")


def kappa(a, b, labels):
    with warnings.catch_warnings():
        warnings.simplefilter("ignore")
        return cohen_kappa_score(a, b, labels=labels)


def bootstrap_ci(a, b, labels, n=2000, seed=0):
    rng = np.random.default_rng(seed)
    a, b = np.asarray(a), np.asarray(b)
    ks = []
    for _ in range(n):
        idx = rng.integers(0, len(a), len(a))
        k = kappa(a[idx], b[idx], labels)
        if not np.isnan(k):
            ks.append(k)
    return (float(np.percentile(ks, 2.5)), float(np.percentile(ks, 97.5))) if ks else (float("nan"), float("nan"))


def adjudicated():
    parts = []
    for f in (ADJ, ADJ2):
        if f.exists():
            d = read(f)
            parts.append(d[d["label"] != ""])
    return pd.concat(parts, ignore_index=True) if parts else pd.DataFrame(columns=["uid", "text", "label", "note"])


def report():
    A, nA1, nA2 = load("A")
    B, nB1, nB2 = load("B")
    validate("A", A)
    validate("B", B)
    m = A.merge(B, on="uid", suffixes=("_A", "_B"))
    if not (len(m) == len(A) == len(B)):
        sys.exit("Hai file không cùng tập uid (kiểm tra có sắp xếp lại/sửa uid, hoặc thiếu lô bổ sung của một người).")
    both = m[m.label_A.isin(THREE) & m.label_B.isin(THREE)]
    k3 = kappa(both.label_A, both.label_B, THREE)
    lo3, hi3 = bootstrap_ci(both.label_A, both.label_B, THREE)
    k4 = kappa(m.label_A, m.label_B, VALID)
    lo4, hi4 = bootstrap_ci(m.label_A, m.label_B, VALID)
    agree3 = (both.label_A == both.label_B).mean()
    agree4 = (m.label_A == m.label_B).mean()
    cm3 = pd.DataFrame(confusion_matrix(both.label_A, both.label_B, labels=THREE),
                       index=[f"A:{x}" for x in THREE], columns=[f"B:{x}" for x in THREE])
    cm4 = pd.DataFrame(confusion_matrix(m.label_A, m.label_B, labels=VALID),
                       index=[f"A:{x}" for x in VALID], columns=[f"B:{x}" for x in VALID])
    uA, uB = (m.label_A == "unclear").mean(), (m.label_B == "unclear").mean()
    u_any = ((m.label_A == "unclear") | (m.label_B == "unclear")).mean()
    u_both = ((m.label_A == "unclear") & (m.label_B == "unclear")).mean()
    verdict = "ĐẠT" if k3 >= THRESHOLD else "CHƯA ĐẠT — rà rubric, gán lại phần bất đồng"

    dis = m[m.label_A != m.label_B]
    done = adjudicated()
    todo = dis[~dis.uid.isin(done.uid)]
    out = todo[["uid", "text_A"]].rename(columns={"text_A": "text"}).assign(label="", note="")
    if ADJ.exists() and (read(ADJ)["label"] != "").any():
        target = ADJ2
        note = f"File {ADJ.name} đã có nhãn phân xử nên KHÔNG bị ghi đè; {len(todo)} bất đồng mới ghi vào {ADJ2.name}."
    else:
        target, note = ADJ, f"{len(todo)} bất đồng ghi vào {ADJ.name}."
    out.to_csv(target, index=False, encoding="utf-8-sig")
    dis.to_csv(LAB / "disagreements_full.csv", index=False, encoding="utf-8-sig")  # để bạn phân tích; KHÔNG gửi người phân xử

    L = ["# Báo cáo độ đồng thuận (Cohen's kappa)", "",
         f"- Tổng số bình luận được gán: **{len(m)}** (lô chính A/B: {nA1}/{nB1}; lô bổ sung A/B: {nA2}/{nB2})",
         f"- Số bình luận cả hai đều gán 3 lớp (cơ sở kappa 3 lớp): **{len(both)}**", "",
         f"## Chỉ số chính (nghiệm thu)", "",
         f"- **Kappa 3 lớp: {k3:.3f}** (khoảng tin cậy bootstrap 95%: {lo3:.3f} – {hi3:.3f}); độ đồng thuận thô: {agree3:.1%}",
         f"- Ngưỡng nghiệm thu {THRESHOLD} (áp dụng cho kappa 3 lớp): **{verdict}**", "",
         "## Chỉ số bổ sung", "",
         f"- **Kappa 4 lớp** (unclear là lớp thứ 4): **{k4:.3f}** (khoảng tin cậy 95%: {lo4:.3f} – {hi4:.3f}); độ đồng thuận thô: {agree4:.1%}",
         f"- Tỷ lệ unclear: A {uA:.1%} | B {uB:.1%} | ít nhất một người {u_any:.1%} | cả hai {u_both:.1%}",
         f"- Số bình luận bất đồng (4 nhãn): {len(dis)} ({len(dis) / len(m):.1%}). {note}", "",
         "## Ma trận nhầm lẫn 3 lớp (A theo hàng, B theo cột)", "", cm3.to_markdown(), "",
         "## Ma trận nhầm lẫn 4 lớp", "", cm4.to_markdown(), "",
         "> Ghi kết quả này + quy trình vào Chương 3. Không đổi định nghĩa nhãn/ngưỡng sau khi đã xem kết quả."]
    (Path("reports") / "kappa_report.md").write_text("\n".join(L) + "\n", encoding="utf-8")
    print("\n".join(L))


def finalize():
    A, _, _ = load("A")
    B, _, _ = load("B")
    validate("A", A)
    validate("B", B)
    m = A.merge(B, on="uid", suffixes=("_A", "_B"))
    adj = adjudicated()
    dis = m[m.label_A != m.label_B]
    missing = dis[~dis.uid.isin(adj.uid)]
    if len(missing):
        sys.exit(f"Còn {len(missing)} bình luận bất đồng chưa được người thứ 3 điền nhãn "
                 f"(xem {ADJ.name} / {ADJ2.name}).")
    agree = m[m.label_A == m.label_B][["uid", "text_A", "label_A"]].rename(
        columns={"text_A": "text", "label_A": "label"}).assign(source="agree")
    ad = adj[adj.uid.isin(dis.uid)][["uid", "text", "label"]].assign(source="adjudicated")
    gold = pd.concat([agree, ad], ignore_index=True)
    n_unclear = int((gold.label == "unclear").sum())
    gold = gold[gold.label.isin(THREE)]
    metas = [pd.read_csv("data/processed/youtube_sample.csv", dtype=str)[["uid", "video_id"]]]
    topf = Path("data/processed/youtube_topup.csv")
    if topf.exists():
        metas.append(pd.read_csv(topf, dtype=str)[["uid", "video_id"]])
    gold = gold.merge(pd.concat(metas).drop_duplicates("uid"), on="uid", how="left")
    gold.to_csv("data/processed/youtube_gold.csv", index=False, encoding="utf-8")
    print(f"Bộ nhãn cuối: {len(gold)} bình luận (loại {n_unclear} 'unclear'); "
          f"{(gold.source == 'adjudicated').sum()} do người thứ 3 phân xử.")
    print(gold["label"].value_counts().to_string())
    if len(gold) < 600:
        has_topup = Path("data/processed/youtube_topup.csv").exists() and not (LAB / "annotator_A_topup.csv").exists()
        print("\nCẢNH BÁO: dưới 600 bình luận có nhãn."
              + (" Pool dự trữ đã đóng băng: chạy `python scripts/04_make_label_sheets.py --topup` để tạo bảng gán lô bổ sung, "
                 "A và B gán, rồi chạy lại bước 1 và --finalize." if has_topup else
                 " Nếu chưa đóng băng pool dự trữ: chạy `python scripts/03_filter_and_sample.py --topup 200`, rồi 04 --topup."))


if __name__ == "__main__":
    ap = argparse.ArgumentParser()
    ap.add_argument("--finalize", action="store_true")
    finalize() if ap.parse_args().finalize else report()
