"""Chặng 2 · Kiểm lại H1 theo mức đều đặn (phân tầng theo số ngày học).
Chạy: PYTHONIOENCODING=utf-8 python work/NguyenXuanKhanhLinh-2A202603801/ch2_h1_phan_tang.py
Dùng lại đúng luật của ch2_metrics.py (lọc, người hoạt động, xem hết >= 90% gộp đoạn trùng,
tự viết = bỏ tin có tiền tố nút, giống H1 gốc). Chặn mọi lần ghi file của ch2_metrics.py,
nên chạy script này không ghi đè kiem_tay_10_cap.md hay dashboard_data.json.
"""
import runpy, io, contextlib, collections, statistics, pathlib
from pathlib import Path

HERE = Path(__file__).resolve().parent
_write = pathlib.Path.write_text
pathlib.Path.write_text = lambda self, *a, **k: None  # không ghi file nào
try:
    with contextlib.redirect_stdout(io.StringIO()):
        G = runpy.run_path(str(HERE / "ch2_metrics.py"))
finally:
    pathlib.Path.write_text = _write

P, days, self_msg, C05, START, END = (G[k] for k in ["P", "days", "self_msg", "C05", "START", "END"])
watchers = {k[0] for k, _ in P}


def comp(people):
    ps = [p for (h, v), p in P if h in people]
    return sum(p["cov"] >= 0.9 for p in ps), len(ps)


def pct(a, b):
    return f"{a}/{b} = {a / b:.1%}"


def show(label, people):
    g1, g0 = people & self_msg, people - self_msg
    print(f"  {label}: tự viết {pct(*comp(g1))} ({len(g1)} người) | không tự viết {pct(*comp(g0))} ({len(g0)} người)")


print("H1 · tỷ lệ xem hết (cặp người × video), người tự viết tin AI so với không")
show("tất cả (H1 gốc)", watchers)
print("  median số ngày học: tự viết", statistics.median(len(days[h]) for h in watchers & self_msg),
      "| không tự viết", statistics.median(len(days[h]) for h in watchers - self_msg))
print("Phân tầng theo số ngày học:")
for lo, hi, label in [(1, 2, "< 3 ngày"), (3, 5, "3–5 ngày"), (6, 10**6, ">= 6 ngày"), (3, 10**6, ">= 3 ngày")]:
    show(label, {h for h in watchers if lo <= len(days[h]) <= hi})

print("Theo số tin tự viết, trong người học >= 3 ngày (có tăng theo số tin không):")
cnt = collections.Counter(r["ma_hv"] for r in C05
                          if r["ma_hv"] in watchers and START <= r["_t"] < END and not r["_btn"])
base = {h for h in watchers if len(days[h]) >= 3}
for lo, hi, label in [(0, 0, "0 tin"), (1, 4, "1–4 tin"), (5, 10**6, ">= 5 tin")]:
    ppl = {h for h in base if lo <= cnt[h] <= hi}
    print(f"  {label}: {pct(*comp(ppl))} ({len(ppl)} người, median {statistics.median(len(days[h]) for h in ppl)} ngày)")
