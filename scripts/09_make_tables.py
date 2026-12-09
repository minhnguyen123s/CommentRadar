"""Tạo các bảng kết quả cho Chương 4 từ results/experiments.csv và results/predictions.csv.

Bảng 1: UIT-VSFC test (train/test cùng bộ).  Bảng 2: YouTube nhãn người (train UIT-VSFC -> test YouTube).
Bảng 3: độ sụt Bảng 1 -> Bảng 2 (câu hỏi nghiên cứu về lệch phân bố), kèm khoảng tin cậy bootstrap 95% của F1-macro trên YouTube.
Bảng 4: F1 theo lớp trên YouTube. Phụ lục: ma trận nhầm lẫn trên YouTube.
Chạy: python scripts/09_make_tables.py [--config-id underthesea-tc-word]
Mean ± std tính trên các seed (std mẫu, ddof=1; mô hình/baseline tất định chỉ có 1 hoặc các seed giống nhau nên std = 0).
"""
import argparse
import sys
from pathlib import Path

import numpy as np
import pandas as pd
from sklearn.metrics import confusion_matrix

sys.path.insert(0, str(Path(__file__).resolve().parent))
import common as C  # noqa: E402

ORDER = ["dummy_most_frequent", "dummy_stratified", "lexicon_builtin", "lexicon_external", "visobert_offtheshelf", "naive_bayes", "linear_svm", "logreg", "random_forest"]
LABEL_VN = {"dummy_most_frequent": "Dummy: luôn đoán lớp đa số", "dummy_stratified": "Dummy: ngẫu nhiên theo tỷ lệ lớp",
            "lexicon_builtin": "Baseline: từ điển (tự xây)", "lexicon_external": "Baseline: từ điển (ngoài)",
            "visobert_offtheshelf": "Baseline: ViSoBERT có sẵn *", "naive_bayes": "Naive Bayes", "linear_svm": "SVM tuyến tính",
            "logreg": "Logistic Regression", "random_forest": "Random Forest"}


def ms(x, d=3):
    return f"{x.mean():.{d}f} ± {x.std(ddof=1) if len(x) > 1 else 0:.{d}f}"


def pick(df, cfg):
    """4 mô hình: đúng config_id; baseline: giữ nguyên."""
    base = df["model"].isin(["lexicon_builtin", "lexicon_external", "visobert_offtheshelf"]) | df["model"].str.startswith("dummy_")
    return df[base | (df["config_id"] == cfg)]


