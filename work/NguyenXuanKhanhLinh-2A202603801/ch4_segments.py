"""Chặng 4 · Phân nhóm người dùng theo số đếm hành vi + chọn pro user.
Chạy: PYTHONIOENCODING=utf-8 python work/NguyenXuanKhanhLinh-2A202603801/ch4_segments.py [--explore]
Dùng lại toàn bộ luật của Chặng 2 (chạy ch2_metrics.py bên trong, ẩn phần in).
Ghi ch4_summary.json (chỉ số tổng hợp theo nhóm, không có mã người học).
"""
import runpy, io, contextlib, sys, json, re, collections, statistics
from pathlib import Path
HERE = Path(__file__).resolve().parent
with contextlib.redirect_stdout(io.StringIO()):
    G = runpy.run_path(str(HERE / "ch2_metrics.py"))
ACT, pairs, P, C05, N08, N07, lesson, core, anyw, grp = (G[k] for k in
    ["ACT", "pairs", "P", "C05", "N08", "N07", "lesson", "core", "anyw", "grp"])
START, END, days, sess = G["START"], G["END"], G["days"], G["sess"]

# tin chép nguyên câu gợi ý (luật 10) — giống ch3_summary
PFX = "giải thích giúp mình đoạn này trong bài giảng:"
norm = lambda s: re.sub(r"[\s\?\.!\"“”]+", " ", s.lower()).strip()
sug = {norm(r["cau_hoc_vien_viet"].strip()[len(PFX):]) for r in C05 if r["cau_hoc_vien_viet"].strip().lower().startswith(PFX)}
for r in C05: r["_copy"] = (not r["_btn"]) and norm(r["cau_hoc_vien_viet"]) in sug

M = [r for r in C05 if r["ma_hv"] in ACT and START <= r["_t"] < END]
per = {h: collections.Counter() for h in ACT}
for h in ACT: per[h]["ngay"] = len(days[h]); per[h]["phien"] = sess[h]
for r in M:
    c = per[r["ma_hv"]]; c["tin"] += 1
    if r["_btn"] or r["_copy"]: c["tin_nut"] += 1
    else:
        c["tu_viet"] += 1
        if r["kieu"] == "reply": c["tra_loi_ban_ai"] += 1
for (h, v), p in P:
    per[h]["cap"] += 1; per[h]["xem_het"] += p["cov"] >= 0.9
for r in N08:
    if r["ma_hv"] in ACT and r["su_kien"] == "so_hieu_bai_reviewed": per[r["ma_hv"]]["so_nhan_xet"] += 1
    if r["ma_hv"] in ACT and r["su_kien"] == "so_hieu_bai_opened": per[r["ma_hv"]]["so_mo"] += 1
for (h, n), x in lesson.items():
    per[h]["bai_mo"] += 1; per[h]["bai_truoc"] += x["done_before"]

if "--explore" in sys.argv:
    for k in ["ngay", "tu_viet", "tra_loi_ban_ai", "xem_het", "so_nhan_xet", "tin_nut"]:
        v = sorted(c[k] for c in per.values())
        q = lambda p: v[int(p * (len(v) - 1))]
        print(f"{k}: p25 {q(.25)} | p50 {q(.5)} | p75 {q(.75)} | p90 {q(.9)} | max {v[-1]} | =0: {sum(x == 0 for x in v)}")
    print("ngày hoạt động:", sorted(collections.Counter(min(c['ngay'], 10) for c in per.values()).items()))
    print("tự viết:", sorted(collections.Counter(min(c['tu_viet'], 15) for c in per.values()).items()))

# ------------------- định nghĩa nhóm (chỉ dùng: số ngày học, số tin tự viết, số ý sổ được nhận xét)
DAYS_MIN, SELF_MIN = 3, 5
def seg(c):
    if c["ngay"] < DAYS_MIN: return "ghe_qua"
    if c["tu_viet"] >= SELF_MIN or c["so_nhan_xet"] >= 1: return "chu_dong"
    return "hoc_deu"
