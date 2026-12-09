"""Hàm dùng chung cho các script thực nghiệm (06–09): tiền xử lý, tách từ, đo chỉ số, ghi kết quả.

Quyết định tiền xử lý (CỐ ĐỊNH, áp dụng giống hệt cho UIT-VSFC và YouTube, chốt trước khi xem kết quả):
  - Chuẩn hoá Unicode NFC, chữ thường, gom khoảng trắng.
  - URL -> 'url', số điện thoại -> 'sdt'.
  - Emoticon chữ: :) :)) =) ^^ :D <3 -> 'emo_pos'; :( :(( :'( -> 'emo_neg'.
  - Ký tự lặp từ 3 lần trở lên rút còn 2 ('quáááá' -> 'quáá').
  - Emoji GIỮ LẠI, tách thành token riêng (mang cảm xúc, không bỏ).
  - Teencode: bảng tra tối thiểu bên dưới (tuỳ chọn --teencode on/off). Bảng tra đầy đủ kèm thống kê tần suất là phần mở rộng.
"""
import re
import unicodedata
from pathlib import Path

import numpy as np
import pandas as pd
from sklearn.metrics import accuracy_score, precision_recall_fscore_support

LABELS = ["pos", "neg", "neu"]
PROCESSED = Path("data/processed")
RESULTS = Path("results")
EXPERIMENTS = RESULTS / "experiments.csv"
PREDICTIONS = RESULTS / "predictions.csv"

EMOJI = re.compile("[\U0001F300-\U0001FAFF\u2600-\u27BF\U0001F000-\U0001F2FF\u2B00-\u2BFF]")
URL = re.compile(r"https?://\S+|www\.\S+", re.I)
PHONE = re.compile(r"(?<!\d)(?:\+?84|0)\d{8,10}(?!\d)")
EMO_POS = re.compile(r"[:=;]-?\)+|\^\^|:d(?!\w)|<3", re.I)
EMO_NEG = re.compile(r"[:=]-?\(+|:'\(|t_t", re.I)
REPEAT = re.compile(r"(.)\1{2,}")
INVISIBLE = re.compile("[\ufe0f\u200d]")

# Bảng tra teencode tối thiểu (kiến thức chung, không lấy từ dữ liệu đánh giá)
TEENCODE = {
    "ko": "không", "k": "không", "hok": "không", "hk": "không", "khong": "không", "kg": "không", "khg": "không",
    "dc": "được", "đc": "được", "dk": "được", "vs": "với", "j": "gì", "ji": "gì", "z": "vậy", "zậy": "vậy",
    "r": "rồi", "rùi": "rồi", "ròi": "rồi", "oy": "rồi", "mn": "mọi người", "m.n": "mọi người", "ae": "anh em",
    "thik": "thích", "thix": "thích", "iu": "yêu", "bít": "biết", "bik": "biết", "wa": "quá", "wá": "quá", "qá": "quá",
    "ntn": "như thế nào", "cx": "cũng", "cg": "cũng", "đg": "đang", "bt": "bình thường", "mik": "mình", "mk": "mình",
    "tui": "tôi", "nhìu": "nhiều", "nhiu": "nhiều", "hay ho": "hay", "trc": "trước", "sp": "sản phẩm", "ok": "ok",
}


def normalize(text, teencode=True) -> str:
    t = unicodedata.normalize("NFC", str(text)).lower().strip()
    t = INVISIBLE.sub("", t)
    t = URL.sub(" url ", t)
    t = PHONE.sub(" sdt ", t)
    t = EMO_POS.sub(" emo_pos ", t)
    t = EMO_NEG.sub(" emo_neg ", t)
    t = REPEAT.sub(r"\1\1", t)
    t = EMOJI.sub(lambda m: f" {m.group(0)} ", t)
    t = re.sub(r"\s+", " ", t).strip()
    if teencode:
        t = " ".join(TEENCODE.get(w, w) for w in t.split())
    return t


def segment(texts, tokenizer="underthesea", cache_dir=PROCESSED):
    """Tách từ. 'whitespace' giữ nguyên; 'underthesea' tách từ ghép (kết quả có dấu '_'), có cache trên đĩa."""
    texts = list(texts)
    if tokenizer == "whitespace":
        return texts
    if tokenizer != "underthesea":
        raise ValueError(f"tokenizer không hợp lệ: {tokenizer}")
    from underthesea import word_tokenize
    path = Path(cache_dir) / "segcache_underthesea.csv"
    cache = {}
    if path.exists():
        c = pd.read_csv(path, dtype=str, keep_default_na=False)
        cache = dict(zip(c["text"], c["seg"]))
    out, new = [], {}
    for t in texts:
        if t in cache:
            out.append(cache[t])
        elif t in new:
            out.append(new[t])
        else:
            s = word_tokenize(t, format="text") if t else ""
            new[t] = s
            out.append(s)
    if new:
        path.parent.mkdir(parents=True, exist_ok=True)
        pd.DataFrame({"text": list(new), "seg": list(new.values())}).to_csv(
            path, mode="a", header=not path.exists(), index=False, encoding="utf-8")
    return out