def table(df, eval_set):
    d = df[df["eval_set"] == eval_set]
    rows = []
    for m in ORDER:
        g = d[d["model"] == m]
        if g.empty:
            continue
        rows.append([LABEL_VN[m], ms(g["accuracy"]), ms(g["f1_macro"]), f"{g['f1_pos'].mean():.3f}", f"{g['f1_neg'].mean():.3f}",
                     f"{g['f1_neu'].mean():.3f}", f"{len(g)}"])
    return pd.DataFrame(rows, columns=["Mô hình", "Accuracy", "F1-macro", "F1 pos", "F1 neg", "F1 neu", "Số seed"])


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--config-id", default="underthesea-tc-word")
    a = ap.parse_args()
    if not C.EXPERIMENTS.exists():
        sys.exit("Chưa có results/experiments.csv. Chạy 06, 07, 08 trước.")
    ex = pd.read_csv(C.EXPERIMENTS, keep_default_na=False)
    bad = C.check_integrity(ex)
    if len(bad):
        sys.exit(f"results/experiments.csv bị lệch cột ở {len(bad)} dòng (mô hình: {sorted(bad['model'].unique())}). "
                 "Chạy: python scripts/fix_results_schema.py  rồi chạy lại 09.")
    sel = pick(ex, a.config_id)
    if sel[sel["model"].isin(["naive_bayes", "linear_svm", "logreg", "random_forest"])].empty:
        sys.exit(f"Không có kết quả 4 mô hình cho config {a.config_id}. Cấu hình đang có: {sorted(ex['config_id'].unique())}")
    pred = pd.read_csv(C.PREDICTIONS, keep_default_na=False) if C.PREDICTIONS.exists() else None

    out = ["# Bảng kết quả", "", f"Cấu hình 4 mô hình: `{a.config_id}`. Tất cả mô hình học máy chỉ huấn luyện trên UIT-VSFC train; "
           "bộ YouTube nhãn người chỉ dùng để đánh giá.", ""]
    out += ["## Bảng 1. UIT-VSFC (test)", "", table(sel, "uit_test").to_markdown(index=False), "",
            "## Bảng 2. YouTube nhãn người (huấn luyện trên UIT-VSFC)", "", table(sel, "youtube_gold").to_markdown(index=False), ""]

    # Bảng 3: độ sụt
    rows = []
    for m in ORDER:
        a1 = sel[(sel["model"] == m) & (sel["eval_set"] == "uit_test")]
        a2 = sel[(sel["model"] == m) & (sel["eval_set"] == "youtube_gold")]
        if a1.empty or a2.empty:
            continue
        f1, f2 = a1["f1_macro"].mean(), a2["f1_macro"].mean()
        ci = ""
        if pred is not None:
            p = pred[(pred["model"] == m) & (pred["eval_set"] == "youtube_gold") & (pred["seed"] == pred[(pred["model"] == m) & (pred["eval_set"] == "youtube_gold")]["seed"].min())]
            if m in {"naive_bayes", "linear_svm", "logreg", "random_forest"}:
                p = p[p["config_id"] == a.config_id]
            if len(p):
                lo, hi = C.bootstrap_f1_macro_ci(p["y_true"], p["y_pred"])
                ci = f"[{lo:.3f}; {hi:.3f}]"
        rows.append([LABEL_VN[m], f"{f1:.3f}", f"{f2:.3f}", f"{f2 - f1:+.3f}", f"{(f2 - f1) / f1 * 100:+.1f}%",
                     f"{a2['accuracy'].mean() - a1['accuracy'].mean():+.3f}", ci])
    out += ["## Bảng 3. Độ sụt khi chuyển từ UIT-VSFC sang YouTube (câu hỏi nghiên cứu lệch phân bố)", "",
            pd.DataFrame(rows, columns=["Mô hình", "F1-macro UIT-VSFC", "F1-macro YouTube", "Δ F1-macro", "Δ tương đối",
                                        "Δ accuracy", "CI 95% F1-macro YouTube (seed nhỏ nhất)"]).to_markdown(index=False), ""]

    # Bảng 4: F1 theo lớp trên YouTube + hỗ trợ
    yt = sel[sel["eval_set"] == "youtube_gold"]
    if len(yt):
        sup = yt.iloc[0]
        out += ["## Bảng 4. F1 theo lớp trên YouTube nhãn người", "",
                f"Số mẫu theo lớp: pos {int(sup['support_pos'])}, neg {int(sup['support_neg'])}, neu {int(sup['support_neu'])} (tổng {int(sup['n'])}).", "",
                table(sel, "youtube_gold")[["Mô hình", "F1 pos", "F1 neg", "F1 neu"]].to_markdown(index=False), ""]

    # Phụ lục: ma trận nhầm lẫn
    if pred is not None:
        out += ["## Phụ lục. Ma trận nhầm lẫn trên YouTube nhãn người (hàng: nhãn người, cột: dự đoán; seed nhỏ nhất)", ""]
        for m in ORDER:
            p = pred[(pred["model"] == m) & (pred["eval_set"] == "youtube_gold")]
            if m in {"naive_bayes", "linear_svm", "logreg", "random_forest"}:
                p = p[p["config_id"] == a.config_id]
            if p.empty:
                continue
            p = p[p["seed"] == p["seed"].min()]
            cm = pd.DataFrame(confusion_matrix(p["y_true"], p["y_pred"], labels=C.LABELS),
                              index=[f"nhãn:{x}" for x in C.LABELS], columns=[f"dự đoán:{x}" for x in C.LABELS])
            out += [f"**{LABEL_VN[m]}**", "", cm.to_markdown(), ""]

    out += ["---",
            "\\* ViSoBERT có sẵn (`visobert_offtheshelf`): theo thẻ mô hình, mô hình đã được fine-tune trên nhiều bộ dữ liệu, trong đó có UIT-VSFC. "
            "Vì vậy trên Bảng 1 (UIT-VSFC) nó **không phải zero-shot**, và điểm cao phản ánh việc đã học bộ này. "
            "Trên Bảng 2 (YouTube nhãn người) mô hình được đánh giá trực tiếp, không fine-tune thêm trên nhãn của đồ án: "
            "có thể mô tả là đánh giá zero-shot theo miền đích (không dùng nhãn YouTube) hay cross-domain transfer; "
            "không có nghĩa là mô hình chưa từng thấy dữ liệu mạng xã hội khác khi được fine-tune.",
            "Dummy: bộ phân loại không học từ nội dung văn bản; dùng làm đáy so sánh (đặc biệt khi lớp mất cân bằng)."]
    text = "\n".join(out) + "\n"
    (C.RESULTS / "tables.md").write_text(text, encoding="utf-8")
    print(text)


if __name__ == "__main__":
    main()
