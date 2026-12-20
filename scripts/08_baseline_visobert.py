"""Baseline 2: mô hình ViSoBERT phân loại cảm xúc CÓ SẴN (5CD-AI/Vietnamese-Sentiment-visobert), không huấn luyện thêm.

THUẬT NGỮ (ghi vào báo cáo): thẻ mô hình cho biết nó đã được fine-tune trên nhiều bộ dữ liệu, trong đó có UIT-VSFC, nên trên bảng
UIT-VSFC KHÔNG được gọi là "zero-shot". Trên bảng YouTube nhãn người, mô hình được đánh giá trực tiếp, không fine-tune thêm trên
YouTube: mô tả là đánh giá zero-shot theo miền đích (không dùng nhãn YouTube) hay cross-domain transfer. Không khẳng định
zero-shot trên cả hai bộ. Tên trong bảng giữ nguyên: visobert_offtheshelf.
Thứ tự nhãn của mô hình KHÁC UIT-VSFC; script ánh xạ theo TÊN nhãn trong config.id2label (neg/pos/neu), không theo số.

Cần: pip install -r requirements-visobert.txt   (transformers 4.x, KHÔNG dùng 5.x; lần đầu tải mô hình ~ vài trăm MB)
Lỗi "TypeError: 'dict' object is not an instance of 'Sequence' while processing 'vocab'" = transformers 5.x không đọc được
tokenizer của mô hình này. Cách sửa: pip install "transformers>=4.50,<5"
Chạy: python scripts/08_baseline_visobert.py [--batch-size 32] [--max-length 128]
Văn bản đưa vào mô hình là văn bản GỐC (không chuẩn hoá/tách từ), vì mô hình huấn luyện trên văn bản mạng xã hội thô.
"""
import argparse
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import common as C  # noqa: E402

MODEL = "5CD-AI/Vietnamese-Sentiment-visobert"
NAME = "visobert_offtheshelf"
NOTE = "off-the-shelf; model card: da fine-tune tren UIT-VSFC (khong phai zero-shot tren bang UIT-VSFC)"


def map_labels(id2label, override=None):
    """{id: 'pos'|'neg'|'neu'} theo TÊN nhãn; --label-order neg,pos,neu để ép thủ công nếu tên là LABEL_0..."""
    if override:
        names = [x.strip().lower() for x in override.split(",")]
        if sorted(names) != sorted(C.LABELS):
            raise SystemExit(f"--label-order phải là hoán vị của {C.LABELS}")
        return {i: n for i, n in enumerate(names)}
    out = {}
    for k, v in id2label.items():
        s = str(v).strip().lower()
        if s.startswith("neg"):
            out[int(k)] = "neg"
        elif s.startswith("pos"):
            out[int(k)] = "pos"
        elif s.startswith("neu"):
            out[int(k)] = "neu"
        else:
            raise SystemExit(f"Tên nhãn mô hình không nhận ra: {id2label}. Xem thẻ mô hình rồi dùng --label-order (vd neg,pos,neu).")
    if sorted(out.values()) != sorted(C.LABELS):
        raise SystemExit(f"Ánh xạ nhãn không đủ 3 lớp: {out}")
    return out


def unk_rate(tok, texts, n=200):
    """Tỷ lệ token <unk> khi mã hoá n văn bản. Tokenizer sai/không khớp mô hình sẽ cho tỷ lệ cao."""
    ids = tok(list(texts[:n]), truncation=True, max_length=128, add_special_tokens=False)["input_ids"]
    total = sum(len(x) for x in ids)
    if tok.unk_token_id is None or total == 0:
        return None
    return sum(sum(1 for i in x if i == tok.unk_token_id) for x in ids) / total


def load_tokenizer():
    from transformers import AutoTokenizer
    try:
        return AutoTokenizer.from_pretrained(MODEL)
    except TypeError as e:           # transformers 5.x với tokenizer BPE khai báo lớp XLM-R
        print(f"AutoTokenizer lỗi ({str(e)[:90]}...). Thử nạp trực tiếp tokenizer.json bằng PreTrainedTokenizerFast.")
        from transformers import PreTrainedTokenizerFast
        try:
            tok = PreTrainedTokenizerFast.from_pretrained(MODEL)
        except Exception as e2:      # noqa: BLE001
            raise SystemExit(f"Không nạp được tokenizer ({e2}). Hãy chạy: pip install \"transformers>=4.50,<5\" rồi chạy lại.")
        if tok.pad_token is None and "<pad>" in tok.get_vocab():
            tok.pad_token = "<pad>"
        return tok


def predict_texts(texts, tokenizer, model, id2lab, batch_size, max_length, device):
    import torch
    preds = []
    for i in range(0, len(texts), batch_size):
        batch = [str(t) if str(t).strip() else "." for t in texts[i:i + batch_size]]
        enc = tokenizer(batch, truncation=True, max_length=max_length, padding=True, return_tensors="pt").to(device)
        with torch.no_grad():
            ids = model(**enc).logits.argmax(-1).tolist()
        preds += [id2lab[j] for j in ids]
    return preds


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--batch-size", type=int, default=32)
    ap.add_argument("--max-length", type=int, default=128)
    ap.add_argument("--label-order", default=None)
    ap.add_argument("--force", action="store_true")
    a = ap.parse_args()
    if C.already_run(NAME) and not a.force:
        sys.exit(f"Đã có kết quả cho {NAME}. Dùng --force nếu thật sự muốn chạy lại.")
    import torch
    from transformers import AutoModelForSequenceClassification
    device = "cuda" if torch.cuda.is_available() else "cpu"
    tok = load_tokenizer()
    if tok.pad_token is None:
        raise SystemExit("Tokenizer không có pad_token; cài transformers 4.x: pip install \"transformers>=4.50,<5\".")
    dev_texts = C.load_uit("dev")["text"].tolist()
    rate = unk_rate(tok, dev_texts)
    sample = tok.convert_ids_to_tokens(tok("Video này hay quá, tuyệt vời!", add_special_tokens=False)["input_ids"])
    print(f"Thử tokenizer: {sample} | tỷ lệ <unk> trên 200 câu UIT-VSFC dev: " + ("n/a" if rate is None else f"{rate:.1%}"))
    if rate is not None and rate > 0.05:
        raise SystemExit(f"Tỷ lệ <unk> {rate:.1%} quá cao: tokenizer không khớp mô hình, kết quả sẽ sai. "
                         "Cài transformers 4.x: pip install \"transformers>=4.50,<5\".")
    model = AutoModelForSequenceClassification.from_pretrained(MODEL).to(device).eval()
    id2lab = map_labels(model.config.id2label, a.label_order)
    print(f"Thiết bị: {device} | ánh xạ nhãn: {id2lab}")
    for eval_set, df in (("uit_dev", C.load_uit("dev")), ("uit_test", C.load_uit("test")), ("youtube_gold", C.load_youtube())):
        pred = predict_texts(df["text"].tolist(), tok, model, id2lab, a.batch_size, a.max_length, device)
        C.record(NAME, "visobert-raw", eval_set, 0, df["label"], pred, df["uid"], note=NOTE,
                 extra={"tokenizer": "model", "teencode": "off", "params": f"max_length={a.max_length}"})
        m = C.compute_metrics(df["label"], pred)
        print(f"  {eval_set}: accuracy {m['accuracy']:.3f}  F1-macro {m['f1_macro']:.3f}")


if __name__ == "__main__":
    main()
