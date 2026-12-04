"""Chặng 3 · Lấy mẫu tin để dựng bộ nhãn B và để model gắn nhãn.

Chạy:  python work/NguyenXuanKhanhLinh-2A202603801/ch3_prep.py <thư_mục_ra_NGOÀI_repo>
Vì file ra có CHỮ của người học, thư mục ra phải nằm ngoài repo (repo để Public).

Phạm vi: tin của khoá AI20K, 05/11–30/11 (cùng quần thể Chặng 2), đã lọc dev / labcoach-k3 / (không ghi).
Bỏ 30 tin của phiếu gắn tay ra khỏi mẫu 300 để không chấm model trên tin đã dùng làm đáp án.
Ngữ cảnh mỗi tin (giống cách phát phiếu):
  - tin trả lời: lời AI đang được trả lời (loi_ai_dang_duoc_tra_loi)
  - tin trước của cùng người, cùng video, cách không quá 45 phút (nếu có)
"""
import csv, sys, random, datetime as dt
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
D = ROOT / "data"
OUTDIR = Path(sys.argv[1]); OUTDIR.mkdir(parents=True, exist_ok=True)
assert ROOT not in OUTDIR.resolve().parents, "Thư mục ra phải nằm NGOÀI repo"

def rows(n):
    with open(D / n, encoding="utf-8-sig", newline="") as f: return list(csv.DictReader(f))
ts = lambda s: dt.datetime.strptime(s, "%Y-%m-%d %H:%M:%S")
L = {r["ma_hv"]: r["nhom_lop"] for r in rows("01_learners.csv")}
C = rows("05_tutor_chat.csv")
SHEET = [r["ma_tin"] for r in rows("hand_label_sheet.csv")]

# tin trước của cùng người, cùng video, ≤ 45 phút
by = {}
for r in sorted(C, key=lambda r: r["thoi_diem_vn"]):
    k = (r["ma_hv"], r["video"])
    prev = by.get(k)
    r["_prev"] = prev["cau_hoc_vien_viet"] if prev and ts(r["thoi_diem_vn"]) - ts(prev["thoi_diem_vn"]) <= dt.timedelta(minutes=45) else ""
    by[k] = r
idx = {r["ma_tin"]: r for r in C}

pool = [r for r in C if L[r["ma_hv"]] in ("AI20K Level 3-4", "AI20K Level 2")
        and "2026-11-05" <= r["thoi_diem_vn"][:10] <= "2026-11-30" and r["ma_tin"] not in SHEET]
pool.sort(key=lambda r: r["ma_tin"])
rnd = random.Random(20261204)
s300 = sorted(rnd.sample(pool, 300), key=lambda r: r["ma_tin"])
rest = [r for r in pool if r not in s300]
s50 = sorted(random.Random(50).sample(rest, 50), key=lambda r: r["ma_tin"])   # mẫu dựng bộ nhãn B, không trùng 300

def clip(s, n): s = " ".join(s.split()); return s if len(s) <= n else s[:n] + "…"
def dump(name, rs):
    with open(OUTDIR / name, "w", encoding="utf-8") as f:
        for r in rs:
            f.write(f"### {r['ma_tin']} | kieu={r['kieu']} | kenh={r['kenh']} | goi={r['agent_duoc_goi'] or '-'} | dang_lam_bai={r['dang_lam_bai'] or '-'}\n")
            if r["loi_ai_dang_duoc_tra_loi"]: f.write(f"LOI_AI: {clip(r['loi_ai_dang_duoc_tra_loi'], 220)}\n")
            if r["_prev"]: f.write(f"TIN_TRUOC: {clip(r['_prev'], 160)}\n")
            f.write(f"TIN: {clip(r['cau_hoc_vien_viet'], 400)}\n\n")
dump("mau50_codebookB.txt", s50)
dump("mau300.txt", s300)
dump("phieu30.txt", [idx[m] for m in SHEET])
print(f"pool {len(pool)} tin | mẫu 300 (seed 20261204) | mẫu 50 (seed 50, không trùng 300) | phiếu 30 → {OUTDIR}")
