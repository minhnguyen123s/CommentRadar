"""Ghi nguồn gốc bộ dữ liệu UIT-VSFC để tái lập được (làm ngay sau khi tải, trước khi chạy 01).

Sinh ra 2 file trong reports/:
  - uit_vsfc_files.md      : danh sách file, kích thước, số dòng, SHA-256 (tự sinh lại mỗi lần chạy)
  - uit_vsfc_provenance.md : mẫu để BẠN điền tay: URL, ngày tải, điều khoản chép nguyên văn, trích dẫn
                             (chỉ tạo nếu chưa có, để không ghi đè phần bạn đã điền)

Chạy:  python scripts/00_record_provenance.py
"""
import hashlib
from datetime import date
from pathlib import Path

RAW = Path("data/raw/uit_vsfc")
OUT = Path("reports")


def sha256(path: Path) -> str:
    h = hashlib.sha256()
    with open(path, "rb") as f:
        for chunk in iter(lambda: f.read(1 << 20), b""):
            h.update(chunk)
    return h.hexdigest()


def main():
    OUT.mkdir(exist_ok=True)
    files = sorted(p for p in RAW.rglob("*") if p.is_file() and p.name != ".gitkeep")
    if not files:
        raise SystemExit(f"{RAW}/ đang trống. Giải nén UIT-VSFC vào đây trước.")
    rows = ["# File UIT-VSFC đang dùng", "", f"Sinh ngày: {date.today().isoformat()}", "",
            "| file | kích thước (byte) | số dòng | SHA-256 |", "|---|---|---|---|"]
    for p in files:
        lines = ""
        if p.suffix.lower() in (".txt", ".csv"):
            with open(p, "rb") as f:
                lines = sum(1 for _ in f)
        rows.append(f"| {p.relative_to(RAW)} | {p.stat().st_size:,} | {lines} | `{sha256(p)}` |")
    (OUT / "uit_vsfc_files.md").write_text("\n".join(rows) + "\n", encoding="utf-8")
    print("\n".join(rows))

    prov = OUT / "uit_vsfc_provenance.md"
    if not prov.exists():
        prov.write_text("""# Nguồn gốc và điều khoản — UIT-VSFC (điền tay)

- Trang tải: https://nlp.uit.edu.vn/datasets/   (ghi lại đúng URL em đã bấm tải nếu khác)
- Ngày giờ truy cập / tải: ____/____/2026  ____:____
- Tên file đã tải (nguyên gốc): ______________________________
- Có phải điền form / ký thoả thuận / gửi email để nhận dữ liệu không?  [ ] Không  [ ] Có -> lưu email/thoả thuận tại: __________
- Phiên bản ghi trên trang (vd: version 1.0): __________

## Điều khoản sử dụng (chép NGUYÊN VĂN từ trang, không diễn đạt lại)

> (dán vào đây)

## Yêu cầu trích dẫn (chép nguyên văn từ trang)

> (dán vào đây)

## Ảnh chụp màn hình trang (có thấy URL và ngày giờ máy)

Tên file ảnh đã lưu: __________  (lưu cùng thư mục reports/, không cần commit nếu thầy không yêu cầu)

## Ghi chú của em (giới hạn/ý kiến thầy nếu có)
""", encoding="utf-8")
        print(f"\nĐã tạo mẫu {prov} — hãy mở ra điền.")


if __name__ == "__main__":
    main()
