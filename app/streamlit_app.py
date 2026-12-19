"""CommentRadar — demo: nhập kênh -> 100 bình luận -> dự đoán cảm xúc -> biểu đồ.

Chạy:  streamlit run app/streamlit_app.py
Chế độ mặc định dùng dữ liệu TÍNH SẴN (demo_data/*.json, tạo bằng scripts/11_precompute_demo.py) nên chạy ổn định khi quay video.
Chế độ 'Nhập kênh mới' gọi YouTube API trực tiếp (cần YOUTUBE_API_KEY trong biến môi trường hoặc .streamlit/secrets.toml).
"""
import os
import sys
from datetime import datetime, timezone
from pathlib import Path

import altair as alt
import pandas as pd
import streamlit as st

sys.path.insert(0, str(Path(__file__).resolve().parent))
import demo_lib as D  # noqa: E402

PAPER, INK, MUTED, LINE = "#F2F5F4", "#14262B", "#5B6B70", "#D6DEDC"
VN2LABEL = {v: k for k, v in D.LABEL_VN.items()}

st.set_page_config(page_title="CommentRadar", page_icon="📡", layout="wide")
st.markdown(f"""
<style>
  .block-container {{ padding-top: 2.2rem; max-width: 1180px; }}
  h1 {{ font-weight: 750; letter-spacing: -0.02em; font-size: 2.15rem !important; padding-bottom: .2rem; }}
  .cr-lede {{ color: {MUTED}; margin: -.3rem 0 1.4rem; max-width: 64ch; font-size: 1.02rem; }}
  .cr-big {{ font-size: 3.4rem; font-weight: 750; line-height: 1; letter-spacing: -0.03em; }}
  .cr-sub {{ color: {MUTED}; font-size: .95rem; margin: .25rem 0 1rem; }}
  .cr-row {{ display: flex; align-items: center; gap: .65rem; padding: .42rem 0; border-bottom: 1px solid {LINE}; }}
  .cr-row b {{ font-weight: 650; min-width: 5.4rem; }}
  .cr-sw {{ width: .95rem; height: .95rem; border-radius: 3px; flex: none; }}
  .cr-note {{ background: #fff; border-left: 4px solid #14414A; padding: .7rem 1rem; border-radius: 0 8px 8px 0;
              margin-top: 1rem; font-size: .95rem; line-height: 1.5; }}
  .cr-foot {{ color: {MUTED}; font-size: .85rem; margin-top: 2.2rem; max-width: 80ch; }}
  div[data-testid="stToolbar"] {{ visibility: hidden; }}
  footer {{ visibility: hidden; }}
</style>
""", unsafe_allow_html=True)


# ---------------------------------------------------------------- tiện ích hiển thị (tương thích nhiều bản Streamlit)
def show_chart(chart):
    try:
        st.altair_chart(chart, theme=None, width="content")
    except TypeError:
        st.altair_chart(chart, theme=None, use_container_width=False)


def show_df(df):
    try:
        st.dataframe(df, hide_index=True, width="stretch")
    except TypeError:
        st.dataframe(df, hide_index=True, use_container_width=True)


def vn(x, d=2):
    return f"{x:.{d}f}".replace(".", ",")


def vdate(iso):
    return datetime.strptime(iso[:10], "%Y-%m-%d").strftime("%d/%m/%Y")


def shorten(s, n):
    s = " ".join(str(s).split())
    return s if len(s) <= n else s[: n - 1] + "…"


@st.cache_resource(show_spinner=False)
def classic_models():
    return D.load_classic_models()


@st.cache_data(show_spinner=False)
def quality_table():
    return D.load_quality()


def api_key():
    try:
        k = st.secrets.get("YOUTUBE_API_KEY")
    except Exception:  # noqa: BLE001
        k = None
    return k or os.environ.get("YOUTUBE_API_KEY")


