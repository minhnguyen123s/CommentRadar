"""Baseline Dummy (đáy so sánh): DummyClassifier, KHÔNG cần chạy lại 4 mô hình ở 06.

Hai chiến lược, huấn luyện trên cùng nhãn UIT-VSFC train như 4 mô hình học máy:
  - dummy_most_frequent : luôn đoán lớp đa số của UIT-VSFC train (lớp pos). F1-macro của nó cho biết 'sàn' khi mất cân bằng lớp.
  - dummy_stratified    : đoán ngẫu nhiên theo tỷ lệ lớp của train (3 seed).
DummyClassifier bỏ qua đặc trưng đầu vào, nên đưa ma trận đặc trưng TF-IDF hay ma trận rỗng cho kết quả giống hệt;
script dùng ma trận rỗng để khỏi phải tách từ và tính TF-IDF lại. Kết quả không phụ thuộc cấu hình tách từ nên ghi
với config_id = 'dummy' và 09_make_tables.py coi đây là baseline.

Chạy:  python scripts/06b_dummy_baseline.py          (chạy một lần; --force nếu thật sự phải chạy lại)
Ghi:   results/experiments.csv, results/predictions.csv
"""
import argparse
import sys
from pathlib import Path

import numpy as np
from sklearn.dummy import DummyClassifier

sys.path.insert(0, str(Path(__file__).resolve().parent))
import common as C  # noqa: E402

STRATEGIES = ("most_frequent", "stratified")


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--seeds", type=int, nargs="+", default=[0, 1, 2])
    ap.add_argument("--force", action="store_true")
    a = ap.parse_args()
    names = [f"dummy_{s}" for s in STRATEGIES]
    done = [n for n in names if C.already_run(n)]
    if done and not a.force:
        sys.exit(f"Đã có kết quả cho {done}. Dùng --force nếu thật sự muốn chạy lại.")

    tr = C.load_uit("train")
    evals = (("uit_dev", C.load_uit("dev")), ("uit_test", C.load_uit("test")), ("youtube_gold", C.load_youtube()))
    prior = tr["label"].value_counts(normalize=True).reindex(C.LABELS).fillna(0)
    print("Tỷ lệ lớp UIT-VSFC train: " + ", ".join(f"{l} {prior[l]:.1%}" for l in C.LABELS))
    for strategy in STRATEGIES:
        for seed in a.seeds:
            clf = DummyClassifier(strategy=strategy, random_state=seed).fit(np.zeros((len(tr), 1)), tr["label"])
            for eval_set, df in evals:
                pred = clf.predict(np.zeros((len(df), 1)))
                C.record(f"dummy_{strategy}", "dummy", eval_set, seed, df["label"], pred, df["uid"],
                         note="DummyClassifier; huan luyen tren nhan UIT-VSFC train",
                         extra={"tokenizer": "none", "teencode": "off", "params": f"strategy={strategy}"})
        for eval_set, df in evals:
            m = C.compute_metrics(df["label"], DummyClassifier(strategy=strategy, random_state=0)
                                  .fit(np.zeros((len(tr), 1)), tr["label"]).predict(np.zeros((len(df), 1))))
            print(f"  dummy_{strategy} / {eval_set} (seed 0): accuracy {m['accuracy']:.3f}  F1-macro {m['f1_macro']:.3f}")
    print(f"Đã ghi {C.EXPERIMENTS}. Chạy lại scripts/09_make_tables.py để bảng có thêm hai dòng Dummy.")


if __name__ == "__main__":
    main()
