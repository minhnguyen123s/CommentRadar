"""Tuần 6–7 / 8–11: huấn luyện 4 mô hình học máy cổ điển trên UIT-VSFC (TF-IDF), chọn tham số trên dev,
rồi đánh giá MỘT LẦN trên (i) test của UIT-VSFC và (ii) bộ YouTube nhãn người.

Mô hình: Naive Bayes, SVM tuyến tính, Logistic Regression, Random Forest (cùng đặc trưng TF-IDF, cùng tiền xử lý).
Quy tắc cứng (khớp kế hoạch của thầy):
  - Huấn luyện CHỈ trên UIT-VSFC train. Bộ YouTube nhãn người chỉ để đánh giá, không dùng để huấn luyện hay chọn tham số.
  - Chọn tham số trên UIT-VSFC dev (chỉ số F1-macro, seed 0). Test chỉ chạy một lần cho mỗi cấu hình.
  - >= 3 seed (mặc định 0 1 2); báo cáo mean ± std ở 09_make_tables.py.
  - Mỗi cấu hình (tokenizer, teencode, char n-gram) có config_id riêng; chạy lại cấu hình cũ bị chặn trừ khi --force.

Chạy thử không đụng test (chỉ tuning trên dev):   python scripts/06_train_eval_models.py --dry-run
Chạy chính thức:                                  python scripts/06_train_eval_models.py
Đối chiếu tách từ whitespace:                     python scripts/06_train_eval_models.py --tokenizer whitespace
Kết quả: results/experiments.csv, results/predictions.csv, results/config_chosen_<config_id>.json
"""
import argparse
import json
import sys
from pathlib import Path

import numpy as np
import pandas as pd
from sklearn.ensemble import RandomForestClassifier
from sklearn.feature_extraction.text import TfidfVectorizer
from sklearn.linear_model import LogisticRegression
from sklearn.metrics import f1_score
from sklearn.naive_bayes import MultinomialNB
from sklearn.pipeline import FeatureUnion
from sklearn.svm import LinearSVC

sys.path.insert(0, str(Path(__file__).resolve().parent))
import common as C  # noqa: E402

TOKEN_PATTERN = r"(?u)\b\w+\b|[^\w\s]"   # giữ emoji và dấu câu làm token

GRIDS = {
    "naive_bayes": (lambda p, seed: MultinomialNB(alpha=p["alpha"]),
                    [{"alpha": a} for a in (0.1, 0.3, 1.0)]),
    "linear_svm": (lambda p, seed: LinearSVC(C=p["C"], class_weight=p["cw"], random_state=seed, max_iter=5000),
                   [{"C": c, "cw": cw} for c in (0.1, 0.3, 1.0, 3.0) for cw in (None, "balanced")]),
    "logreg": (lambda p, seed: LogisticRegression(C=p["C"], class_weight=p["cw"], max_iter=3000, random_state=seed),
               [{"C": c, "cw": cw} for c in (1.0, 3.0, 10.0, 30.0) for cw in (None, "balanced")]),
    "random_forest": (lambda p, seed: RandomForestClassifier(n_estimators=p["trees"], min_samples_leaf=p["leaf"],
                                                             class_weight=p["cw"], n_jobs=-1, random_state=seed),
                      [{"trees": 300, "leaf": l, "cw": cw} for l in (1, 2) for cw in (None, "balanced_subsample")]),
}


def make_vectorizer(char, max_features):
    word = TfidfVectorizer(ngram_range=(1, 2), min_df=2, max_features=max_features, sublinear_tf=True,
                           token_pattern=TOKEN_PATTERN, lowercase=False)
    if not char:
        return word
    chars = TfidfVectorizer(analyzer="char_wb", ngram_range=(2, 5), min_df=3, max_features=max_features,
                            sublinear_tf=True, lowercase=False)
    return FeatureUnion([("word", word), ("char", chars)])


