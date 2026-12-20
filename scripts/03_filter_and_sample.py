"""Tuần 2-3: lọc nhẹ + chọn mẫu bình luận để gán nhãn (và lô bổ sung để giữ mốc >= 600).

Nguyên tắc (khai báo trong Chương 3):
  - Loại: bản trùng nguyên văn (sau chuẩn hoá khoảng trắng/chữ thường), bình luận nhiều dòng (không phải "câu đơn"),
    bình luận quá dài (> --max-tokens token), bình luận rỗng.
  - KHÔNG loại spam / emoji thuần / teencode: đó chính là các nhóm lỗi cần phân tích ở Chương 4.
  - Cột cờ (flag) chỉ là gợi ý bằng quy tắc để phân tích lỗi về sau; KHÔNG phải nhãn cảm xúc,
    KHÔNG đưa cho người gán nhãn xem.
  - Chọn mẫu ngẫu nhiên, hạt giống cố định, có trần số bình luận mỗi video.

Hai chế độ:
  1) Lần đầu (lô chính):
        python scripts/03_filter_and_sample.py --n 700 --per-video-cap 60 --calibration 30 --seed 42
     -> data/processed/youtube_sample.csv, data/labeling/calibration.csv
  2) Đóng băng pool dự trữ (nâng pool lên ~900), KHÔNG đụng vào lô chính 700 đã chia cho người gán:
        python scripts/03_filter_and_sample.py --topup 200 --topup-video-cap 80
     -> data/processed/youtube_topup.csv (200 bình luận dự trữ, chọn NGAY bây giờ, trước khi xem nhãn)
     Lô dự trữ chỉ được đem đi gán khi sau khi khoá nhãn còn dưới 600 bình luận:
        python scripts/04_make_label_sheets.py --topup

Script từ chối ghi đè dữ liệu đã có (tránh làm mất mẫu đang gán dở); thêm --force nếu thật sự muốn làm lại từ đầu.
"""
import argparse
import hashlib
import re
import sys
from pathlib import Path

import pandas as pd

RAW = Path("data/raw/youtube/comments_raw.csv")
OUT = Path("data/processed/youtube_sample.csv")
OUT_TOPUP = Path("data/processed/youtube_topup.csv")
CALIB = Path("data/labeling/calibration.csv")
REPORT = Path("reports/youtube_filter_report.md")
REPORT_TOPUP = Path("reports/youtube_topup_report.md")

EMOJI = re.compile("[\U0001F300-\U0001FAFF\u2600-\u27BF\U0001F000-\U0001F2FF\u2B00-\u2BFF\uFE0F\u200D]")
URL = re.compile(r"https?://|www\.|\b\w+\.(?:com|vn|net|org|me)\b", re.I)
PHONE = re.compile(r"(?:\+?84|0)\d{8,10}")
DIACRITICS = r"[àáảãạăằắẳẵặâầấẩẫậèéẻẽẹêềếểễệìíỉĩịòóỏõọôồốổỗộơờớởỡợùúủũụưừứửữựỳýỷỹỵđ]"


def uid_of(comment_id: str) -> str:
    return hashlib.sha256(comment_id.encode()).hexdigest()[:12]


def norm(s: str) -> str:
    return re.sub(r"\s+", " ", s.strip().lower())


def build_pool(raw: pd.DataFrame, max_tokens: int):
    """Lọc nhẹ + thêm uid và cờ gợi ý. Trả về (pool, các bước loại, số thô)."""
    df = raw.copy()
    n0 = len(df)
    df["text"] = df["text"].fillna("").astype(str)
    df["n_tokens"] = df["text"].str.split().str.len()
    steps = []

    def drop(mask, why):
        nonlocal df
        steps.append((why, int(mask.sum())))
        df = df[~mask]

    drop(df["text"].str.strip() == "", "rỗng")
    drop(df["text"].str.contains(r"\n"), "nhiều dòng (không phải câu đơn)")
    drop(df["n_tokens"] > max_tokens, f"dài hơn {max_tokens} token")
    drop(df["text"].map(norm).duplicated(keep="first"), "trùng nguyên văn")

    df = df.assign(
        uid=df["comment_id"].map(uid_of),
        flag_has_emoji=df["text"].str.contains(EMOJI),
        flag_emoji_only=df["text"].map(lambda t: bool(t.strip()) and not re.sub(EMOJI, "", t).strip(" \t.,!?…")),
        flag_has_url_or_phone=df["text"].str.contains(URL) | df["text"].str.contains(PHONE),
        flag_very_short=df["n_tokens"] <= 2,
        flag_no_diacritics=~df["text"].str.contains(DIACRITICS, case=False),
    )
    return df, steps, n0


def out_cols(df):
    return ["uid", "video_id", "published_date", "like_count", "text", "n_tokens"] + \
           [c for c in df.columns if c.startswith("flag_")]


def select_topup(pool: pd.DataFrame, used: pd.DataFrame, extra: int, cap_total: int, seed: int) -> pd.DataFrame:
    """Chọn thêm `extra` bình luận chưa dùng; tổng số bình luận mỗi video (đã dùng + mới) không vượt cap_total."""
    used_counts = used["video_id"].value_counts()
    elig = pool[~pool["uid"].isin(used["uid"])].sample(frac=1, random_state=seed)
    allowance = cap_total - elig["video_id"].map(used_counts).fillna(0)
    elig = elig[elig.groupby("video_id").cumcount() < allowance]
    return elig.head(extra)


