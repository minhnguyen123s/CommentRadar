"""Tuần 1-3: thu thập bình luận YouTube qua YouTube Data API v3 CHÍNH THỨC (commentThreads.list).

Chuẩn bị:
  - Tạo API key trong Google Cloud Console (bật "YouTube Data API v3"), đặt vào biến môi trường:
        Linux/macOS:  export YOUTUBE_API_KEY="..."
        Windows PS:   $env:YOUTUBE_API_KEY="..."
    KHÔNG ghi key vào mã nguồn / không commit.
  - Sao chép config/videos.example.csv -> config/videos.csv và điền 15-20 video_id.

Chạy:  python scripts/02_collect_youtube_comments.py --max-per-video 80

Thiết kế theo điều khoản YouTube API Services - Developer Policies:
  - Chỉ dùng API chính thức (KHÔNG dùng công cụ cào/scrape trang YouTube: mục III.E.6, III.I.14).
  - Chỉ lấy bình luận cấp cao nhất (không lấy reply) -> đúng phạm vi "câu đơn, không hội thoại".
  - KHÔNG lưu tên tài khoản, channel id, ảnh đại diện của người bình luận.
  - Ghi `fetched_at` cho từng bình luận: dữ liệu API không được lưu quá 30 ngày nếu không làm mới
    (III.E.4.d) -> xem scripts/02b_refresh_youtube_comments.py.
  - Mỗi request commentThreads.list tốn 1 đơn vị quota (mặc định 10.000 đơn vị/ngày); log vào quota_log.csv.
"""
import argparse
import csv
import os
import sys
import time
from datetime import datetime, timezone
from pathlib import Path

import pandas as pd
import requests

API = "https://www.googleapis.com/youtube/v3/commentThreads"
RAW = Path("data/raw/youtube/comments_raw.csv")      # có comment_id -> KHÔNG commit (đã .gitignore)
QUOTA_LOG = Path("data/raw/youtube/quota_log.csv")
COLUMNS = ["comment_id", "video_id", "published_date", "fetched_at", "like_count", "text"]
UNITS_PER_REQUEST = 1  # commentThreads.list


class QuotaExceeded(Exception):
    pass


def fetch_page(session, params, retries=3):
    """Gọi API 1 lần, tự retry khi lỗi tạm thời. Trả về (json, status) hoặc ném QuotaExceeded."""
    for attempt in range(retries):
        r = session.get(API, params=params, timeout=30)
        if r.status_code == 200:
            return r.json(), "ok"
        reason = ""
        try:
            reason = r.json()["error"]["errors"][0]["reason"]
        except Exception:
            pass
        if r.status_code == 403 and reason in ("quotaExceeded", "dailyLimitExceeded", "rateLimitExceeded"):
            raise QuotaExceeded(reason)
        if r.status_code == 403 and reason == "commentsDisabled":
            return None, "commentsDisabled"
        if r.status_code == 404:
            return None, "videoNotFound"
        if r.status_code >= 500:
            time.sleep(2 ** attempt)
            continue
        return None, f"http_{r.status_code}_{reason}"
    return None, "retries_exhausted"


def save_raw(df, path):
    """Ghi CSV; nếu file đang bị khoá (Windows: đang mở trong Excel) thì lưu sang file tạm, KHÔNG làm mất dữ liệu."""
    try:
        df.to_csv(path, index=False, encoding="utf-8")
        return path
    except PermissionError:
        backup = path.with_name(f"comments_raw_UNSAVED_{datetime.now().strftime('%Y%m%d_%H%M%S')}.csv")
        df.to_csv(backup, index=False, encoding="utf-8")
        print(f"\nKHÔNG ghi được {path} (đang mở trong Excel/VS Code?). Đã lưu tạm vào {backup}.\n"
              "Đóng file đang mở, rồi gộp/đổi tên file tạm thành comments_raw.csv. ĐỪNG chạy lại thu thập.")
        return backup