def prepare_texts(texts, tokenizer, teencode):
    return segment([normalize(t, teencode) for t in texts], tokenizer)


def load_uit(split):
    p = PROCESSED / f"uit_vsfc_{split}.csv"
    if not p.exists():
        raise SystemExit(f"Thiếu {p}. Chạy scripts/01_prepare_uit_vsfc.py trước.")
    df = pd.read_csv(p, dtype={"text": str, "label": str}, keep_default_na=False)
    df["uid"] = [f"{split}_{i}" for i in range(len(df))]
    return df[["uid", "text", "label"]]


def load_youtube():
    p = PROCESSED / "youtube_gold.csv"
    if not p.exists():
        raise SystemExit(f"Thiếu {p}. Cần khoá bộ nhãn trước (05_compute_kappa.py --finalize).")
    df = pd.read_csv(p, dtype={"uid": str, "text": str, "label": str}, keep_default_na=False)
    return df[["uid", "text", "label"]]


METRIC_COLUMNS = ["n", "accuracy", "f1_macro"] + [f"{k}_{l}" for l in LABELS for k in ("f1", "prec", "rec", "support")]
EXPERIMENT_COLUMNS = ["model", "config_id", "eval_set", "seed", "note", "tokenizer", "teencode", "char_ngrams", "params"] + METRIC_COLUMNS


def check_integrity(df):
    """Phát hiện file kết quả bị lệch cột: F1-macro phải bằng trung bình F1 ba lớp; n phải bằng tổng support; accuracy trong [0,1].
    Giá trị không đọc được thành số cũng bị coi là lỗi."""
    num = df[["n", "accuracy", "f1_macro", "f1_pos", "f1_neg", "f1_neu", "support_pos", "support_neg", "support_neu"]].apply(
        pd.to_numeric, errors="coerce")
    bad = num.isna().any(axis=1)
    bad |= (num["f1_macro"] - num[["f1_pos", "f1_neg", "f1_neu"]].mean(axis=1)).abs() > 1e-6
    bad |= (num[["support_pos", "support_neg", "support_neu"]].sum(axis=1) - num["n"]).abs() > 1e-6
    bad |= ~num["accuracy"].between(0, 1)
    return df[bad]


def compute_metrics(y_true, y_pred):
    p, r, f, s = precision_recall_fscore_support(y_true, y_pred, labels=LABELS, zero_division=0)
    d = {"n": len(y_true), "accuracy": float(accuracy_score(y_true, y_pred)), "f1_macro": float(np.mean(f))}
    for i, l in enumerate(LABELS):
        d[f"f1_{l}"], d[f"prec_{l}"], d[f"rec_{l}"], d[f"support_{l}"] = float(f[i]), float(p[i]), float(r[i]), int(s[i])
    return d


def append_csv(df, path):
    path.parent.mkdir(parents=True, exist_ok=True)
    df.to_csv(path, mode="a", header=not path.exists(), index=False, encoding="utf-8")


def already_run(model, config_id=None):
    """Đã có kết quả cho (model, config) chưa? Dùng để giữ nguyên tắc 'test chỉ chạy một lần'."""
    if not EXPERIMENTS.exists():
        return False
    d = pd.read_csv(EXPERIMENTS, keep_default_na=False)
    m = d["model"] == model
    if config_id is not None:
        m &= d["config_id"] == config_id
    return bool(m.any())


def record(model, config_id, eval_set, seed, y_true, y_pred, uids, note="", extra=None):
    row = dict.fromkeys(EXPERIMENT_COLUMNS, "")            # schema cố định: mọi script ghi cùng thứ tự cột
    row.update({"model": model, "config_id": config_id, "eval_set": eval_set, "seed": seed, "note": note})
    row.update(extra or {})
    row.update(compute_metrics(y_true, y_pred))
    unknown = set(row) - set(EXPERIMENT_COLUMNS)
    if unknown:
        raise ValueError(f"Cột lạ chưa có trong EXPERIMENT_COLUMNS: {unknown}")
    append_csv(pd.DataFrame([row], columns=EXPERIMENT_COLUMNS), EXPERIMENTS)
    if eval_set != "uit_dev":
        append_csv(pd.DataFrame({"model": model, "config_id": config_id, "eval_set": eval_set, "seed": seed,
                                 "uid": list(uids), "y_true": list(y_true), "y_pred": list(y_pred)}), PREDICTIONS)


def bootstrap_f1_macro_ci(y_true, y_pred, n=2000, seed=0):
    rng = np.random.default_rng(seed)
    yt, yp = np.asarray(y_true), np.asarray(y_pred)
    vals = []
    for _ in range(n):
        idx = rng.integers(0, len(yt), len(yt))
        vals.append(compute_metrics(yt[idx], yp[idx])["f1_macro"])
    return float(np.percentile(vals, 2.5)), float(np.percentile(vals, 97.5))