def run_first(a):
    if OUT.exists() and not a.force:
        sys.exit(f"{OUT} đã tồn tại. Chạy lại sẽ ĐỔI mẫu đang gán. Muốn bổ sung thêm bình luận thì dùng --topup 200; "
                 "chỉ dùng --force nếu thật sự làm lại từ đầu (và chưa ai gán nhãn).")
    df, steps, n0 = build_pool(pd.read_csv(RAW), a.max_tokens)
    n_after_filter = len(df)
    # tách bộ hiệu chuẩn TRƯỚC khi chọn mẫu chính để hai bộ không giao nhau
    calib = df.sample(min(a.calibration, len(df)), random_state=a.seed + 1)
    df = df[~df["uid"].isin(calib["uid"])]
    CALIB.parent.mkdir(parents=True, exist_ok=True)
    calib[["uid", "text"]].assign(label="", note="").to_csv(CALIB, index=False, encoding="utf-8-sig")
    capped = df.sample(frac=1, random_state=a.seed).groupby("video_id").head(a.per_video_cap)
    sample = capped.sample(a.n, random_state=a.seed) if len(capped) > a.n else capped
    sample = sample.sort_values("uid")
    OUT.parent.mkdir(parents=True, exist_ok=True)
    sample[out_cols(sample)].to_csv(OUT, index=False, encoding="utf-8")

    L = ["# Báo cáo lọc & chọn mẫu bình luận YouTube", "", f"- Bình luận thô: **{n0}**"]
    L += [f"- Loại ({why}): {n}" for why, n in steps]
    L += [f"- **Còn lại sau lọc: {n_after_filter}**",
          f"- Tách bộ hiệu chuẩn: {len(calib)} -> còn **{len(df)}** (đây là 'pool' để chọn mẫu)",
          f"- Sau trần {a.per_video_cap} bình luận/video: {len(capped)} ứng viên",
          f"- Mẫu đưa đi gán nhãn: **{len(sample)}** (chọn ngẫu nhiên, seed={a.seed})",
          f"- Chưa dùng (dự trữ cho lô bổ sung): {len(df) - len(sample)}", "",
          "## Phân bố theo video (mẫu)", "", sample["video_id"].value_counts().to_markdown(), "",
          "## Cờ gợi ý (chỉ để phân tích lỗi, không phải nhãn)", ""]
    L += [f"- {c}: {int(sample[c].sum())} ({sample[c].mean():.1%})" for c in sample.columns if c.startswith("flag_")]
    REPORT.parent.mkdir(exist_ok=True)
    REPORT.write_text("\n".join(L) + "\n", encoding="utf-8")
    print("\n".join(L))


def run_topup(a):
    if OUT_TOPUP.exists() and not a.force:
        sys.exit(f"{OUT_TOPUP} đã tồn tại (đã đóng băng pool dự trữ). Dùng --force nếu thật sự muốn tạo lại.")
    for f in (OUT, CALIB):
        if not f.exists():
            sys.exit(f"Thiếu {f}. Hãy chạy lô chính trước (không có --topup).")
    used = pd.read_csv(OUT, dtype={"uid": str})
    calib_uids = set(pd.read_csv(CALIB, encoding="utf-8-sig", dtype=str)["uid"])
    pool, _, _ = build_pool(pd.read_csv(RAW), a.max_tokens)
    pool = pool[~pool["uid"].isin(calib_uids)]
    extra = select_topup(pool, used, a.topup, a.topup_video_cap, a.seed + 2).sort_values("uid")
    if len(extra) < a.topup:
        print(f"CẢNH BÁO: chỉ chọn được {len(extra)}/{a.topup} bình luận (hết ứng viên dưới trần {a.topup_video_cap}/video). "
              "Tăng --topup-video-cap hoặc thu thập thêm bình luận.")
    extra[out_cols(extra)].to_csv(OUT_TOPUP, index=False, encoding="utf-8")
    total = pd.concat([used, extra[out_cols(extra)]], ignore_index=True)

    L = ["# Báo cáo pool dự trữ (nâng pool gán nhãn lên ~900)", "",
         f"- Lô chính (đã chia cho người gán): **{len(used)}**",
         f"- Lô dự trữ đã đóng băng: **{len(extra)}** (tổng mỗi video không quá {a.topup_video_cap}, seed={a.seed + 2})",
         f"- **Pool tổng (chính + dự trữ): {len(total)}**; bộ hiệu chuẩn tách riêng (không đổi): {len(calib_uids)}",
         f"- Bình luận còn lại chưa dùng: {len(pool) - len(total)}", "",
         "Lô dự trữ chỉ được gán nếu sau khi khoá nhãn còn dưới 600 bình luận. Việc chọn lô này không phụ thuộc kết quả gán nhãn.", "",
         "## Phân bố theo video (pool tổng)", "", total["video_id"].value_counts().to_markdown(), ""]
    REPORT_TOPUP.parent.mkdir(exist_ok=True)
    REPORT_TOPUP.write_text("\n".join(L) + "\n", encoding="utf-8")
    print("\n".join(L))


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--n", type=int, default=700, help="số mẫu lô chính")
    ap.add_argument("--per-video-cap", type=int, default=60)
    ap.add_argument("--max-tokens", type=int, default=60)
    ap.add_argument("--seed", type=int, default=42)
    ap.add_argument("--calibration", type=int, default=30,
                    help="số bình luận tách riêng cho buổi hiệu chuẩn rubric (không thuộc mẫu chính, không tính kappa)")
    ap.add_argument("--topup", type=int, default=0, help="chế độ lô bổ sung: số bình luận thêm (vd 200)")
    ap.add_argument("--topup-video-cap", type=int, default=80, help="tổng tối đa mỗi video sau khi bổ sung")
    ap.add_argument("--force", action="store_true", help="cho phép ghi đè (nguy hiểm khi đã có người gán nhãn)")
    a = ap.parse_args()
    run_topup(a) if a.topup > 0 else run_first(a)


if __name__ == "__main__":
    main()
