"""Huấn luyện lại và LƯU 4 mô hình cho ứng dụng demo (06 chỉ đánh giá, không lưu mô hình).

Dùng ĐÚNG cấu hình đã chốt ở results/config_chosen_<config_id>.json, seed 0, chỉ huấn luyện trên UIT-VSFC train.
Kiểm tra tái lập: kết quả trên YouTube nhãn người của mô hình vừa lưu phải khớp dòng seed 0 trong results/experiments.csv.

Chạy:  python scripts/10_train_final_models.py [--config-id underthesea-tc-word] [--models logreg linear_svm naive_bayes random_forest]
Ghi:   models/<tên>.joblib (nén), models/metadata.json   (thư mục models/ bị .gitignore: có thể nặng, nhất là random_forest)
"""
import argparse
import importlib.util
import json
import sys
from pathlib import Path

import joblib
import pandas as pd

sys.path.insert(0, str(Path(__file__).resolve().parent))
import common as C  # noqa: E402

spec = importlib.util.spec_from_file_location("train06", Path(__file__).resolve().parent / "06_train_eval_models.py")
T = importlib.util.module_from_spec(spec)
spec.loader.exec_module(T)


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--config-id", default="underthesea-tc-word")
    ap.add_argument("--models", nargs="+", default=list(T.GRIDS), choices=list(T.GRIDS))
    ap.add_argument("--out", default="models")
    a = ap.parse_args()

    cfg_path = C.RESULTS / f"config_chosen_{a.config_id}.json"
    if not cfg_path.exists():
        sys.exit(f"Thiếu {cfg_path}. Hãy chạy 06_train_eval_models.py (không --dry-run) với cấu hình này trước.")
    cfg = json.loads(cfg_path.read_text(encoding="utf-8"))
    args = cfg["args"]
    tokenizer, teencode, char = args["tokenizer"], args["teencode"], bool(args["char_ngrams"])

    tr = C.load_uit("train")
    yt = C.load_youtube()
    vec = T.make_vectorizer(char, args["max_features"])
    Xtr = vec.fit_transform(C.prepare_texts(tr["text"], tokenizer, teencode == "on"))
    Xyt = vec.transform(C.prepare_texts(yt["text"], tokenizer, teencode == "on"))
    ex = pd.read_csv(C.EXPERIMENTS, keep_default_na=False) if C.EXPERIMENTS.exists() else None
    out = Path(a.out)
    out.mkdir(exist_ok=True)

    meta = {"config_id": a.config_id, "tokenizer": tokenizer, "teencode": teencode, "char_ngrams": char, "models": {}}
    for name in a.models:
        params = cfg["chosen"][name]
        clf = T.GRIDS[name][0](params, 0).fit(Xtr, tr["label"])
        f1 = C.compute_metrics(yt["label"], clf.predict(Xyt))["f1_macro"]
        status = "(không có kết quả để đối chiếu)"
        if ex is not None:
            ref = ex[(ex.model == name) & (ex.config_id == a.config_id) & (ex.eval_set == "youtube_gold") & (ex.seed.astype(str) == "0")]
            if len(ref):
                ok = abs(float(ref.f1_macro.iloc[0]) - f1) < 1e-9
                status = "KHỚP với experiments.csv" if ok else f"LỆCH so với experiments.csv ({float(ref.f1_macro.iloc[0]):.6f})"
        print(f"  {name}: F1-macro YouTube {f1:.6f} {status}")
        joblib.dump({"vectorizer": vec, "model": clf, "tokenizer": tokenizer, "teencode": teencode, "char_ngrams": char,
                     "config_id": a.config_id, "params": params}, out / f"{name}.joblib", compress=3)
        meta["models"][name] = {"params": params, "f1_macro_youtube_seed0": f1}
        print(f"    đã lưu {out / (name + '.joblib')} ({(out / (name + '.joblib')).stat().st_size / 1e6:.1f} MB)")
    (out / "metadata.json").write_text(json.dumps(meta, ensure_ascii=False, indent=1), encoding="utf-8")


if __name__ == "__main__":
    main()
