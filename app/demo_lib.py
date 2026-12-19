"""Thư viện cho ứng dụng demo CommentRadar (Streamlit) và script pre-compute.

Luồng: nhập kênh -> lấy ~100 bình luận cấp cao nhất từ các video mới nhất (YouTube Data API chính thức)
       -> dự đoán cảm xúc bằng các mô hình đã đánh giá trong đồ án -> đóng gói JSON để vẽ biểu đồ.

Tuân thủ điều khoản YouTube API Services:
  - chỉ dùng API chính thức (không cào dữ liệu);
  - KHÔNG lưu tên, mã kênh hay ảnh đại diện của người bình luận; chỉ lưu nội dung, ngày đăng, lượt thích, mã video;
  - dữ liệu lưu (cache pre-compute) có hạn 30 ngày: sau hạn ứng dụng ẩn nội dung bình luận (CACHE_MAX_DAYS).
"""
import hashlib
import importlib.util
import json
import re
import sys
from datetime import datetime, timezone
from pathlib import Path
from urllib.parse import unquote

import pandas as pd

ROOT = Path(__file__).resolve().parents[1]
SCRIPTS = ROOT / "scripts"
sys.path.insert(0, str(SCRIPTS))
import common as C  # noqa: E402

API = "https://www.googleapis.com/youtube/v3"
CACHE_MAX_DAYS = 30
LABELS = C.LABELS  # pos, neg, neu
LABEL_VN = {"pos": "Tích cực", "neg": "Tiêu cực", "neu": "Trung tính"}
COLORS = {"pos": "#2F8F6B", "neg": "#C2453B", "neu": "#8C96A4"}
MODEL_VN = {
    "visobert_offtheshelf": "ViSoBERT có sẵn",
    "lexicon_builtin": "Từ điển cảm xúc",
    "logreg": "Logistic Regression",
    "linear_svm": "SVM tuyến tính",
    "naive_bayes": "Naive Bayes",
    "random_forest": "Random Forest",
}
MODEL_ORDER = list(MODEL_VN)
CLASSIC = ["naive_bayes", "linear_svm", "logreg", "random_forest"]


class ApiError(Exception):
    """Lỗi từ YouTube API, kèm thông báo tiếng Việt cho người dùng."""


# ---------------------------------------------------------------- nhập kênh
def parse_channel_input(text):
    s = (text or "").strip()
    if not s:
        raise ValueError("Hãy nhập tên kênh (ví dụ @tenkenh) hoặc đường dẫn kênh.")
    m = re.search(r"youtube\.com/channel/(UC[\w-]{22})", s)
    if m:
        return {"id": m.group(1)}
    m = re.search(r"youtube\.com/@([\w.\-%]+)", s)
    if m:
        return {"handle": "@" + unquote(m.group(1))}
    if re.fullmatch(r"UC[\w-]{22}", s):
        return {"id": s}
    if s.startswith("@") and len(s) > 1:
        return {"handle": s}
    if re.search(r"youtube\.com/(c|user)/", s):
        raise ValueError("Đường dẫn dạng /c/ hoặc /user/ chưa được hỗ trợ. Dùng @tên-kênh hoặc đường dẫn /channel/UC...")
    if re.fullmatch(r"[\w.\-]{3,}", s):
        return {"handle": "@" + s}
    raise ValueError("Không nhận ra kênh. Dùng @tên-kênh, mã kênh UC... hoặc đường dẫn youtube.com/@tên-kênh.")


def slugify(s):
    s = re.sub(r"[^\w]+", "-", s.strip().lower(), flags=re.UNICODE).strip("-")
    return s or "kenh"


# ---------------------------------------------------------------- YouTube API
def _get(session, path, params, key):
    r = session.get(f"{API}/{path}", params={**params, "key": key}, timeout=30)
    if r.status_code == 200:
        return r.json()
    reason = ""
    try:
        reason = r.json()["error"]["errors"][0]["reason"]
    except Exception:  # noqa: BLE001
        pass
    if r.status_code == 403 and reason in ("quotaExceeded", "dailyLimitExceeded", "rateLimitExceeded"):
        raise ApiError("Đã hết hạn mức YouTube API trong ngày. Hãy thử lại sau 14:00–15:00 (giờ Việt Nam) hoặc dùng kênh đã tính sẵn.")
    if r.status_code in (400, 403) and reason in ("keyInvalid", "accessNotConfigured", "forbidden"):
        raise ApiError("API key không hợp lệ hoặc chưa bật YouTube Data API v3.")
    raise ApiError(f"YouTube API trả lỗi {r.status_code} ({reason or 'không rõ nguyên nhân'}).")


