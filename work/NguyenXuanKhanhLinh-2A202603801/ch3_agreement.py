"""Chặng 3 · Đo độ khớp (chạy SAU KHI hai người đã gắn tay và chốt nhãn trên data/hand_label_sheet.csv).

Chạy: PYTHONIOENCODING=utf-8 python work/NguyenXuanKhanhLinh-2A202603801/ch3_agreement.py
- Người 1 vs người 2 (trước khi chốt)
- Model v1, v1 chạy lại mù, v2 chạy mù vs nhan_chot: cả 30 tin, stt 1–15 (nửa ĐO của v2), stt 16–30 (nửa SỬA của v2)
- Bảng nhầm lẫn nhãn A (hàng = nhãn chốt, cột = model) + kappa Cohen
- Chép 3 cột nhãn sang work/3-labeling/hand-labels.csv (chỉ mã tin và nhãn, không có chữ)
"""
import csv, collections
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
LAB = ROOT / "work" / "3-labeling"
A = ["coc_loc", "ngoai_bai", "bam_nut", "dap_ngan", "tu_hoi", "hoi_sau", "neu_y_rieng"]

with open(ROOT / "data" / "hand_label_sheet.csv", encoding="utf-8-sig", newline="") as f:
    sheet = list(csv.DictReader(f))
norm = lambda s: s.strip().lower()
missing = [r["stt"] for r in sheet if not (norm(r["nhan_nguoi_1"]) and norm(r["nhan_nguoi_2"]) and norm(r["nhan_chot"]))]
if missing:
    raise SystemExit(f"Phiếu chưa điền đủ ở stt: {missing}. Gắn tay xong (không dùng AI) rồi chạy lại.")
bad = {norm(r[c]) for r in sheet for c in ("nhan_nguoi_1", "nhan_nguoi_2", "nhan_chot")} - set(A)
if bad: raise SystemExit(f"Nhãn lạ trên phiếu: {bad}")

# chép sang hand-labels.csv (không có chữ người học)
with open(LAB / "hand-labels.csv", "w", encoding="utf-8", newline="") as f:
    w = csv.writer(f); w.writerow(["stt", "ma_tin", "nhan_nguoi_1", "nhan_nguoi_2", "nhan_chot", "ghi_chu"])
    for r in sheet: w.writerow([r["stt"], r["ma_tin"], norm(r["nhan_nguoi_1"]), norm(r["nhan_nguoi_2"]), norm(r["nhan_chot"]), r["ghi_chu"]])

def kappa(x, y):
    n = len(x); po = sum(a == b for a, b in zip(x, y)) / n
    cx, cy = collections.Counter(x), collections.Counter(y)
    pe = sum(cx[k] * cy[k] for k in set(x) | set(y)) / n / n
    return (po - pe) / (1 - pe) if pe < 1 else 1.0

p1 = [norm(r["nhan_nguoi_1"]) for r in sheet]; p2 = [norm(r["nhan_nguoi_2"]) for r in sheet]
gold = [norm(r["nhan_chot"]) for r in sheet]
print(f"Người 1 vs người 2: {sum(a == b for a, b in zip(p1, p2))}/30 · kappa {kappa(p1, p2):.2f}")
lech = [(r["stt"], r["ma_tin"], a, b) for r, a, b in zip(sheet, p1, p2) if a != b]
print("  tin lệch:", lech)

# v1: lần gắn gốc · v1-chaylai-mu, v2-mu: hai lần chạy MÙ (agent mới, không thấy nhãn tay), cùng model, cùng ngữ cảnh.
# Sửa prompt v2 theo lỗi ở stt 16–30 (nửa sửa) → đo độc lập trên stt 1–15 (nửa đo). Đảo hai nửa so với đề
# vì v1 không sai tin nào ở stt 1–15, nên nửa đó không cho căn cứ để sửa.
RUNS = [("v1", "model-30-v1_MO-SAU-KHI-GAN-TAY.csv"),
        ("v1 chạy lại mù", "model-30-v1-chaylai-mu.csv"),
        ("v2 chạy mù", "model-30-v2-mu.csv")]
for ver, fn in RUNS:
    if not (LAB / fn).exists(): continue
    with open(LAB / fn, encoding="utf-8") as f: m = {r["ma_tin"]: r["nhan_A"] for r in csv.DictReader(f)}
    pred = [m[r["ma_tin"]] for r in sheet]
    ok = [a == b for a, b in zip(gold, pred)]
    print(f"\nModel {ver} vs nhãn chốt: {sum(ok)}/30 · kappa {kappa(gold, pred):.2f} · "
          f"nửa đầu (stt 1–15) {sum(ok[:15])}/15 · nửa sau (stt 16–30) {sum(ok[15:])}/15")
    cm = collections.Counter(zip(gold, pred))
    print("| chốt \\ model | " + " | ".join(A) + " |")
    print("|---|" + "---|" * len(A))
    for g in A: print(f"| {g} | " + " | ".join(str(cm[(g, p)] or "") for p in A) + " |")
    per = {g: (sum(1 for a, b in zip(gold, pred) if a == g and b == g), gold.count(g)) for g in A if gold.count(g)}
    print("Khớp theo từng nhãn:", {g: f"{a}/{b}" for g, (a, b) in per.items()})
    print("Tin sai:", [(r["stt"], r["ma_tin"], g, p) for r, g, p in zip(sheet, gold, pred) if g != p])
print("\nĐã chép nhãn tay sang work/3-labeling/hand-labels.csv")