S = {h: seg(c) for h, c in per.items()}
ORDER = ["ghe_qua", "hoc_deu", "chu_dong"]
cnt = collections.Counter(S.values())
print(f"\nNhóm (ngày ≥ {DAYS_MIN}; chủ động = tự viết ≥ {SELF_MIN} tin hoặc ≥ 1 ý sổ được nhận xét):")
out = {"dinh_nghia": dict(DAYS_MIN=DAYS_MIN, SELF_MIN=SELF_MIN), "nhom": {}}
def pct(a, b): return f"{a}/{b} = {a / b:.1%}" if b else "–"
for g in ORDER:
    hs = [h for h in ACT if S[h] == g]; c = collections.Counter()
    for h in hs: c.update(per[h])
    n = len(hs)
    med = lambda k: statistics.median([per[h][k] for h in hs])
    ret = [sum("T3" in core[h] for h in hs if "T2" in anyw[h]), sum("T2" in anyw[h] for h in hs)]
    row = dict(n=n, pct=[n, len(ACT)], ngay_med=med("ngay"), xem_het=[c["xem_het"], c["cap"]], xem_het_med=med("xem_het"),
               nguoi_xem_het_1=sum(per[h]["xem_het"] >= 1 for h in hs),
               bai_truoc=[c["bai_truoc"], c["bai_mo"]], nguoi_truoc_1=sum(per[h]["bai_truoc"] >= 1 for h in hs),
               tu_viet_med=med("tu_viet"), tu_viet_tong=c["tu_viet"], nguoi_tu_viet=sum(per[h]["tu_viet"] >= 1 for h in hs),
               tra_loi_ban_ai=c["tra_loi_ban_ai"], nguoi_tra_loi=sum(per[h]["tra_loi_ban_ai"] >= 1 for h in hs),
               ti_le_nut=[c["tin_nut"], c["tin"]], nguoi_mo_so=sum(per[h]["so_mo"] >= 1 for h in hs),
               nguoi_viet_so=sum(per[h]["so_nhan_xet"] >= 1 for h in hs), ret_t3=ret,
               nhom_lop=dict(collections.Counter(grp(h) for h in hs)))
    out["nhom"][g] = row
    print(f"  {g}: {pct(n, len(ACT))} | ngày med {row['ngay_med']} | xem hết (cặp) {pct(*row['xem_het'])} | người xem hết ≥1 {pct(row['nguoi_xem_het_1'], n)} "
          f"| bài chuẩn bị trước {pct(*row['bai_truoc'])} | người chuẩn bị ≥1 bài {pct(row['nguoi_truoc_1'], n)} | tự viết med {row['tu_viet_med']} "
          f"| người tự viết {pct(row['nguoi_tu_viet'], n)} | người trả lời bạn AI {pct(row['nguoi_tra_loi'], n)} | % tin nút {pct(*row['ti_le_nut'])} "
          f"| mở sổ {pct(row['nguoi_mo_so'], n)} | viết sổ {pct(row['nguoi_viet_so'], n)} | core action T3 (trong số hoạt động T2) {pct(*ret)} | {row['nhom_lop']}")

# phương án ngưỡng khác (độ nhạy)
for dm, sm in [(2, 5), (3, 3), (3, 10), (4, 5)]:
    c2 = collections.Counter("ghe_qua" if c["ngay"] < dm else "chu_dong" if (c["tu_viet"] >= sm or c["so_nhan_xet"] >= 1) else "hoc_deu" for c in per.values())
    print(f"  độ nhạy ngày≥{dm}, tự viết≥{sm}: {dict(c2)}")
    out.setdefault("do_nhay", []).append([dm, sm, [c2[g] for g in ORDER]])

# "nhiều" chỉ vì bấm nút / để video chạy?
heavy_btn = [h for h in ACT if per[h]["tin"] >= 10 and per[h]["tin_nut"] / per[h]["tin"] >= 0.8]
print(f"\nNgười ≥10 tin mà ≥80% là nút / chép gợi ý: {len(heavy_btn)} → nhóm của họ: {collections.Counter(S[h] for h in heavy_btn)}")
out["nhieu_vi_nut"] = len(heavy_btn)

# ------------------- ứng viên pro user: nhóm chủ động, xếp theo tin tự viết + trả lời bạn AI + sổ
cand = sorted((h for h in ACT if S[h] == "chu_dong"),
              key=lambda h: -(per[h]["tu_viet"] + per[h]["tra_loi_ban_ai"] + 3 * per[h]["so_nhan_xet"]))
print("\nỨng viên pro user (top 10):")
for h in cand[:10]:
    c = per[h]
    hidden = sum(1 for (hh, v), p in P if hh == h for e in p["ev"] if e["ly_do_ghi"] == "hidden")
    flush = sum(1 for (hh, v), p in P if hh == h for e in p["ev"] if e["su_kien"] == "video_segments_flushed")
    print(f"  {h} | {grp(h)} | ngày {c['ngay']} | tin {c['tin']} (nút {c['tin_nut']}) | tự viết {c['tu_viet']} | trả lời bạn AI {c['tra_loi_ban_ai']} "
          f"| xem hết {c['xem_het']}/{c['cap']} | bài trước buổi {c['bai_truoc']}/{c['bai_mo']} | sổ nhận xét {c['so_nhan_xet']} | flush 'hidden' {hidden}/{flush}")
(HERE / "ch4_summary.json").write_text(json.dumps(out, ensure_ascii=False, indent=1), encoding="utf-8")
