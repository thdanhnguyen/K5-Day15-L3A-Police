"""So kết quả chấm của người thứ hai với cột `pass` trong run-5.

Dùng:  python3 eval/compare_graders.py eval/second_grader_sheet.csv eval/run-5.csv
Người thứ hai điền cột `grader2_pass` (1 = đạt, 0 = trượt) và `grader2_note` trong tờ chấm, KHÔNG xem cột pass của run-5.
In ra số câu khớp / tổng (cần ≥ 4/5 theo metric_spec.yaml; lệch thì ghi vào eval/README.md mục 3).
"""
import csv
import sys


def load(p):
    return {r["id"]: r for r in csv.DictReader(open(p, encoding="utf-8-sig", newline=""))}


def main(sheet, run):
    s, r = load(sheet), load(run)
    match = n = 0
    for i, row in s.items():
        g = (row.get("grader2_pass") or "").strip()
        if g not in ("0", "1"):
            print("  %s: chưa điền grader2_pass (0 hoặc 1)" % i)
            continue
        n += 1
        same = g == r[i]["pass"]
        match += same
        print("  %s: người 2 = %s · pass trong run = %s · %s" % (i, g, r[i]["pass"], "khớp" if same else "LỆCH"))
    print("Khớp %d/%d%s" % (match, n, "  (đủ ngưỡng ≥ 4/5)" if n == 5 and match >= 4 else ""))


if __name__ == "__main__":
    if len(sys.argv) != 3:
        sys.exit(__doc__)
    main(sys.argv[1], sys.argv[2])