def resolve_channel(session, key, parsed):
    params = {"part": "snippet,contentDetails"}
    params.update({"forHandle": parsed["handle"]} if "handle" in parsed else {"id": parsed["id"]})
    items = _get(session, "channels", params, key).get("items", [])
    if not items:
        raise ApiError("Không tìm thấy kênh này. Kiểm tra lại @tên-kênh hoặc đường dẫn.")
    it = items[0]
    return {"id": it["id"], "title": it["snippet"]["title"],
            "handle": it["snippet"].get("customUrl", parsed.get("handle", "")),
            "uploads": it["contentDetails"]["relatedPlaylists"]["uploads"]}


def recent_videos(session, key, uploads_playlist, n):
    data = _get(session, "playlistItems", {"part": "snippet,contentDetails", "playlistId": uploads_playlist, "maxResults": min(50, n)}, key)
    return [{"id": it["contentDetails"]["videoId"], "title": it["snippet"]["title"]} for it in data.get("items", [])][:n]


def fetch_channel_comments(key, channel_input, total=100, max_videos=15, per_video=20, session=None):
    """Lấy tối đa `total` bình luận cấp cao nhất, chia đều theo các video mới nhất. Không lưu thông tin người bình luận."""
    import requests
    session = session or requests.Session()
    ch = resolve_channel(session, key, parse_channel_input(channel_input))
    videos = recent_videos(session, key, ch["uploads"], max_videos)
    if not videos:
        raise ApiError("Kênh chưa có video công khai.")
    comments, used_videos = [], []
    for v in videos:
        if len(comments) >= total:
            break
        try:
            data = _get(session, "commentThreads", {"part": "snippet", "videoId": v["id"], "maxResults": min(100, per_video, total - len(comments)),
                                                     "order": "time", "textFormat": "plainText"}, key)
        except ApiError as e:
            if "403" in str(e) or "404" in str(e):   # video tắt bình luận / không còn: bỏ qua
                continue
            raise
        got = 0
        for it in data.get("items", []):
            sn = it["snippet"]["topLevelComment"]["snippet"]
            text = (sn.get("textDisplay") or "").strip()
            if not text:
                continue
            comments.append({"uid": hashlib.sha256(it["snippet"]["topLevelComment"]["id"].encode()).hexdigest()[:12],
                             "video_id": v["id"], "text": text, "published_date": sn.get("publishedAt", "")[:10],
                             "likes": int(sn.get("likeCount", 0))})  # cố ý KHÔNG lấy authorDisplayName / authorChannelId
            got += 1
        if got:
            used_videos.append(v)
    if not comments:
        raise ApiError("Không lấy được bình luận nào (các video mới nhất có thể đã tắt bình luận).")
    return {"channel": {k: ch[k] for k in ("id", "title", "handle")}, "videos": used_videos, "comments": comments[:total],
            "fetched_at": datetime.now(timezone.utc).strftime("%Y-%m-%dT%H:%M:%SZ")}


# ---------------------------------------------------------------- mô hình và dự đoán
def _load_script(name):
    spec = importlib.util.spec_from_file_location(name, SCRIPTS / f"{name}.py")
    mod = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(mod)
    return mod


def load_classic_models(models_dir=ROOT / "models"):
    import joblib
    out = {}
    for name in CLASSIC:
        p = Path(models_dir) / f"{name}.joblib"
        if p.exists():
            out[name] = joblib.load(p)
    return out


def predict_classic(bundle, texts):
    prepared = C.prepare_texts(texts, bundle["tokenizer"], bundle["teencode"] == "on")
    return [str(x) for x in bundle["model"].predict(bundle["vectorizer"].transform(prepared))]


def predict_lexicon(texts):
    m = _load_script("07_baseline_lexicon")
    return m.predict(texts, m.load_lexicon(m.DEFAULT_LEXICON))


_VISOBERT = {}