def parse_items(items, video_id, fetched_at):
    rows = []
    for it in items:
        sn = it["snippet"]["topLevelComment"]["snippet"]
        rows.append({
            "comment_id": it["snippet"]["topLevelComment"]["id"],
            "video_id": video_id,
            "published_date": sn.get("publishedAt", "")[:10],
            "fetched_at": fetched_at,
            "like_count": sn.get("likeCount", 0),
            "text": sn.get("textDisplay", ""),   # với textFormat=plainText đây là văn bản thuần
            # cố ý KHÔNG lấy authorDisplayName / authorChannelId / authorProfileImageUrl
        })
    return rows


def collect_video(session, key, video_id, max_n, order):
    fetched_at = datetime.now(timezone.utc).strftime("%Y-%m-%dT%H:%M:%SZ")
    rows, requests_made, token, status = [], 0, None, "ok"
    while len(rows) < max_n:
        params = {"part": "snippet", "videoId": video_id, "maxResults": min(100, max_n - len(rows)),
                  "order": order, "textFormat": "plainText", "key": key}
        if token:
            params["pageToken"] = token
        data, status = fetch_page(session, params)
        requests_made += 1
        if data is None:
            break
        rows += parse_items(data.get("items", []), video_id, fetched_at)
        token = data.get("nextPageToken")
        if not token:
            break
    return rows[:max_n], requests_made, status


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--videos", default="config/videos.csv")
    ap.add_argument("--max-per-video", type=int, default=80,
                    help="trần số bình luận/video để dữ liệu đa dạng nguồn (15-20 video x 80 ~ 1.200-1.600)")
    ap.add_argument("--order", choices=["time", "relevance"], default="time",
                    help="time: mới nhất; relevance: nổi bật. Ghi lựa chọn vào Chương 3.")
    args = ap.parse_args()

    key = os.environ.get("YOUTUBE_API_KEY")
    if not key:
        sys.exit("Thiếu biến môi trường YOUTUBE_API_KEY (xem hướng dẫn đầu file).")
    if not Path(args.videos).exists():
        sys.exit(f"Thiếu {args.videos}. Sao chép config/videos.example.csv và điền video_id.")
    vids = pd.read_csv(args.videos, comment="#").dropna(subset=["video_id"])

    RAW.parent.mkdir(parents=True, exist_ok=True)
    existing = pd.read_csv(RAW) if RAW.exists() else pd.DataFrame(columns=COLUMNS)
    seen = set(existing["comment_id"])
    new_rows, total_units = [], 0
    session = requests.Session()
    new_log = not QUOTA_LOG.exists()
    with open(QUOTA_LOG, "a", newline="", encoding="utf-8") as lf:
        log = csv.writer(lf)
        if new_log:
            log.writerow(["timestamp_utc", "video_id", "requests", "quota_units", "comments_new", "status"])
        for vid in vids["video_id"]:
            try:
                rows, n_req, status = collect_video(session, key, vid, args.max_per_video, args.order)
            except QuotaExceeded as e:
                print(f"Hết quota ({e}). Dừng; chạy lại sau 00:00 giờ Thái Bình Dương (đã lưu phần đã lấy).")
                log.writerow([datetime.now(timezone.utc).isoformat(), vid, 0, 0, 0, f"quota:{e}"])
                break
            fresh = [r for r in rows if r["comment_id"] not in seen]
            seen.update(r["comment_id"] for r in fresh)
            new_rows += fresh
            units = n_req * UNITS_PER_REQUEST
            total_units += units
            log.writerow([datetime.now(timezone.utc).isoformat(), vid, n_req, units, len(fresh), status])
            print(f"{vid}: +{len(fresh)} bình luận mới, {n_req} request, {units} quota, trạng thái={status}")

    out = pd.concat([existing, pd.DataFrame(new_rows, columns=COLUMNS)], ignore_index=True)
    saved = save_raw(out, RAW)
    print(f"\nTổng bình luận trong {saved}: {len(out)} | quota dùng lần chạy này: {total_units}")


if __name__ == "__main__":
    main()