# ---------------------------------------------------------------- hiển thị kết quả
def waffle(payload, model, show_text):
    titles = {v["id"]: v["title"] for v in payload["videos"]}
    items = sorted(payload["comments"], key=lambda c: (D.LABELS.index(c["pred"][model]), -c["likes"]))
    df = pd.DataFrame([{"col": i % 10, "row": i // 10, "Nhãn": D.LABEL_VN[c["pred"][model]],
                        "Bình luận": shorten(c["text"], 130) if show_text else "(đã ẩn: dữ liệu quá hạn 30 ngày)",
                        "Video": shorten(titles.get(c["video_id"], ""), 60)} for i, c in enumerate(items)])
    rows = int(df["row"].max()) + 1
    return (alt.Chart(df).mark_rect(cornerRadius=3, stroke=PAPER, strokeWidth=3)
            .encode(x=alt.X("col:O", axis=None), y=alt.Y("row:O", axis=None, sort="ascending"),
                    color=alt.Color("Nhãn:N", legend=None, scale=alt.Scale(domain=list(D.LABEL_VN.values()),
                                                                          range=[D.COLORS[l] for l in D.LABELS])),
                    tooltip=["Nhãn", "Bình luận", "Video"])
            .properties(width=380, height=38 * rows).configure_view(strokeWidth=0).configure(background=PAPER))


def stacked_bar(df, y, title_y=None, height=None):
    h = height or max(120, 34 * df[y].nunique() + 30)
    return (alt.Chart(df).mark_bar(cornerRadius=2)
            .encode(y=alt.Y(f"{y}:N", sort=None, title=title_y, axis=alt.Axis(labelLimit=330, labelFontSize=12)),
                    x=alt.X("n:Q", stack="normalize", axis=alt.Axis(format="%", title=None)),
                    color=alt.Color("Nhãn:N", legend=alt.Legend(orient="top", title=None),
                                    scale=alt.Scale(domain=list(D.LABEL_VN.values()), range=[D.COLORS[l] for l in D.LABELS])),
                    order=alt.Order("ord:Q"), tooltip=[y, "Nhãn", "n"])
            .properties(height=h, width=640).configure(background=PAPER).configure_view(strokeWidth=0))


