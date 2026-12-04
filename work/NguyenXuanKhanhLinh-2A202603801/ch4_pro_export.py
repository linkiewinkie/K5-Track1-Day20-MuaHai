"""Chặng 4 · Xuất toàn bộ dấu vết của 4 pro user ra thư mục NGOÀI repo để đọc kỹ (có chữ người học).
Chạy: PYTHONIOENCODING=utf-8 python work/NguyenXuanKhanhLinh-2A202603801/ch4_pro_export.py <thư_mục_ra_ngoài_repo>
Pro user chọn từ ch4_segments.py: nhóm chủ động, xếp theo tin tự viết + trả lời bạn học AI + ý sổ được nhận xét,
lấy đa dạng (một người nhiều sổ, một người trả lời bạn học AI nhiều, một người đều đặn, một người nhắn nhiều nhưng video chạy nền).
"""
import runpy, io, contextlib, sys, collections
from pathlib import Path
HERE = Path(__file__).resolve().parent
OUT = Path(sys.argv[1]); OUT.mkdir(parents=True, exist_ok=True)
assert HERE.parents[1] not in OUT.resolve().parents, "Thư mục ra phải nằm ngoài repo"
with contextlib.redirect_stdout(io.StringIO()):
    G = runpy.run_path(str(HERE / "ch2_metrics.py"))
C05, N07, N08, pairs, dur, vday, ts, learners = (G[k] for k in ["C05", "N07", "N08", "pairs", "dur", "vday", "ts", "learners"])
PRO = {"P1": "HVFE6ABE", "P2": "HV2CCF09", "P3": "HVE1F2C5", "P4": "HV2F457E"}
clip = lambda s, n: (lambda t: t if len(t) <= n else t[:n] + "…")(" ".join((s or "").split()))
for code, h in PRO.items():
    L = [f"# {code} · nhóm {learners[h]['nhom_lop']} · tạo TK {learners[h]['ngay_tao_tai_khoan']}", ""]
    # video
    vids = [(v, p) for (hh, v), p in pairs.items() if hh == h]
    dayhour = collections.Counter()
    for v, p in vids:
        for e in p["ev"]:
            t = ts(e["thoi_diem_vn"]); dayhour[(t.strftime("%m-%d %a"), t.hour)] += 1
    L.append("## Video theo ngày (giờ: số dòng dấu vết)")
    byday = collections.defaultdict(list)
    for (d, hr), c in sorted(dayhour.items()): byday[d].append(f"{hr}h:{c}")
    for d, hs in byday.items(): L.append(f"- {d}: " + ", ".join(hs))
    L.append("\n## Từng video (bài | phủ | số lần mở | tua | hidden/flush | lần đầu mở)")
    for v, p in sorted(vids, key=lambda x: (vday.get(x[0], 99), x[0])):
        ev = p["ev"]; fl = [e for e in ev if e["su_kien"] == "video_segments_flushed"]
        cov = f"{p['cov']:.0%}" if p["cov"] is not None else "?"
        L.append(f"- N{vday.get(v)} {v} | {cov} | mở {p['opens']} | tua {sum(e['su_kien']=='video_seeked' for e in ev)} "
                 f"| hidden {sum(e['ly_do_ghi']=='hidden' for e in fl)}/{len(fl)} | {p['t0']:%m-%d %H:%M}")
    # chat
    L.append("\n## Tin nhắn với AI (theo thời gian)")
    for r in sorted((r for r in C05 if r["ma_hv"] == h), key=lambda r: r["thoi_diem_vn"]):
        L.append(f"### {r['ma_tin']} | {r['thoi_diem_vn'][5:16]} | N{r['ngay_hoc']} @ {r['vi_tri_trong_video_giay'] or '-'}s | {r['kieu']} → {r['agent_duoc_goi'] or '-'} | trả lời: {r['agent_tra_loi']} | lam_bai={r['dang_lam_bai'] or '-'}")
        if r["loi_ai_dang_duoc_tra_loi"]: L.append(f"LOI_AI: {clip(r['loi_ai_dang_duoc_tra_loi'], 200)}")
        L.append(f"TIN: {clip(r['cau_hoc_vien_viet'], 350)}")
        L.append(f"AI_TRA_LOI: {clip(r['cau_ai_tra_loi'], 450)}")
    # notebook
    L.append("\n## Sổ hiểu bài")
    ev8 = collections.Counter(r["su_kien"] for r in N08 if r["ma_hv"] == h)
    L.append(f"Sự kiện 08: {dict(ev8)}")
    for r in sorted((r for r in N07 if r["ma_hv"] == h), key=lambda r: r["tao_luc_vn"]):
        L.append(f"- {r['tao_luc_vn'][5:16]} N{r['ngay_hoc']} {r['y_chinh']} | {r['che_do']} | nhờ nhận xét {r['so_lan_nho_nhan_xet']} lần")
        L.append(f"  VIET: {clip(r['hoc_vien_viet'], 250)}")
        L.append(f"  SNOOP: {clip(r['snoop_nhan_xet'], 250)}")
    (OUT / f"{code}.md").write_text("\n".join(L), encoding="utf-8")
    print(code, h, "tin", sum(1 for r in C05 if r["ma_hv"] == h), "video", len(vids))
