"""Sửa results/experiments.csv bị lệch cột (lỗi của bản script cũ: dòng baseline từ 06b/07/08 có ít cột hơn dòng của 06).

Nhận diện theo số cột của từng dòng:
  22 cột = dòng của 07_baseline_lexicon (không có char_ngrams, params)
  23 cột = dòng của 06b_dummy_baseline / 08_baseline_visobert (không có char_ngrams)
  24 cột = dòng của 06_train_eval_models (đầy đủ)
Chạy:   python scripts/fix_results_schema.py
Có thể chạy nhiều lần (idempotent). Luôn lưu bản sao results/experiments_before_fix.csv. Cuối cùng kiểm tra toàn vẹn:
F1-macro = trung bình F1 ba lớp, n = tổng support, accuracy trong [0, 1].
"""
import csv
import shutil
import sys
from pathlib import Path

import pandas as pd

sys.path.insert(0, str(Path(__file__).resolve().parent))
import common as C  # noqa: E402

LAYOUTS = {
    22: ["model", "config_id", "eval_set", "seed", "note", "tokenizer", "teencode"] + C.METRIC_COLUMNS,
    23: ["model", "config_id", "eval_set", "seed", "note", "tokenizer", "teencode", "params"] + C.METRIC_COLUMNS,
    24: C.EXPERIMENT_COLUMNS,
}


def main():
    path = C.EXPERIMENTS
    if not path.exists():
        sys.exit(f"Không thấy {path}.")
    with open(path, encoding="utf-8", newline="") as f:
        rows = list(csv.reader(f))
    header, body = rows[0], rows[1:]
    fixed, changed = [], 0
    for r in body:
        if len(r) not in LAYOUTS:
            sys.exit(f"Dòng có {len(r)} cột (model={r[0] if r else '?'}), không thuộc 22/23/24: dừng, không sửa gì. Gửi 3 dòng đầu để xử lý tay.")
        rec = dict(zip(LAYOUTS[len(r)], r))
        changed += len(r) != 24
        fixed.append([rec.get(c, "") for c in C.EXPERIMENT_COLUMNS])
    df = pd.DataFrame(fixed, columns=C.EXPERIMENT_COLUMNS)
    bad = C.check_integrity(df)
    if len(bad):
        sys.exit(f"Sau khi căn lại vẫn còn {len(bad)} dòng không toàn vẹn (mô hình {sorted(bad['model'].unique())}). Không ghi đè file.")
    if header != C.EXPERIMENT_COLUMNS and header != C.EXPERIMENT_COLUMNS[:len(header)]:
        print("Lưu ý: tiêu đề cũ khác schema chuẩn; sẽ ghi tiêu đề chuẩn.")
    backup = path.with_name("experiments_before_fix.csv")
    if changed and not backup.exists():
        shutil.copy(path, backup)
    df.to_csv(path, index=False, encoding="utf-8")
    print(f"Đã căn lại {changed} dòng (tổng {len(df)}). Kiểm tra toàn vẹn: đạt. Bản sao cũ: {backup if changed else '(không cần)'}")
    print(df.groupby(["model", "eval_set"]).size().unstack(fill_value=0).to_string())


if __name__ == "__main__":
    main()