def render(payload):
    ch = payload["channel"]
    is_expired = D.expired(payload)
    models = [m for m in D.MODEL_ORDER if m in payload["models"]]
    quality = quality_table()

    def model_label(m):
        return D.MODEL_VN[m]

    default = "visobert_offtheshelf" if "visobert_offtheshelf" in models else models[0]
    model = st.selectbox("Mô hình dự đoán", models, index=models.index(default), format_func=model_label,
                         help="Mỗi mô hình đọc cùng một bộ bình luận. Xem tab 'Độ tin cậy' để biết mô hình nào đáng tin hơn.")
    if is_expired:
        st.error(f"Dữ liệu này lấy ngày {vdate(payload['fetched_at'])}, đã quá {D.CACHE_MAX_DAYS} ngày. Theo điều khoản YouTube API, "
                 "nội dung bình luận được ẩn; hãy chạy lại scripts/11_precompute_demo.py để làm mới.")

    labels = D.labels_for(payload, model)
    sh = D.shares(labels)
    counts = {l: labels.count(l) for l in D.LABELS}
    net = round((sh["pos"] - sh["neg"]) * 100)
    fetched = datetime.strptime(payload["fetched_at"], "%Y-%m-%dT%H:%M:%SZ").strftime("%d/%m/%Y")

    left, right = st.columns([5, 6], gap="large")
    with left:
        show_chart(waffle(payload, model, show_text=not is_expired))
        st.caption("Mỗi ô là một bình luận, xếp theo nhãn dự đoán. Rê chuột lên ô để đọc bình luận.")
    with right:
        st.markdown(f"**{ch['title']}**")
        st.markdown(f"<div class='cr-sub'>{len(labels)} bình luận mới nhất từ {len(payload['videos'])} video, lấy ngày {fetched}</div>",
                    unsafe_allow_html=True)
        sign = "+" if net > 0 else ("\u2212" if net < 0 else "")
        st.markdown(f"<div class='cr-big'>{sign}{abs(net)}</div><div class='cr-sub'>điểm cảm xúc ròng (tỷ lệ tích cực trừ tiêu cực, theo {model_label(model)})</div>",
                    unsafe_allow_html=True)
        for l in D.LABELS:
            st.markdown(f"<div class='cr-row'><span class='cr-sw' style='background:{D.COLORS[l]}'></span><b>{D.LABEL_VN[l]}</b>"
                        f"<span>{counts[l]} bình luận ({sh[l]:.0%})</span></div>", unsafe_allow_html=True)
        q = None if quality is None or quality.empty else quality[quality.model == model]
        if q is not None and len(q):
            r = q.iloc[0]
            st.markdown(f"<div class='cr-note'>Trên {int(r.n_yt)} bình luận YouTube do người gán nhãn, mô hình này đạt F1-macro "
                        f"<b>{vn(r.f1_yt)}</b> (trên bộ UIT-VSFC: {vn(r.f1_uit)}). Hãy dùng để xem xu hướng của cả kênh, "
                        f"không dùng để kết luận từng bình luận.</div>", unsafe_allow_html=True)

    t_comments, t_models, t_videos, t_quality = st.tabs(["Bình luận theo nhãn", "So sánh mô hình", "Theo video", "Độ tin cậy"])

    with t_comments:
        if is_expired:
            st.info("Nội dung bình luận đã ẩn vì dữ liệu quá hạn.")
        else:
            titles = {v["id"]: v["title"] for v in payload["videos"]}
            tabs = st.tabs([f"{D.LABEL_VN[l]} ({counts[l]})" for l in D.LABELS])
            for tab, l in zip(tabs, D.LABELS):
                with tab:
                    rows = [c for c in payload["comments"] if c["pred"][model] == l]
                    if not rows:
                        st.caption("Không có bình luận nào ở nhãn này.")
                        continue
                    df = pd.DataFrame([{"Bình luận": c["text"], "Video": shorten(titles.get(c["video_id"], ""), 50),
                                        "Lượt thích": c["likes"], "Ngày đăng": c["published_date"]} for c in rows])
                    show_df(df.sort_values("Lượt thích", ascending=False).head(50))

    with t_models:
        st.markdown("Cùng 100 bình luận, mỗi mô hình đọc ra một tỷ lệ khác nhau. Khác biệt này cho thấy mức bất định của việc "
                    "dự đoán cảm xúc bình luận mạng xã hội.")
        rows = []
        for m in models:
            lab = D.labels_for(payload, m)
            name = D.MODEL_VN[m]
            if quality is not None and not quality.empty and m in set(quality.model):
                name += f"  (F1 {vn(quality[quality.model == m].f1_yt.iloc[0])})"
            for l in D.LABELS:
                rows.append({"Mô hình": name, "Nhãn": D.LABEL_VN[l], "n": lab.count(l), "ord": D.LABELS.index(l)})
        show_chart(stacked_bar(pd.DataFrame(rows), "Mô hình"))
        st.caption("Số trong ngoặc là F1-macro của mô hình trên bình luận YouTube do người gán nhãn (đo trong đồ án).")

    with t_videos:
        titles = {v["id"]: v["title"] for v in payload["videos"]}
        rows = []
        per = {}
        for c in payload["comments"]:
            per.setdefault(c["video_id"], []).append(c["pred"][model])
        for vid, lab in per.items():
            name = f"{shorten(titles.get(vid, vid), 48)} ({len(lab)})"
            for l in D.LABELS:
                rows.append({"Video": name, "Nhãn": D.LABEL_VN[l], "n": lab.count(l), "ord": D.LABELS.index(l)})
        show_chart(stacked_bar(pd.DataFrame(rows), "Video"))
        st.caption("Mỗi video chỉ có vài bình luận nên tỷ lệ từng video chỉ mang tính tham khảo.")

    with t_quality:
        if quality is None or quality.empty:
            st.info("Chưa có results/experiments.csv hợp lệ. Chạy lại các script 06–09 để hiện bảng này.")
        else:
            st.markdown("Chất lượng của từng mô hình, đo trong đồ án trên bình luận YouTube **do người gán nhãn** "
                        "(hai người gán độc lập, người thứ ba phân xử). Mô hình học máy chỉ được huấn luyện trên UIT-VSFC.")
            t = quality.assign(**{"Mô hình": quality.model.map(D.MODEL_VN)})
            t = pd.DataFrame({"Mô hình": t["Mô hình"], "F1-macro UIT-VSFC": t.f1_uit.map(lambda x: vn(x, 3)),
                              "F1-macro YouTube": t.f1_yt.map(lambda x: vn(x, 3)),
                              "Độ sụt": t.delta.map(lambda x: vn(x, 3).replace("-", "\u2212")),
                              "F1 lớp trung tính (YouTube)": t.f1_neu_yt.map(lambda x: vn(x, 3))})
            show_df(t)
            st.caption("Mô hình học máy giảm mạnh khi chuyển từ phản hồi sinh viên (UIT-VSFC) sang bình luận YouTube: đó là phát hiện "
                       "chính của đồ án về lệch phân bố dữ liệu. ViSoBERT có sẵn đã được fine-tune trên UIT-VSFC nên điểm cao ở cột UIT-VSFC "
                       "không phải zero-shot.")

    st.markdown("<div class='cr-foot'>Dữ liệu lấy bằng YouTube Data API chính thức. Chỉ lưu nội dung bình luận, ngày đăng, lượt thích và mã video; "
                "không lưu tên người bình luận. Bản lưu có hạn 30 ngày theo điều khoản YouTube.</div>", unsafe_allow_html=True)


