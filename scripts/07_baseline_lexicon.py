"""Baseline 1: từ điển cảm xúc tiếng Việt (luật đếm, KHÔNG huấn luyện).

Từ điển:
  - Mặc định: resources/lexicon_builtin_vi.csv (từ điển tối thiểu TỰ XÂY từ kiến thức chung, không lấy từ dữ liệu đánh giá).
    Đây là baseline yếu có chủ đích; ghi rõ trong báo cáo.
  - Khuyên dùng thêm: VnEmoLex (12.795 từ, Zenodo record 801609) qua --lexicon-file; script quy đổi cảm xúc -> cực tính:
    joy, trust = +1; anger, disgust, fear, sadness = -1 (surprise, anticipation bỏ qua).
Luật chấm (CỐ ĐỊNH, không tinh chỉnh theo dữ liệu đánh giá):
  - Chuẩn hoá giống các mô hình (common.normalize, teencode bật), dò cụm 1–3 âm tiết, ưu tiên cụm dài.
  - Phủ định (không, chẳng, chả, chưa, hổng, đừng) trong 2 âm tiết đứng trước: đảo dấu.
  - Từ tăng cường (rất, quá, cực, siêu, vô cùng, hết sức, thật) đứng trước, hoặc 'quá/lắm' đứng sau: nhân 1,5.
  - Mệnh đề sau từ nối đối lập (nhưng, tuy nhiên, thế nhưng, song, chỉ tiếc, chỉ có điều): nhân 2 (khớp rubric).
  - Emoji và emoticon (emo_pos/emo_neg) có điểm riêng.
  - Tổng > 0: pos; < 0: neg; = 0: neu.
Chạy:  python scripts/07_baseline_lexicon.py [--lexicon-file path --lexicon-format auto|polarity|emolex_wide|emolex_long --name lexicon_vnemolex]
"""
import argparse
import sys
from pathlib import Path

import pandas as pd

sys.path.insert(0, str(Path(__file__).resolve().parent))
import common as C  # noqa: E402

NEGATORS = {"không", "chẳng", "chả", "chưa", "hổng", "đừng"}
INTENS_BEFORE = {"rất", "quá", "cực", "siêu", "cực kỳ", "vô cùng", "hết sức", "thật"}
INTENS_AFTER = {"quá", "lắm"}
CONTRAST = {"nhưng", "nhưng mà", "tuy nhiên", "thế nhưng", "song", "chỉ tiếc", "chỉ có điều"}
POS_EMOJI = set("❤😍😘🥰😊😁😀😄👍👏🙏💕💖💯😎🤩😂🤣✨💪🎉")
NEG_EMOJI = set("👎😡😠🤬😤😒🙄🤮💔😞😔🤡💩")
POS_EMOTIONS = {"joy", "trust"}
NEG_EMOTIONS = {"anger", "disgust", "fear", "sadness"}
DEFAULT_LEXICON = Path("resources/lexicon_builtin_vi.csv")


def _pol(v):
    s = str(v).strip().lower()
    if s in {"pos", "positive", "1", "+1", "tích cực"}:
        return 1
    if s in {"neg", "negative", "-1", "tiêu cực"}:
        return -1
    return 0


