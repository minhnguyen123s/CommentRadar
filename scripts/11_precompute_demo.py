"""Pre-compute dữ liệu cho demo: kênh -> 100 bình luận -> dự đoán bằng mọi mô hình -> demo_data/<kênh>.json.

Vì sao pre-compute: lúc demo/quay video không phụ thuộc mạng, hạn mức API hay thời gian chạy mô hình.
Điều khoản YouTube: bản lưu chỉ được giữ tối đa 30 ngày; ứng dụng tự ẩn nội dung bình luận khi quá hạn.
Hãy pre-compute GẦN ngày demo/quay video, rồi xoá demo_data/*.json sau khi nộp.

Cần: YOUTUBE_API_KEY (biến môi trường), models/*.joblib (10_train_final_models.py), tuỳ chọn transformers<5 + torch cho ViSoBERT.
Chạy:  python scripts/11_precompute_demo.py --channels @kenh1 @kenh2 [--total 100] [--no-visobert]
"""
import argparse
import os
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "app"))
import demo_lib as D  # noqa: E402


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--channels", nargs="+", required=True, help="@tên-kênh, mã UC... hoặc đường dẫn kênh")
    ap.add_argument("--total", type=int, default=100)
    ap.add_argument("--videos", type=int, default=15, help="số video mới nhất xét tối đa")
    ap.add_argument("--per-video", type=int, default=20)
    ap.add_argument("--no-visobert", action="store_true")
    a = ap.parse_args()
    key = os.environ.get("YOUTUBE_API_KEY")
    if not key:
        sys.exit("Thiếu biến môi trường YOUTUBE_API_KEY.")
    classic = D.load_classic_models()
    print(f"Mô hình học máy đã lưu: {list(classic) or 'không có (chạy scripts/10_train_final_models.py)'}")
    for ch in a.channels:
        try:
            fetched = D.fetch_channel_comments(key, ch, a.total, a.videos, a.per_video)
        except (D.ApiError, ValueError) as e:
            print(f"[{ch}] LỖI: {e}")
            continue
        n = len(fetched["comments"])
        print(f"[{ch}] {fetched['channel']['title']}: {n} bình luận từ {len(fetched['videos'])} video. Đang dự đoán...")
        preds = D.predict_all([c["text"] for c in fetched["comments"]], classic, use_visobert=not a.no_visobert)
        p = D.save_payload(D.build_payload(fetched, preds))
        print(f"    đã lưu {p} | mô hình: {', '.join(preds)}")
        for m, labels in preds.items():
            s = D.shares(labels)
            print(f"      {D.MODEL_VN[m]:22s} tích cực {s['pos']:.0%} | tiêu cực {s['neg']:.0%} | trung tính {s['neu']:.0%}")


if __name__ == "__main__":
    main()