def config_id_of(a):
    return f"{a.tokenizer}-{'tc' if a.teencode == 'on' else 'notc'}-{'char' if a.char_ngrams else 'word'}"


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--tokenizer", choices=["underthesea", "whitespace"], default="underthesea")
    ap.add_argument("--teencode", choices=["on", "off"], default="on")
    ap.add_argument("--char-ngrams", action="store_true", help="thêm TF-IDF char n-gram (giúp với teencode)")
    ap.add_argument("--seeds", type=int, nargs="+", default=[0, 1, 2])
    ap.add_argument("--max-features", type=int, default=30000)
    ap.add_argument("--models", nargs="+", default=list(GRIDS), choices=list(GRIDS))
    ap.add_argument("--dry-run", action="store_true", help="chỉ tuning trên dev, KHÔNG chạm test/YouTube, không ghi kết quả")
    ap.add_argument("--force", action="store_true")
    a = ap.parse_args()
    cid = config_id_of(a)

    if not a.dry_run and not a.force:
        done = [m for m in a.models if C.already_run(m, cid)]
        if done:
            sys.exit(f"Đã có kết quả test cho {done} ở cấu hình {cid}. Nguyên tắc: test chỉ chạy một lần mỗi cấu hình. "
                     "Dùng cấu hình khác, hoặc --force nếu thật sự phải chạy lại (và ghi lý do).")

    tr, dv, te = C.load_uit("train"), C.load_uit("dev"), C.load_uit("test")
    yt = None if a.dry_run else C.load_youtube()
    print(f"[{cid}] train {len(tr)} | dev {len(dv)} | test {len(te)}" + ("" if yt is None else f" | youtube {len(yt)}"))

    def prep(df):
        return C.prepare_texts(df["text"], a.tokenizer, a.teencode == "on")

    Xtr_t, Xdv_t = prep(tr), prep(dv)
    vec = make_vectorizer(a.char_ngrams, a.max_features)
    Xtr = vec.fit_transform(Xtr_t)                      # vectorizer CHỈ fit trên train
    Xdv = vec.transform(Xdv_t)
    print(f"Số đặc trưng: {Xtr.shape[1]}")

    # 1) Tuning trên dev (seed 0)
    chosen, tuning_log = {}, {}
    for name in a.models:
        build, grid = GRIDS[name]
        scores = []
        for p in grid:
            clf = build(p, 0).fit(Xtr, tr["label"])
            scores.append(float(f1_score(dv["label"], clf.predict(Xdv), labels=C.LABELS, average="macro", zero_division=0)))
        k = int(np.argmax(scores))
        chosen[name] = grid[k]
        tuning_log[name] = [{"params": g, "dev_f1_macro": s} for g, s in zip(grid, scores)]
        print(f"  {name}: tốt nhất {grid[k]} (dev F1-macro {scores[k]:.4f})")
    C.RESULTS.mkdir(exist_ok=True)
    (C.RESULTS / f"config_chosen_{cid}{'_dryrun' if a.dry_run else ''}.json").write_text(
        json.dumps({"config_id": cid, "args": vars(a), "chosen": chosen, "tuning": tuning_log}, ensure_ascii=False, indent=2),
        encoding="utf-8")
    if a.dry_run:
        print("Dry-run xong: chưa chạm test/YouTube, chưa ghi kết quả.")
        return

    # 2) Đánh giá một lần: test UIT-VSFC + YouTube nhãn người
    Xte, Xyt = vec.transform(prep(te)), vec.transform(prep(yt))
    for name in a.models:
        build, _ = GRIDS[name]
        for seed in a.seeds:
            clf = build(chosen[name], seed).fit(Xtr, tr["label"])
            for eval_set, X, df in (("uit_dev", Xdv, dv), ("uit_test", Xte, te), ("youtube_gold", Xyt, yt)):
                pred = clf.predict(X)
                C.record(name, cid, eval_set, seed, df["label"], pred, df["uid"],
                         extra={"tokenizer": a.tokenizer, "teencode": a.teencode, "char_ngrams": a.char_ngrams,
                                "params": json.dumps(chosen[name], ensure_ascii=False)})
        print(f"  {name}: xong {len(a.seeds)} seed")
    print(f"Đã ghi {C.EXPERIMENTS} và {C.PREDICTIONS}. Tiếp theo: 07 (baseline từ điển), 08 (visobert), 09 (bảng).")


if __name__ == "__main__":
    main()
