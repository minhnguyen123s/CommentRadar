"""Làm mới (refresh) bình luận đã lưu — chạy tối thiểu 30 ngày/lần.

Lý do: YouTube API Services - Developer Policies mục III.E.4.d: dữ liệu "Non-Authorized Data" (bình luận công khai
lấy bằng API key) chỉ được lưu tạm tối đa 30 ngày dương lịch; sau đó phải XOÁ hoặc LÀM MỚI từ API.

Script này gọi comments.list theo comment_id (tối đa 50 id/request, 1 đơn vị quota/request):
  - bình luận còn tồn tại  -> cập nhật text + fetched_at
  - bình luận đã bị xoá    -> xoá khỏi dữ liệu thô, ghi vào reports/removed_comments.csv (để loại khỏi bộ nhãn)

Chạy:  python scripts/02b_refresh_youtube_comments.py
"""
import hashlib
import os
import sys
from datetime import datetime, timezone
from pathlib import Path

import pandas as pd
import requests

API = "https://www.googleapis.com/youtube/v3/comments"
RAW = Path("data/raw/youtube/comments_raw.csv")
REMOVED = Path("reports/removed_comments.csv")


def uid_of(comment_id: str) -> str:
    return hashlib.sha256(comment_id.encode()).hexdigest()[:12]


def main():
    key = os.environ.get("YOUTUBE_API_KEY")
    if not key:
        sys.exit("Thiếu biến môi trường YOUTUBE_API_KEY.")
    if not RAW.exists():
        sys.exit(f"Chưa có {RAW}.")
    df = pd.read_csv(RAW)
    now = datetime.now(timezone.utc).strftime("%Y-%m-%dT%H:%M:%SZ")
    alive = {}
    ids = df["comment_id"].tolist()
    session = requests.Session()
    requests_made = 0
    for i in range(0, len(ids), 50):
        batch = ids[i:i + 50]
        r = session.get(API, params={"part": "snippet", "id": ",".join(batch),
                                     "textFormat": "plainText", "key": key}, timeout=30)
        requests_made += 1
        if r.status_code != 200:
            sys.exit(f"Lỗi API {r.status_code}: {r.text[:200]} — dừng, không sửa dữ liệu.")
        for it in r.json().get("items", []):
            alive[it["id"]] = it["snippet"].get("textDisplay", "")

    gone = df[~df["comment_id"].isin(alive)]
    keep = df[df["comment_id"].isin(alive)].copy()
    keep["text"] = keep["comment_id"].map(alive)
    keep["fetched_at"] = now
    try:
        keep.to_csv(RAW, index=False, encoding="utf-8")
    except PermissionError:
        sys.exit(f"Không ghi được {RAW} (đang mở trong Excel/VS Code?). Đóng file rồi chạy lại; chưa có gì bị thay đổi.")
    if len(gone):
        REMOVED.parent.mkdir(exist_ok=True)
        pd.DataFrame({"uid": gone["comment_id"].map(uid_of), "removed_at": now}).to_csv(
            REMOVED, mode="a", header=not REMOVED.exists(), index=False)
    print(f"Làm mới xong: giữ {len(keep)}, xoá {len(gone)} (đã bị xoá trên YouTube). "
          f"Request: {requests_made} (= {requests_made} quota).")
    if len(gone):
        print("Nhớ loại các uid trong reports/removed_comments.csv khỏi file nhãn đang dùng.")


if __name__ == "__main__":
    main()
