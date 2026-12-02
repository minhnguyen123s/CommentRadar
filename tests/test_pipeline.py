"""Kiểm thử nhanh (chạy: python -m pytest -q tests  hoặc  python tests/test_pipeline.py)."""
import importlib.util
import sys
from pathlib import Path

from sklearn.metrics import cohen_kappa_score

ROOT = Path(__file__).resolve().parents[1]


def load(name):
    spec = importlib.util.spec_from_file_location(name, ROOT / "scripts" / f"{name}.py")
    mod = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(mod)
    return mod


def test_kappa_textbook_example():
    # Bảng 2x2 [[20,5],[10,15]]: po=0,7; pe=0,5 -> kappa=0,4
    a = ["y"] * 25 + ["n"] * 25
    b = ["y"] * 20 + ["n"] * 5 + ["y"] * 10 + ["n"] * 15
    assert abs(cohen_kappa_score(a, b) - 0.4) < 1e-9


def test_kappa_trap_accuracy_vs_kappa():
    # 85% đồng thuận thô nhưng lớp 'neu' áp đảo -> kappa thấp hơn nhiều (đúng ví dụ tự kiểm tra trong kế hoạch)
    a = ["neu"] * 90 + ["pos"] * 10
    b = ["neu"] * 80 + ["pos"] * 5 + ["neu"] * 5 + ["pos"] * 10  # lệch nhẹ
    k = cohen_kappa_score(a, b)
    acc = sum(x == y for x, y in zip(a, b)) / len(a)
    assert acc > 0.85 and k < acc


class FakeResp:
    def __init__(self, payload, status=200):
        self._p, self.status_code = payload, status
    def json(self):
        return self._p


class FakeSession:
    """Giả lập 2 trang kết quả của commentThreads.list."""
    def __init__(self):
        self.calls = 0
    def get(self, url, params=None, timeout=None):
        self.calls += 1
        def item(i):
            return {"snippet": {"topLevelComment": {"id": f"id{i}", "snippet": {
                "textDisplay": f"bình luận {i}", "publishedAt": "2026-10-10T01:02:03Z", "likeCount": i,
                "authorDisplayName": "KHÔNG ĐƯỢC LƯU", "authorChannelId": {"value": "UCxxx"}}}}}
        if "pageToken" not in params:
            return FakeResp({"items": [item(i) for i in range(100)], "nextPageToken": "T2"})
        return FakeResp({"items": [item(i) for i in range(100, 130)]})


def test_collect_paginates_and_drops_author_fields():
    mod = load("02_collect_youtube_comments")
    rows, n_req, status = mod.collect_video(FakeSession(), "KEY", "vid", max_n=120, order="time")
    assert len(rows) == 120 and n_req == 2 and status == "ok"
    assert set(rows[0]) == set(mod.COLUMNS)
    assert all("author" not in k for k in rows[0])  # không lưu định danh người dùng


if __name__ == "__main__":
    for name, fn in list(globals().items()):
        if name.startswith("test_"):
            fn()
            print("OK", name)
