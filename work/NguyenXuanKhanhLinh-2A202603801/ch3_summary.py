"""Chặng 3 · Tổng hợp nhãn model trên mẫu 300 + số 'dùng trợ giảng AI' sau khi bỏ cả tin chép nguyên câu gợi ý.
Chạy: PYTHONIOENCODING=utf-8 python work/NguyenXuanKhanhLinh-2A202603801/ch3_summary.py
Ghi: ch3_summary.json (chỉ số tổng hợp) — build_dashboard.py đọc file này.
"""
import csv, re, json, collections
from pathlib import Path

HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[1]
def rows(p):
    with open(p, encoding="utf-8-sig", newline="") as f: return list(csv.DictReader(f))
C = {r["ma_tin"]: r for r in rows(ROOT / "data" / "05_tutor_chat.csv")}
L = {r["ma_hv"]: r["nhom_lop"] for r in rows(ROOT / "data" / "01_learners.csv")}
lab = rows(ROOT / "work" / "3-labeling" / "labels.csv")
A_ORDER = ["coc_loc", "ngoai_bai", "bam_nut", "dap_ngan", "tu_hoi", "hoi_sau", "neu_y_rieng"]
B_ORDER = ["hieu_khai_niem", "lam_bai_tap", "tra_loi_cau_hoi_nguoc", "tom_tat_tai_lieu", "hoi_ve_lop_hoc", "thu_he_thong", "nho_lam_ho", "khac"]
A = collections.Counter(r["nhan_A"] for r in lab); B = collections.Counter(r["nhan_B"] for r in lab)
week = lambda t: "T1" if t < "2026-11-09" else "T2" if t < "2026-11-16" else "T3" if t < "2026-11-23" else "T4"
wk = collections.defaultdict(collections.Counter)
for r in lab: wk[week(C[r["ma_tin"]]["thoi_diem_vn"])][r["nhan_A"]] += 1
deep_w = {w: [c["hoi_sau"] + c["neu_y_rieng"], sum(c.values())] for w, c in sorted(wk.items())}
btn_w = {w: [c["bam_nut"], sum(c.values())] for w, c in sorted(wk.items())}

# Người tự viết: bỏ tin có tiền tố nút VÀ tin chép nguyên câu gợi ý trên slide (luật 10 bộ nhãn A)
P = "giải thích giúp mình đoạn này trong bài giảng:"
norm = lambda s: re.sub(r"[\s\?\.!\"“”]+", " ", s.lower()).strip()
sug = {norm(r["cau_hoc_vien_viet"].strip()[len(P):]) for r in C.values() if r["cau_hoc_vien_viet"].strip().lower().startswith(P)}
def btn(t): tl = t.strip().lower(); return tl.startswith(P) or "vì sao mình chọn sai câu này" in tl
dash = json.loads((HERE / "dashboard_data.json").read_text(encoding="utf-8"))
M = [r for r in C.values() if L[r["ma_hv"]].startswith("AI20K") and "2026-11-05" <= r["thoi_diem_vn"][:10] <= "2026-11-30"]
copy = [r for r in M if not btn(r["cau_hoc_vien_viet"]) and norm(r["cau_hoc_vien_viet"]) in sug]
self2 = {r["ma_hv"] for r in M if not btn(r["cau_hoc_vien_viet"]) and norm(r["cau_hoc_vien_viet"]) not in sug}
out = dict(n=len(lab), A=[[k, A[k]] for k in A_ORDER], B=[[k, B[k]] for k in B_ORDER], sau_theo_tuan=deep_w,
           bam_nut_theo_tuan=btn_w, tin_chep_goi_y=[len(copy), len(M)], so_cau_goi_y=len(sug),
           tu_viet_bo_chep=[len(self2), dash["kpi"]["hoat_dong"][0]])
(HERE / "ch3_summary.json").write_text(json.dumps(out, ensure_ascii=False, indent=1), encoding="utf-8")
print(json.dumps(out, ensure_ascii=False))