def predict_visobert(texts, batch_size=32):
    """Cần transformers 4.x + torch. Nạp một lần, dùng lại."""
    m = _load_script("08_baseline_visobert")
    if not _VISOBERT:
        import torch
        from transformers import AutoModelForSequenceClassification
        device = "cuda" if torch.cuda.is_available() else "cpu"
        tok = m.load_tokenizer()
        model = AutoModelForSequenceClassification.from_pretrained(m.MODEL).to(device).eval()
        _VISOBERT.update(m=m, tok=tok, model=model, id2lab=m.map_labels(model.config.id2label), device=device)
    v = _VISOBERT
    return v["m"].predict_texts(list(texts), v["tok"], v["model"], v["id2lab"], batch_size, 128, v["device"])


def predict_all(texts, classic_models=None, use_visobert=True, log=print):
    """{tên mô hình: [nhãn]} cho mọi mô hình dùng được. Mô hình không chạy được bị bỏ qua kèm thông báo."""
    texts = list(texts)
    preds = {}
    if use_visobert:
        try:
            preds["visobert_offtheshelf"] = predict_visobert(texts)
        except Exception as e:  # noqa: BLE001
            log(f"Bỏ qua ViSoBERT: {type(e).__name__}: {str(e)[:120]}")
    preds["lexicon_builtin"] = predict_lexicon(texts)
    for name, bundle in (classic_models or {}).items():
        preds[name] = predict_classic(bundle, texts)
    return {k: preds[k] for k in MODEL_ORDER if k in preds}


# ---------------------------------------------------------------- đóng gói và đọc cache
def build_payload(fetched, preds):
    n = len(fetched["comments"])
    for name, p in preds.items():
        assert len(p) == n, f"{name}: số dự đoán {len(p)} khác số bình luận {n}"
    comments = [{**c, "pred": {name: p[i] for name, p in preds.items()}} for i, c in enumerate(fetched["comments"])]
    return {"version": 1, "channel": fetched["channel"], "fetched_at": fetched["fetched_at"], "videos": fetched["videos"],
            "models": list(preds), "comments": comments}


def save_payload(payload, demo_dir=ROOT / "demo_data"):
    Path(demo_dir).mkdir(parents=True, exist_ok=True)
    p = Path(demo_dir) / f"{slugify(payload['channel'].get('handle') or payload['channel']['title'])}.json"
    p.write_text(json.dumps(payload, ensure_ascii=False, indent=1), encoding="utf-8")
    return p


def load_payloads(demo_dir=ROOT / "demo_data"):
    out = []
    for p in sorted(Path(demo_dir).glob("*.json")):
        try:
            d = json.loads(p.read_text(encoding="utf-8"))
            if d.get("version") == 1 and d.get("comments"):
                out.append(d)
        except (json.JSONDecodeError, OSError):
            continue
    return out


def age_days(payload, now=None):
    t = datetime.strptime(payload["fetched_at"], "%Y-%m-%dT%H:%M:%SZ").replace(tzinfo=timezone.utc)
    return ((now or datetime.now(timezone.utc)) - t).total_seconds() / 86400


def expired(payload, now=None):
    return age_days(payload, now) > CACHE_MAX_DAYS


def labels_for(payload, model):
    return [c["pred"][model] for c in payload["comments"]]


def shares(labels):
    n = len(labels) or 1
    return {l: labels.count(l) / n for l in LABELS}


def load_quality(results_dir=ROOT / "results", config_id="underthesea-tc-word"):
    """Bảng chất lượng đo ở đồ án: F1-macro trên UIT-VSFC test và trên YouTube nhãn người, theo mô hình."""
    p = Path(results_dir) / "experiments.csv"
    if not p.exists():
        return None
    ex = pd.read_csv(p, keep_default_na=False)
    if len(C.check_integrity(ex)):
        return None
    ex = ex[ex["model"].isin(MODEL_VN) & (~ex["model"].isin(CLASSIC) | (ex["config_id"] == config_id))]
    rows = []
    for m in MODEL_ORDER:
        a = ex[(ex.model == m) & (ex.eval_set == "uit_test")]
        b = ex[(ex.model == m) & (ex.eval_set == "youtube_gold")]
        if a.empty or b.empty:
            continue
        rows.append({"model": m, "f1_uit": float(a.f1_macro.astype(float).mean()), "f1_yt": float(b.f1_macro.astype(float).mean()),
                     "f1_neu_yt": float(b.f1_neu.astype(float).mean()), "n_yt": int(b.n.astype(float).iloc[0])})
    df = pd.DataFrame(rows)
    if not df.empty:
        df["delta"] = df["f1_yt"] - df["f1_uit"]
    return df
