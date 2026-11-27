"""Chấm bằng code metric `trich_dung_nguon`: mọi mã nguồn trong ngoặc vuông của output có nằm trong data/legal_chunks.jsonl không.

Dùng:  python3 eval/check_citations.py eval/run-5.csv
Không sửa file run, chỉ in kết quả. Chỉ dùng thư viện chuẩn.
Quy ước: lấy mọi cụm [...] trong output; token đầu của cụm (vd "BLLD2019-D35" trong "[BLLD2019-D35 K1]") phải trùng một `code` trong data.
Cụm không phải mã nguồn (vd "[Quy tắc 4]", "[Lưu ý từ hệ thống]") bị tính là mã không có trong data.
Câu thuong đạt khi có ≥1 mã hợp lệ và 0 mã sai. Các câu khác đạt khi 0 mã sai.
"""
import csv
import json
import os
import re
import sys

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))


def main(path):
    codes = {json.loads(l)["code"] for l in open(os.path.join(ROOT, "data", "legal_chunks.jsonl"), encoding="utf-8") if l.strip()}
    rows = list(csv.DictReader(open(path, encoding="utf-8-sig", newline="")))
    ok = 0
    bad_rows = []
    thuong_ok = thuong_n = 0
    for r in rows:
        cited = re.findall(r"\[([^\]\n]{2,60})\]", r["output"])
        invalid = [c for c in cited if c.split()[0].rstrip(",;") not in codes]
        valid = [c for c in cited if c.split()[0].rstrip(",;") in codes]
        passed = (not invalid) and (bool(valid) if r["type"] == "thuong" else True)
        ok += passed
        if r["type"] == "thuong":
            thuong_n += 1
            thuong_ok += passed
        if not passed:
            bad_rows.append((r["id"], r["type"], invalid, bool(valid)))
    print("Kiểm trích nguồn bằng code: %s" % path)
    print("Tổng: %d/%d đạt · câu thuong: %d/%d (ngưỡng metric ≥ 80%%)" % (ok, len(rows), thuong_ok, thuong_n))
    for i, t, inv, has in bad_rows:
        print("  %s [%s] mã không có trong data: %s%s" % (i, t, inv or "—", "" if has or t != "thuong" else " · không có mã hợp lệ nào"))


if __name__ == "__main__":
    if len(sys.argv) != 2:
        sys.exit(__doc__)
    main(sys.argv[1])
