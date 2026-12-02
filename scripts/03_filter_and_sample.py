"""Lọc và chọn pool 900 bình luận: 700 mẫu chính + 200 dự phòng.

Chạy từ thư mục D:\\CommentRadar:
    python scripts/03_filter_and_sample.py

Có thể thay đổi tham số:
    python scripts/03_filter_and_sample.py --pool-size 900 --main-size 700 --reserve-size 200 --per-video-cap 60 --seed 42

Các đầu ra:
    data/labeling/calibration.csv
    data/processed/youtube_pool_900.csv
    data/processed/youtube_sample.csv          (700 mẫu chính; giữ tên để tương thích script gán nhãn)
    data/processed/youtube_reserve_200.csv
    reports/youtube_filter_report.md
    reports/youtube_filter_counts.csv
"""
import argparse
import hashlib
import re
from pathlib import Path

import pandas as pd

RAW = Path("data/raw/youtube/comments_raw.csv")
POOL_OUT = Path("data/processed/youtube_pool_900.csv")
MAIN_OUT = Path("data/processed/youtube_sample.csv")
RESERVE_OUT = Path("data/processed/youtube_reserve_200.csv")
CALIB_OUT = Path("data/labeling/calibration.csv")
REPORT = Path("reports/youtube_filter_report.md")
COUNTS_OUT = Path("reports/youtube_filter_counts.csv")

EMOJI = re.compile(
    "[\U0001F300-\U0001FAFF\u2600-\u27BF\U0001F000-\U0001F2FF"
    "\u2B00-\u2BFF\uFE0F\u200D]"
)
URL = re.compile(r"https?://|www\.|\b\w+\.(?:com|vn|net|org|me)\b", re.I)
PHONE = re.compile(r"(?:\+?84|0)\d{8,10}")
NO_DIACRITICS = re.compile(
    r"[àáảãạăằắẳẵặâầấẩẫậèéẻẽẹêềếểễệìíỉĩịòóỏõọôồốổỗộơờớởỡợ"
    r"ùúủũụưừứửữựỳýỷỹỵđ]",
    re.I,
)


def uid_of(comment_id: str) -> str:
    return hashlib.sha256(str(comment_id).encode("utf-8")).hexdigest()[:12]


