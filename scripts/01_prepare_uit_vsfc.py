"""Tuần 1: chuẩn bị UIT-VSFC và thống kê (số lượng, tỷ lệ lớp, độ dài, trùng lặp).

Cách dùng:
  1. Tải UIT-VSFC về máy (trang UIT NLP Group: https://nlp.uit.edu.vn/datasets/ hoặc bản trên Hugging Face
     `uitnlp/vietnamese_students_feedback`) và đặt vào data/raw/uit_vsfc/ theo một trong hai kiểu:
       (a) kiểu bản gốc:   data/raw/uit_vsfc/{train,dev,test}/sents.txt + sentiments.txt  (mỗi dòng 1 mẫu)
       (b) kiểu CSV:       data/raw/uit_vsfc/{train,dev,test}.csv  có cột `sentence` (hoặc `text`) và `sentiment`
  2. Chạy: python scripts/01_prepare_uit_vsfc.py

Mã nhãn cảm xúc (theo thẻ dữ liệu trên Hugging Face): 0 = tiêu cực, 1 = trung tính, 2 = tích cực.
Script KHÔNG tự chia lại tập: dùng đúng split train/dev/test đi kèm bộ dữ liệu.
"""
from pathlib import Path
import sys
import pandas as pd

RAW = Path("data/raw/uit_vsfc")
OUT = Path("data/processed")
REPORT = Path("reports/uit_vsfc_stats.md")
LABELS = {0: "neg", 1: "neu", 2: "pos"}
SPLITS = ["train", "dev", "test"]


def load_split(split: str) -> pd.DataFrame:
    d = RAW / split
    if (d / "sents.txt").exists() and (d / "sentiments.txt").exists():
        sents = (d / "sents.txt").read_text(encoding="utf-8").splitlines()
        sents_lab = (d / "sentiments.txt").read_text(encoding="utf-8").splitlines()
        if len(sents) != len(sents_lab):
            sys.exit(f"[{split}] sents.txt ({len(sents)} dòng) khác sentiments.txt ({len(sents_lab)} dòng)")
        df = pd.DataFrame({"text": sents, "sentiment": [int(x) for x in sents_lab]})
    elif (RAW / f"{split}.csv").exists():
        df = pd.read_csv(RAW / f"{split}.csv")
        text_col = "sentence" if "sentence" in df.columns else "text"
        df = df.rename(columns={text_col: "text"})[["text", "sentiment"]]
    else:
        sys.exit(
            f"Không thấy dữ liệu cho split '{split}' trong {RAW}/. Xem hướng dẫn ở đầu file script này."
        )
    df["text"] = df["text"].astype(str).str.strip()
    if not df["sentiment"].isin(LABELS).all():
        sys.exit(f"[{split}] có mã nhãn ngoài {{0,1,2}}: {sorted(df['sentiment'].unique())}")
    df["label"] = df["sentiment"].map(LABELS)
    df["n_tokens"] = df["text"].str.split().str.len()
    df.insert(0, "split", split)
    return df


def main():
    OUT.mkdir(parents=True, exist_ok=True)
    frames = [load_split(s) for s in SPLITS]
    for df in frames:
        df.to_csv(OUT / f"uit_vsfc_{df['split'].iloc[0]}.csv", index=False, encoding="utf-8")
    all_df = pd.concat(frames, ignore_index=True)

    lines = ["# Thống kê UIT-VSFC", "", f"Tổng số mẫu: **{len(all_df):,}**", ""]
    lines += ["| split | số mẫu | neg | neu | pos | tỷ lệ neu | độ dài TB (token) |", "|---|---|---|---|---|---|---|"]
    for df in frames + [all_df.assign(split="ALL")]:
        c = df["label"].value_counts()
        n = len(df)
        lines.append(
            f"| {df['split'].iloc[0]} | {n:,} | {c.get('neg',0):,} ({c.get('neg',0)/n:.1%}) | "
            f"{c.get('neu',0):,} ({c.get('neu',0)/n:.1%}) | {c.get('pos',0):,} ({c.get('pos',0)/n:.1%}) | "
            f"{c.get('neu',0)/n:.1%} | {df['n_tokens'].mean():.1f} |"
        )

    # Rò rỉ dữ liệu: câu giống hệt nhau nằm ở nhiều split
    norm = all_df.assign(key=all_df["text"].str.lower().str.replace(r"\s+", " ", regex=True))
    dup_within = {s: int(g["key"].duplicated().sum()) for s, g in norm.groupby("split")}
    train_keys = set(norm.loc[norm.split == "train", "key"])
    leak = {s: int(norm.loc[norm.split == s, "key"].isin(train_keys).sum()) for s in ("dev", "test")}
    lines += ["", "## Trùng lặp", "", f"- Câu trùng nguyên văn trong cùng split: {dup_within}",
              f"- Số mẫu dev/test có câu trùng với train: {leak}",
              "", "> Ghi các con số này vào Chương 3 (mục dữ liệu). Nếu số trùng train↔test đáng kể,",
              "> báo cáo thêm kết quả sau khi loại các mẫu trùng khỏi test.", "",
              "## Giấy phép / điều khoản", "",
              "- Ghi lại nguyên văn điều khoản sử dụng trên trang nguồn bạn tải (UIT NLP Group / Hugging Face) và ngày truy cập.",
              "- Trích dẫn bài báo gốc (xem docs/references.md, mục [1])."]
    REPORT.parent.mkdir(exist_ok=True)
    REPORT.write_text("\n".join(lines) + "\n", encoding="utf-8")
    print("\n".join(lines))


if __name__ == "__main__":
    main()
