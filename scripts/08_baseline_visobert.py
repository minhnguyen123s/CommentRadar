"""Baseline 2: mô hình ViSoBERT phân loại cảm xúc CÓ SẴN (5CD-AI/Vietnamese-Sentiment-visobert), không huấn luyện thêm.

CẢNH BÁO PHƯƠNG PHÁP (ghi vào báo cáo): thẻ mô hình cho biết nó đã được fine-tune trên nhiều bộ dữ liệu, trong đó có
UIT-VSFC, nên trên bảng UIT-VSFC KHÔNG được gọi là "zero-shot". Trên bảng YouTube nhãn người nó là baseline 'mô hình có sẵn'
(off-the-shelf), không huấn luyện trên nhãn của đồ án. Tên trong bảng: visobert_offtheshelf.
Thứ tự nhãn của mô hình KHÁC UIT-VSFC; script ánh xạ theo TÊN nhãn trong config.id2label (neg/pos/neu), không theo số.

Cần: pip install transformers torch   (lần đầu tải mô hình ~ vài trăm MB từ Hugging Face)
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
    from transformers import AutoModelForSequenceClassification, AutoTokenizer
    device = "cuda" if torch.cuda.is_available() else "cpu"
    tok = AutoTokenizer.from_pretrained(MODEL)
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