def load_lexicon(path, fmt="auto"):
    """Trả về dict {cụm âm tiết (chữ thường): +1/-1}."""
    d = pd.read_csv(path, sep=None, engine="python", encoding="utf-8-sig", dtype=str, keep_default_na=False)
    cols = [c.strip().lower() for c in d.columns]
    d.columns = cols
    if fmt == "auto":
        if "polarity" in cols and "word" in cols:
            fmt = "polarity"
        elif "word" in cols and (POS_EMOTIONS | NEG_EMOTIONS) & set(cols):
            fmt = "emolex_wide"
        elif len(cols) >= 3:
            fmt = "emolex_long"
        else:
            raise SystemExit(f"Không nhận ra định dạng từ điển (cột: {cols}). Gửi vài dòng đầu để chỉnh loader.")
    lex = {}
    if fmt == "polarity":
        for w, p in zip(d["word"], d["polarity"]):
            if _pol(p):
                lex[w.strip().lower().replace("_", " ")] = _pol(p)
    elif fmt == "emolex_wide":
        for _, r in d.iterrows():
            s = sum(int(r[e] or 0) for e in POS_EMOTIONS if e in cols) - sum(int(r[e] or 0) for e in NEG_EMOTIONS if e in cols)
            if s:
                lex[str(r["word"]).strip().lower().replace("_", " ")] = 1 if s > 0 else -1
    elif fmt == "emolex_long":
        w, e, v = cols[0], cols[1], cols[2]
        acc = {}
        for _, r in d.iterrows():
            if str(r[v]).strip() not in {"1", "1.0"}:
                continue
            key = str(r[w]).strip().lower().replace("_", " ")
            emo = str(r[e]).strip().lower()
            acc[key] = acc.get(key, 0) + (1 if emo in POS_EMOTIONS else -1 if emo in NEG_EMOTIONS else 0)
        lex = {k: (1 if s > 0 else -1) for k, s in acc.items() if s}
    else:
        raise SystemExit(f"Định dạng không hỗ trợ: {fmt}")
    return lex


def score_text(text, lex, teencode=True):
    toks = C.normalize(text, teencode).split()
    contrast_at = max((i for i, t in enumerate(toks) if t in CONTRAST), default=-1)
    total, i = 0.0, 0
    while i < len(toks):
        hit = None
        for n in (3, 2, 1):
            if i + n <= len(toks):
                phrase = " ".join(toks[i:i + n])
                if phrase in lex:
                    hit = (n, lex[phrase])
                    break
        if hit is None:
            t = toks[i]
            v = 1 if (t in POS_EMOJI or t == "emo_pos") else -1 if (t in NEG_EMOJI or t == "emo_neg") else 0
            n = 1
        else:
            n, v = hit
        if v:
            w = 1.0
            if any(t in NEGATORS for t in toks[max(0, i - 2):i]):
                v = -v
            if (i > 0 and toks[i - 1] in INTENS_BEFORE) or (i + n < len(toks) and toks[i + n] in INTENS_AFTER):
                w *= 1.5
            if contrast_at >= 0 and i > contrast_at:
                w *= 2.0
            total += v * w
        i += n
    return total


def predict(texts, lex):
    return ["pos" if s > 0 else "neg" if s < 0 else "neu" for s in (score_text(t, lex) for t in texts)]


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--lexicon-file", default=str(DEFAULT_LEXICON))
    ap.add_argument("--lexicon-format", default="auto")
    ap.add_argument("--name", default=None, help="tên baseline trong bảng (mặc định theo file từ điển)")
    ap.add_argument("--force", action="store_true")
    a = ap.parse_args()
    name = a.name or ("lexicon_builtin" if Path(a.lexicon_file) == DEFAULT_LEXICON else "lexicon_external")
    if C.already_run(name) and not a.force:
        sys.exit(f"Đã có kết quả cho {name}. Đặt --name khác hoặc dùng --force.")
    lex = load_lexicon(a.lexicon_file, a.lexicon_format)
    print(f"Từ điển {a.lexicon_file}: {len(lex)} mục ({sum(v > 0 for v in lex.values())} pos, {sum(v < 0 for v in lex.values())} neg)")
    for eval_set, df in (("uit_dev", C.load_uit("dev")), ("uit_test", C.load_uit("test")), ("youtube_gold", C.load_youtube())):
        pred = predict(df["text"], lex)
        C.record(name, "lexicon-rule", eval_set, 0, df["label"], pred, df["uid"],
                 note=f"lexicon={Path(a.lexicon_file).name}; {len(lex)} muc", extra={"tokenizer": "whitespace", "teencode": "on"})
        m = C.compute_metrics(df["label"], pred)
        print(f"  {eval_set}: accuracy {m['accuracy']:.3f}  F1-macro {m['f1_macro']:.3f}")


if __name__ == "__main__":
    main()