# ---------------------------------------------------------------- trang chính
st.title("Radar cảm xúc bình luận YouTube")
st.markdown("<div class='cr-lede'>Chọn một kênh, lấy 100 bình luận mới nhất, và xem các mô hình học máy đoán cảm xúc "
            "(tích cực, tiêu cực, trung tính) của từng bình luận.</div>", unsafe_allow_html=True)

mode = st.radio("Nguồn dữ liệu", ["Kênh đã tính sẵn", "Nhập kênh mới"], horizontal=True, label_visibility="collapsed")

if mode == "Kênh đã tính sẵn":
    payloads = D.load_payloads()
    if not payloads:
        st.info("Chưa có kênh nào được tính sẵn. Chạy lệnh sau rồi tải lại trang:")
        st.code("python scripts/11_precompute_demo.py --channels @tenkenh", language="bash")
    else:
        names = [f"{p['channel']['title']}  ({len(p['comments'])} bình luận, lấy ngày {vdate(p['fetched_at'])})" for p in payloads]
        i = st.selectbox("Kênh", range(len(payloads)), format_func=lambda k: names[k])
        render(payloads[i])
else:
    st.caption("Gọi YouTube API trực tiếp: mất vài chục giây và dùng khoảng 10 đơn vị hạn mức. Khi quay video nên dùng kênh đã tính sẵn.")
    c1, c2 = st.columns([4, 1], vertical_alignment="bottom") if hasattr(st, "columns") else (st, st)
    q = c1.text_input("Kênh", placeholder="@tenkenh hoặc đường dẫn youtube.com/@tenkenh")
    go = c2.button("Phân tích", type="primary")
    if go:
        key = api_key()
        if not key:
            st.error("Chưa có API key. Đặt biến môi trường YOUTUBE_API_KEY (hoặc .streamlit/secrets.toml) rồi chạy lại ứng dụng.")
        else:
            try:
                with st.spinner("Đang lấy bình luận từ YouTube..."):
                    fetched = D.fetch_channel_comments(key, q)
                with st.spinner(f"Đang dự đoán {len(fetched['comments'])} bình luận..."):
                    preds = D.predict_all([c["text"] for c in fetched["comments"]], classic_models(), use_visobert=True, log=st.warning)
                st.session_state["live"] = D.build_payload(fetched, preds)
            except (D.ApiError, ValueError) as e:
                st.error(str(e))
    if "live" in st.session_state:
        render(st.session_state["live"])
        if st.button("Lưu thành kênh đã tính sẵn"):
            st.success(f"Đã lưu {D.save_payload(st.session_state['live'])}")