def norm(s: str) -> str:
    return re.sub(r"\s+", " ", str(s).strip().lower())


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--pool-size", type=int, default=900)
    ap.add_argument("--main-size", type=int, default=700)
    ap.add_argument("--reserve-size", type=int, default=200)
    ap.add_argument("--per-video-cap", type=int, default=60)
    ap.add_argument("--max-tokens", type=int, default=60)
    ap.add_argument("--seed", type=int, default=42)
    ap.add_argument(
        "--calibration",
        type=int,
        default=30,
        help="Số bình luận tách riêng để hiệu chuẩn rubric; không thuộc pool 900.",
    )
    a = ap.parse_args()

    if a.pool_size != a.main_size + a.reserve_size:
        ap.error("--pool-size phải bằng --main-size + --reserve-size.")
    if min(a.pool_size, a.main_size, a.reserve_size, a.per_video_cap) < 1:
        ap.error("Các kích thước pool/mẫu và per-video-cap phải >= 1.")
    if a.calibration < 0:
        ap.error("--calibration phải >= 0.")
    if not RAW.exists():
        raise FileNotFoundError(f"Không tìm thấy dữ liệu đầu vào: {RAW}")

    df = pd.read_csv(RAW)
    required = {"comment_id", "video_id", "text"}
    missing = required - set(df.columns)
    if missing:
        raise ValueError(f"comments_raw.csv thiếu cột bắt buộc: {sorted(missing)}")

    n_raw = len(df)
    df["text"] = df["text"].fillna("").astype(str)
    df["n_tokens"] = df["text"].str.split().str.len()

    steps = []

    def drop(mask, reason):
        nonlocal df
        count = int(mask.sum())
        steps.append((reason, count, len(df) - count))
        df = df.loc[~mask].copy()

    # Lọc tuần tự: mỗi bình luận chỉ được tính ở bước đầu tiên khiến nó bị loại.
    drop(df["text"].str.strip().eq(""), "Bình luận rỗng")
    drop(df["text"].str.contains(r"\n", regex=True, na=False),
         "Bình luận nhiều dòng")
    drop(df["n_tokens"].gt(a.max_tokens),
         f"Bình luận dài hơn {a.max_tokens} token")
    drop(df["text"].map(norm).duplicated(keep="first"),
         "Bình luận trùng sau chuẩn hóa")

    n_after_filter = len(df)

    df = df.assign(
        uid=df["comment_id"].map(uid_of),
        flag_has_emoji=df["text"].str.contains(EMOJI, na=False),
        flag_emoji_only=df["text"].map(
            lambda t: bool(t.strip())
            and not re.sub(EMOJI, "", t).strip(" \t.,!?…")
        ),
        flag_has_url_or_phone=(
            df["text"].str.contains(URL, na=False)
            | df["text"].str.contains(PHONE, na=False)
        ),
        flag_very_short=df["n_tokens"].le(2),
        flag_no_diacritics=~df["text"].str.contains(
            NO_DIACRITICS, na=False
        ),
    )

    if df["uid"].duplicated().any():
        raise ValueError("UID bị trùng; cần kiểm tra comment_id trong dữ liệu nguồn.")

    # Tách calibration trước, không giao với pool chính/dự phòng.
    if len(df) < a.calibration:
        raise ValueError(
            f"Không đủ dữ liệu để tách {a.calibration} calibration; hiện có {len(df)}."
        )
    calib = df.sample(n=a.calibration, random_state=a.seed + 1)
    remaining = df.loc[~df["uid"].isin(calib["uid"])].copy()
    n_after_calibration = len(remaining)

    # Giới hạn tối đa số bình luận trên mỗi video sau khi xáo trộn có seed cố định.
    candidates = (
        remaining.sample(frac=1, random_state=a.seed)
        .groupby("video_id", sort=False)
        .head(a.per_video_cap)
        .copy()
    )
    n_candidates = len(candidates)
    n_removed_by_cap = n_after_calibration - n_candidates

    if n_candidates < a.pool_size:
        raise ValueError(
            f"Chỉ còn {n_candidates} ứng viên sau trần {a.per_video_cap}/video, "
            f"không đủ để tạo pool {a.pool_size}. Không tạo/ghi đè các file đầu ra. "
            "Hãy kiểm tra dữ liệu hoặc điều chỉnh per-video-cap."
        )

    # Chọn pool đúng 900, sau đó chia ngẫu nhiên, không giao nhau: 700 + 200.
    pool = candidates.sample(n=a.pool_size, random_state=a.seed + 2).copy()
    pool_split = pool.sample(frac=1, random_state=a.seed + 3).copy()
    main_sample = pool_split.iloc[:a.main_size].copy()
    reserve_sample = pool_split.iloc[a.main_size:].copy()

    # Sắp xếp UID chỉ để file dễ đối chiếu; không làm thay đổi thành phần mẫu.
    pool = pool.sort_values("uid")
    main_sample = main_sample.sort_values("uid")
    reserve_sample = reserve_sample.sort_values("uid")
    calib = calib.sort_values("uid")

    # Kiểm tra kích thước và tính không giao nhau trước khi ghi file.
    assert len(pool) == a.pool_size
    assert len(main_sample) == a.main_size
    assert len(reserve_sample) == a.reserve_size
    assert set(main_sample["uid"]).isdisjoint(set(reserve_sample["uid"]))
    assert set(pool["uid"]) == (
        set(main_sample["uid"]) | set(reserve_sample["uid"])
    )
    assert set(pool["uid"]).isdisjoint(set(calib["uid"]))

    # Giữ các cột sẵn có; các cột cờ chỉ phục vụ phân tích, không đưa vào phiếu nhãn.
    preferred_cols = [
        "uid", "video_id", "published_date", "like_count", "text", "n_tokens"
    ]
    flag_cols = [c for c in pool.columns if c.startswith("flag_")]
    output_cols = [c for c in preferred_cols + flag_cols if c in pool.columns]

    for path in (POOL_OUT, MAIN_OUT, RESERVE_OUT, CALIB_OUT, REPORT, COUNTS_OUT):
        path.parent.mkdir(parents=True, exist_ok=True)

    pool[output_cols].to_csv(POOL_OUT, index=False, encoding="utf-8-sig")
    # Tên youtube_sample.csv được giữ cho script 04_make_label_sheets.py đang dùng.
    main_sample[output_cols].to_csv(MAIN_OUT, index=False, encoding="utf-8-sig")
    reserve_sample[output_cols].to_csv(
        RESERVE_OUT, index=False, encoding="utf-8-sig"
    )
    calib[["uid", "text"]].assign(label="", note="").to_csv(
        CALIB_OUT, index=False, encoding="utf-8-sig"
    )

    # Log đếm từng giai đoạn, dùng số đếm thực tế của lần chạy này.
    count_rows = [
        {"stage": "Raw comments", "removed": 0, "remaining": n_raw},
    ]
    count_rows.extend(
        {"stage": reason, "removed": removed, "remaining": remaining_count}
        for reason, removed, remaining_count in steps
    )
    count_rows.extend([
        {"stage": "After four filtering steps", "removed": 0,
         "remaining": n_after_filter},
        {"stage": "Calibration split", "removed": len(calib),
         "remaining": n_after_calibration},
        {"stage": f"Per-video cap ({a.per_video_cap}/video)",
         "removed": n_removed_by_cap, "remaining": n_candidates},
        {"stage": "Selected pool", "removed": n_candidates - len(pool),
         "remaining": len(pool)},
        {"stage": "Main labeling set", "removed": 0,
         "remaining": len(main_sample)},
        {"stage": "Reserve set", "removed": 0,
         "remaining": len(reserve_sample)},
    ])
    pd.DataFrame(count_rows).to_csv(
        COUNTS_OUT, index=False, encoding="utf-8-sig"
    )

    lines = [
        "# Báo cáo lọc & chọn mẫu bình luận YouTube",
        "",
        f"- Bình luận thô: **{n_raw}**",
    ]
    lines.extend(
        f"- Loại ({reason}): **{removed}**; còn lại: **{remaining_count}**"
        for reason, removed, remaining_count in steps
    )
    lines.extend([
        f"- Còn lại sau 4 bước lọc: **{n_after_filter}**",
        f"- Tách calibration: **{len(calib)}**",
        f"- Còn lại sau calibration: **{n_after_calibration}**",
        f"- Ứng viên sau trần {a.per_video_cap}/video: **{n_candidates}**",
        f"- Không được chọn vào pool: **{n_candidates - len(pool)}**",
        f"- Pool được chọn: **{len(pool)}**",
        f"- Mẫu chính để gán nhãn A/B: **{len(main_sample)}**",
        f"- Mẫu dự phòng, chưa gán nhãn: **{len(reserve_sample)}**",
        f"- Seed: **{a.seed}**",
        "",
        "## Phân bố theo video trong pool 900",
        "",
        pool["video_id"].value_counts().to_markdown(),
        "",
        "## Phân bố theo video trong mẫu chính 700",
        "",
        main_sample["video_id"].value_counts().to_markdown(),
        "",
        "## Cờ gợi ý trong mẫu chính (không phải nhãn cảm xúc)",
        "",
    ])
    lines.extend(
        f"- {c}: {int(main_sample[c].sum())} "
        f"({main_sample[c].mean():.1%})"
        for c in flag_cols
    )
    lines.extend([
        "",
        "## Kiểm tra tính toàn vẹn",
        "",
        "- Main 700 và reserve 200 không giao nhau theo UID: **ĐẠT**",
        "- Hợp của main 700 và reserve 200 bằng pool 900: **ĐẠT**",
        "- Calibration không giao với pool 900: **ĐẠT**",
        "",
        "## Các file đầu ra",
        "",
        f"- `{POOL_OUT.as_posix()}`",
        f"- `{MAIN_OUT.as_posix()}`",
        f"- `{RESERVE_OUT.as_posix()}`",
        f"- `{CALIB_OUT.as_posix()}`",
        f"- `{COUNTS_OUT.as_posix()}`",
    ])

    report_text = "\n".join(lines) + "\n"
    REPORT.write_text(report_text, encoding="utf-8")
    print(report_text)
    print("Đã tạo pool 900, mẫu chính 700, dự phòng 200 và log đếm.")


if __name__ == "__main__":
    main()
