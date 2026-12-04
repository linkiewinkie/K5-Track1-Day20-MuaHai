"""Dựng dashboard HTML (tự chứa, không cần mạng) từ dashboard_data.json — chỉ số đã tổng hợp.
Chạy: python work/NguyenXuanKhanhLinh-2A202603801/build_dashboard.py
Ghi ra: work/dashboard/dashboard.html
"""
import json, html
from pathlib import Path

HERE = Path(__file__).resolve().parent
d = json.loads((HERE / "dashboard_data.json").read_text(encoding="utf-8"))
c3 = json.loads((HERE / "ch3_summary.json").read_text(encoding="utf-8"))
c4 = json.loads((HERE / "ch4_summary.json").read_text(encoding="utf-8"))
deep = dict(c3["A"])["hoi_sau"] + dict(c3["A"])["neu_y_rieng"]
OUT = HERE.parent / "dashboard" / "dashboard.html"
S1, S2, S3 = "var(--series-1)", "var(--series-2)", "var(--series-3)"
esc = html.escape
def p(a, b): return f"{a / b:.1%}".replace(".", ",") if b else "–"
def n(x): return f"{x:,}".replace(",", ".")

# ------------------------------------------------------------------ SVG helpers
def frame(w, h, m, xt, yt, xlab, ylab, body):
    L, T, R, B = m
    g = [f'<svg viewBox="0 0 {w} {h}" role="img" class="chart">']
    for v, lab in yt:                       # lưới ngang + nhãn trục y
        y = T + (1 - v) * (h - T - B)
        g.append(f'<line x1="{L}" x2="{w - R}" y1="{y:.1f}" y2="{y:.1f}" class="grid"/>'
                 f'<text x="{L - 6}" y="{y + 4:.1f}" class="tick" text-anchor="end">{lab}</text>')
    for v, lab in xt:
        x = L + v * (w - L - R)
        g.append(f'<text x="{x:.1f}" y="{h - B + 16}" class="tick" text-anchor="middle">{lab}</text>')
    g.append(f'<line x1="{L}" x2="{w - R}" y1="{h - B}" y2="{h - B}" class="axis"/>')
    g.append(f'<text x="{(L + w - R) / 2}" y="{h - 4}" class="axlab" text-anchor="middle">{xlab}</text>')
    g.append(f'<text x="12" y="{(T + h - B) / 2}" class="axlab" text-anchor="middle" transform="rotate(-90 12 {(T + h - B) / 2})">{ylab}</text>')
    g += body
    g.append("</svg>")
    return "".join(g)

def line_chart(series, w=560, h=280, xlab="", ylab="", xfmt=lambda v: v, xmax=None, ymax=1.0, yfmt=lambda v: f"{v:.0%}", xticks=None):
    m = (48, 16, 110, 40)
    L, T, R, B = m
    xs = [x for s in series for x, _ in s["pts"]]
    x0, x1 = min(xs), (xmax or max(xs))
    X = lambda x: L + (x - x0) / (x1 - x0) * (w - L - R)
    Y = lambda y: T + (1 - y / ymax) * (h - T - B)
    body = []
    for s in series:
        pts = " ".join(f"{X(x):.1f},{Y(y):.1f}" for x, y in s["pts"])
        body.append(f'<polyline points="{pts}" fill="none" stroke="{s["c"]}" stroke-width="2" stroke-linejoin="round"/>')
        for x, y in s["pts"]:      # vùng hover lớn hơn mark
            body.append(f'<circle cx="{X(x):.1f}" cy="{Y(y):.1f}" r="9" class="hit"><title>{esc(s["name"])} · {xfmt(x)}: {yfmt(y)}</title></circle>')
        lx, ly = s["pts"][-1]
        body.append(f'<circle cx="{X(lx):.1f}" cy="{Y(ly):.1f}" r="4" fill="{s["c"]}" stroke="var(--surface-1)" stroke-width="2"/>')
        body.append(f'<text x="{X(lx) + 8:.1f}" y="{Y(ly) + 4 + s.get("dy", 0):.1f}" class="dlabel">{esc(s["short"])} {yfmt(ly)}</text>')
    yt = [(v / ymax, yfmt(v)) for v in [ymax * i / 4 for i in range(5)]]
    xt = [((x - x0) / (x1 - x0), xfmt(x)) for x in (xticks or [])]
    return frame(w, h, m, xt, yt, xlab, ylab, body)

def legend(items):
    return '<div class="legend">' + "".join(f'<span><i style="background:{c}"></i>{esc(t)}</span>' for t, c in items) + "</div>"

# ------------------------------------------------------------------ Phần A · KPI
k = d["kpi"]
ret_t2 = d["retention"]["T2"]
cp, xw, tv = d["chuan_bi_tuan"], d["xem_het_tuan"], d["tu_viet_tuan"]
cards = [
    ("North Star · outcome", "Bài được chuẩn bị TRƯỚC buổi", p(*k["chuan_bi_truoc"]),
     f"{n(k['chuan_bi_truoc'][0])} / {n(k['chuan_bi_truoc'][1])} cặp người × bài (1–15) có mở video",
     "≥ 1 video của bài N xem hết ≥ 90% trước giờ bắt đầu buổi LEC N",
     f"Theo tuần của buổi LEC: T2 {p(*cp['T2'])} · T3 {p(*cp['T3'])} · T4 {p(*cp['T4'])}"),
    ("Video · outcome (gần)", "Xem hết video", p(*k["xem_het"]),
     f"{n(k['xem_het'][0])} / {n(k['xem_het'][1])} cặp người × video đã mở",
     "Phần video đã phát, đoạn trùng tính 1 lần, ≥ 90% độ dài",
     f"Theo tuần bắt đầu xem: T2 {p(*xw['T2'])} · T3 {p(*xw['T3'])} · T4 {p(*xw['T4'])}"),
    ("Activation · outcome", "Xem hết video đầu tiên trong 72 giờ", p(*k["activation"]),
     f"{n(k['activation'][0])} / {n(k['activation'][1])} người mở video lần đầu",
     "Mốc bắt đầu = lần đầu mở video (không dùng ngày tạo tài khoản)",
     f"Xem hết bất kỳ lúc nào: {p(d['N3']['nguoi_xem_het_1'][0], k['activation'][1])}"),
    ("Retention · outcome", "Quay lại học tuần sau", p(*ret_t2["T3"]),
     f"{ret_t2['T3'][0]} / {ret_t2['T3'][1]} người bắt đầu học ở tuần T2",
     "Có core action (xem hết 1 video, tự viết tin AI hoặc viết sổ) ở tuần T3",
     f"Tới T4 còn {p(*ret_t2['T4'])} · nếu tính 'có bất kỳ dấu vết': T3 {p(*d['retention_bo']['T3'])}"),
    ("Trợ giảng AI · output", "Tự viết hỏi AI", p(*c3["tu_viet_bo_chep"]),
     f"{c3['tu_viet_bo_chep'][0]} / {c3['tu_viet_bo_chep'][1]} người hoạt động",
     "≥ 1 tin tự gõ; KHÔNG tính tin nút tự điền và tin chép nguyên câu gợi ý; tin cộc lốc vẫn tính",
     f"Chỉ bỏ tin nút: {p(*k['tu_viet'])} · tin hỏi sâu / nêu ý riêng: {p(deep, c3['n'])} (mẫu 300 tin)"),
    ("Sổ hiểu bài · output", "Viết ≥ 1 ý trong sổ", p(*k["so_viet"]),
     f"{k['so_viet'][0]} / {k['so_viet'][1]} người hoạt động từ 17/11",
     "Có ý được Snoop nhận xét (07 hoặc so_hieu_bai_reviewed)",
     f"Mở tab sổ: {p(d['N4']['mo'], d['N4']['mau_tu_17'])} · viết lại sau nhận xét: {d['so']['pheu'][3]} người"),
]
cards_html = "".join(f"""
<div class="card"><div class="kind">{esc(a)}</div><div class="ttl">{esc(b)}</div>
<div class="big">{c}</div><div class="den">{esc(dn)}</div><div class="def">{esc(df)}</div><div class="cmp">{esc(cm)}</div></div>"""
                     for a, b, c, dn, df, cm in cards)

# ------------------------------------------------------------------ Phần B · Video
v = d["video"]
video_svg = line_chart([
    {"name": "Chỉ tính cặp có phát ≥ 1 giây", "short": "có phát", "c": S1, "pts": v["curve_played"]},
    {"name": "Mọi cặp người × video đã mở", "short": "mọi cặp mở", "c": S2, "pts": v["curve"], "dy": 4},
], xlab="Vị trí trong video (% độ dài)", ylab="% cặp đã xem tới mốc", xfmt=lambda x: f"{x}%", xticks=[0, 25, 50, 75, 100])
vt_rows = "".join(f"<tr><td>{x}%</td><td>{a:.0%}</td><td>{b:.0%}</td></tr>" for (x, a), (_, b) in zip(v["curve"], v["curve_played"]) if x % 25 == 0)
len_rows = "".join(f"<tr><td>{esc(kk)}</td><td>{p(*vv)}</td><td>{n(vv[1])}</td></tr>" for kk, vv in v["theo_do_dai"].items())

# ------------------------------------------------------------------ Phần B · AI scatter
ai = d["ai"]
w, h = 560, 300; L, T, R, B = 48, 12, 16, 40
X = lambda s: L + min(s, 370) / 370 * (w - L - R)
Y = lambda day: T + (day - 0.5) / 15 * (h - T - B)
dots = []
import random
rnd = random.Random(1)
for day, sec, btn in ai["scatter"]:
    y = Y(day) + rnd.uniform(-6, 6)
    col = S2 if btn else S1
    dots.append(f'<circle cx="{X(sec):.1f}" cy="{y:.1f}" r="3" fill="{col}" fill-opacity=".55"><title>Ngày học {day} · giây {sec} · {"bấm nút" if btn else "tự viết"}</title></circle>')
yt = [(1 - (dd - 0.5) / 15, f"N{dd}") for dd in (1, 3, 5, 7, 9, 11, 13, 15)]
xt = [(s / 370, f"{s}s") for s in (0, 60, 120, 180, 240, 300, 360)]
ai_svg = frame(w, h, (L, T, R, B), xt, yt, "Vị trí trong video khi gửi tin (giây)", "Ngày học", dots)
hours = ai["gio"]
hm = max(hours)
hour_bars = "".join(
    f'<rect x="{40 + i * 21}" y="{110 - hv / hm * 90:.1f}" width="17" height="{max(hv / hm * 90, 1):.1f}" rx="2" fill="{S1}"><title>{i}h: {hv} tin tự viết</title></rect>'
    + (f'<text x="{48.5 + i * 21}" y="126" class="tick" text-anchor="middle">{i}h</text>' if i % 3 == 0 else "")
    for i, hv in enumerate(hours))
hour_svg = f'<svg viewBox="0 0 560 132" class="chart"><line x1="36" x2="548" y1="110" y2="110" class="axis"/>{hour_bars}</svg>'
A_VI = {"coc_loc": "0 · cộc lốc", "ngoai_bai": "0 · ngoài bài", "bam_nut": "1 · bấm nút", "dap_ngan": "1 · đáp ngắn",
        "tu_hoi": "2 · tự hỏi", "hoi_sau": "3 · hỏi sâu", "neu_y_rieng": "4 · nêu ý riêng"}
amax = max(v_ for _, v_ in c3["A"])
label_bars = "".join(f'<div class="fn"><span class="fl">{A_VI[k_]}</span><span class="fb" style="width:{v_ / amax * 100:.1f}%"></span><span class="fv">{v_} ({p(v_, c3["n"])})</span></div>' for k_, v_ in c3["A"])
bt_rows = "".join(f"<tr><td>{wk}</td><td>{p(*vv)}</td><td>{n(vv[1])}</td><td>{ai['lat_p90_tuan'][wk]}s</td></tr>" for wk, vv in ai["bam_nut_tuan"].items())

# ------------------------------------------------------------------ Phần C · Phân nhóm
SEG_VI = {"ghe_qua": "Ghé qua", "hoc_deu": "Học đều", "chu_dong": "Học chủ động"}
G4 = c4["nhom"]
seg_bars = "".join(f'<div class="fn"><span class="fl">{SEG_VI[g]}</span><span class="fb" style="width:{G4[g]["n"] / G4["ghe_qua"]["pct"][1] * 100 / 0.5:.1f}%;max-width:100%"></span><span class="fv">{G4[g]["n"]} ({p(*G4[g]["pct"])})</span></div>' for g in SEG_VI)
def segrow(label, f):
    return f"<tr><td>{label}</td>" + "".join(f"<td>{f(G4[g])}</td>" for g in SEG_VI) + "</tr>"
seg_rows = "".join([
    segrow("Số ngày học (median) *", lambda r: f"{r['ngay_med']:g}"),
    segrow("Video: tỷ lệ xem hết (cặp người × video)", lambda r: p(*r["xem_het"])),
    segrow("Video: người xem hết ≥ 1 video", lambda r: p(r["nguoi_xem_het_1"], r["n"])),
    segrow("North Star: bài được xem hết trước buổi LEC", lambda r: p(*r["bai_truoc"])),
    segrow("Người chuẩn bị trước ≥ 1 bài", lambda r: p(r["nguoi_truoc_1"], r["n"])),
    segrow("AI: người tự viết ≥ 1 tin *", lambda r: p(r["nguoi_tu_viet"], r["n"])),
    segrow("AI: người trả lời bạn học AI *", lambda r: p(r["nguoi_tra_loi"], r["n"])),
    segrow("AI: % tin là bấm nút / chép gợi ý", lambda r: p(*r["ti_le_nut"])),
    segrow("Sổ: người mở sổ", lambda r: p(r["nguoi_mo_so"], r["n"])),
    segrow("Sổ: người viết ≥ 1 ý *", lambda r: p(r["nguoi_viet_so"], r["n"])),
])

# ------------------------------------------------------------------ Phần B · Sổ hiểu bài
so = d["so"]
days = [r[0][8:10] + "/" + r[0][5:7] for r in so["theo_ngay"]]
idx = list(range(len(days)))
mx = max(r[1] for r in so["theo_ngay"])
nb_svg = line_chart([
    {"name": "Người mở sổ", "short": "mở sổ", "c": S1, "pts": [[i, r[1]] for i, r in zip(idx, so["theo_ngay"])], "dy": -10},
    {"name": "Người được Snoop nhận xét ≥ 1 ý", "short": "viết + nhận xét", "c": S2, "pts": [[i, r[2]] for i, r in zip(idx, so["theo_ngay"])], "dy": 0},
    {"name": "Người viết lại sau nhận xét", "short": "viết lại", "c": S3, "pts": [[i, r[3]] for i, r in zip(idx, so["theo_ngay"])], "dy": 12},
], xlab="Ngày (từ 17/11, ngày Sổ ra mắt)", ylab="Số người", xfmt=lambda i: days[int(i)], ymax=48, yfmt=lambda v: f"{v:.0f}",
    xticks=[0, 3, 6, 10])
f = so["pheu"]
funnel = "".join(f'<div class="fn"><span class="fl">{esc(t)}</span><span class="fb" style="width:{vv / f[0] * 100:.1f}%"></span><span class="fv">{vv} ({p(vv, f[0])})</span></div>'
                 for t, vv in [("Hoạt động từ 17/11", f[0]), ("Mở sổ", f[1]), ("Được nhận xét ≥ 1 ý", f[2]), ("Viết lại sau nhận xét", f[3])])

n1 = d["N1"]
page = f"""<!DOCTYPE html>
<html lang="vi"><head><meta charset="utf-8"><title>Preclass · Dashboard Chặng 2</title>
<style>
.viz-root {{ color-scheme: light; --surface-0:#f6f6f4; --surface-1:#ffffff; --text-primary:#191919; --text-secondary:#666666;
  --grid:#ececec; --axis:#c9c9c9; --series-1:#257de0; --series-2:#f47230; --series-3:#00b894; }}
@media (prefers-color-scheme: dark) {{ :root:where(:not([data-theme="light"])) .viz-root {{ color-scheme: dark; --surface-0:#111; --surface-1:#191919;
  --text-primary:#efefef; --text-secondary:#9c9c9c; --grid:#2a2a2a; --axis:#444; --series-1:#338ced; --series-2:#e76624; --series-3:#00a888; }} }}
* {{ box-sizing:border-box }}
body {{ margin:0; font-family: "Segoe UI", system-ui, sans-serif; }}
.viz-root {{ background:var(--surface-0); color:var(--text-primary); padding:28px 32px; width:1280px; min-height:100vh; }}
h1 {{ font-size:24px; margin:0 0 4px }} h2 {{ font-size:18px; margin:28px 0 4px }} h3 {{ font-size:15px; margin:0 0 2px }}
.sub, .note {{ color:var(--text-secondary); font-size:13px; line-height:1.45 }}
.cards {{ display:grid; grid-template-columns:repeat(3,1fr); gap:14px; margin-top:12px }}
.card, .panel {{ background:var(--surface-1); border-radius:10px; padding:16px 18px; box-shadow:0 0 0 1px var(--grid) }}
.kind {{ font-size:11px; text-transform:uppercase; letter-spacing:.05em; color:var(--text-secondary) }}
.ttl {{ font-size:15px; font-weight:600; margin-top:2px }} .big {{ font-size:44px; font-weight:600; margin:4px 0 0; font-variant-numeric:tabular-nums }}
.den {{ font-size:13px; color:var(--text-secondary) }} .def {{ font-size:13px; margin-top:8px }} .cmp {{ font-size:12px; color:var(--text-secondary); margin-top:6px; border-top:1px solid var(--grid); padding-top:6px }}
.grid3 {{ display:grid; grid-template-columns:1fr 1fr; gap:14px; margin-top:12px }}
.chart {{ width:100%; height:auto; display:block }}
.grid {{ stroke:var(--grid); stroke-width:1 }} .axis {{ stroke:var(--axis); stroke-width:1 }}
.tick {{ fill:var(--text-secondary); font-size:11px }} .axlab {{ fill:var(--text-secondary); font-size:11px }}
.dlabel {{ fill:var(--text-primary); font-size:12px }}
.hit {{ fill:transparent }} .hit:hover {{ fill:var(--text-secondary); fill-opacity:.15 }}
.legend {{ display:flex; gap:16px; font-size:12px; color:var(--text-primary); margin:6px 0 }} .legend i {{ display:inline-block; width:10px; height:10px; border-radius:2px; margin-right:6px; vertical-align:-1px }}
table {{ border-collapse:collapse; font-size:12px; margin-top:8px }} td, th {{ padding:3px 10px 3px 0; text-align:left; border-bottom:1px solid var(--grid) }}
th {{ color:var(--text-secondary); font-weight:600 }}
.fn {{ display:grid; grid-template-columns:150px 1fr 90px; align-items:center; gap:8px; font-size:13px; margin:6px 0 }}
.fb {{ height:12px; background:var(--series-1); border-radius:0 4px 4px 0; display:block }} .fv {{ color:var(--text-secondary) }}
.placeholder {{ border:1px dashed var(--axis); border-radius:10px; padding:18px; color:var(--text-secondary); font-size:13px; margin-top:12px }}
</style></head>
<body><div class="viz-root">
<h1>Preclass có giúp người học hiểu bài trước buổi lớp không?</h1>
<div class="sub">Khoá AI20K (nhóm <b>AI20K Level 3-4</b> và <b>AI20K Level 2</b>) · 05/11–30/11/2026 · đã lọc <code>dev</code>, <code>labcoach-k3</code>, <code>(không ghi)</code>.
Người hoạt động = có hành vi học (mở/phát video, nhắn AI, dùng sổ): <b>{d['kpi']['hoat_dong'][0]} / {n(d['kpi']['hoat_dong'][1])}</b> tài khoản AI20K ({p(*d['kpi']['hoat_dong'])}).
Mỗi tỷ lệ ghi rõ mẫu số. Rê chuột lên điểm để xem số.</div>

<h2>A · Tổng quan</h2>
<div class="cards">{cards_html}</div>

<h2>B · Theo tính năng</h2>
<div class="grid3">
 <div class="panel"><h3>Video · người học bỏ dở ở đâu?</h3>
  <div class="note">{p(*v['khong_phat'])} cặp người × video được <b>mở mà không phát giây nào</b>: chỗ rơi lớn nhất là trước khi bấm phát. Ai đã phát thì phần lớn xem tới cuối (68%).</div>
  {legend([("Chỉ cặp có phát ≥ 1 giây", S1), ("Mọi cặp đã mở", S2)])}{video_svg}
  <table><tr><th>Mốc</th><th>Mọi cặp mở</th><th>Cặp có phát</th></tr>{vt_rows}</table>
  <table><tr><th>Độ dài video</th><th>Xem hết ≥ 90%</th><th>Số cặp</th></tr>{len_rows}</table></div>
 <div class="panel"><h3>Trợ giảng AI · hỏi lúc nào, ở đoạn nào?</h3>
  <div class="note">Mỗi chấm là một tin (n = {n(len(ai['scatter']))}). Tin tự viết gửi <b>trước</b> buổi LEC của bài: {p(*ai['truoc_buoi'])}. Độ trễ trả lời: median {ai['lat_p50']}s, p90 {ai['lat_p90']}s.</div>
  {legend([("Tự viết", S1), ("Bấm nút (app tự điền)", S2)])}{ai_svg}
  <h3 style="margin-top:10px">Mức chủ động của tin (bộ nhãn A, model gắn trên mẫu 300 tin)</h3>
  <div class="note">Tin hỏi sâu + nêu ý riêng theo tuần: T2 {p(*c3['sau_theo_tuan']['T2'])} · T3 {p(*c3['sau_theo_tuan']['T3'])} · T4 {p(*c3['sau_theo_tuan']['T4'])}. Model khớp với nhãn tay: xem <code>agreement.md</code>.</div>{label_bars}
  <table><tr><th>Tuần</th><th>% tin bấm nút</th><th>Số tin</th><th>Trễ p90</th></tr>{bt_rows}</table></div>
 <div class="panel"><h3>Sổ hiểu bài · từ ngày ra mắt, ai dùng, dùng tới đâu?</h3>
  <div class="note">Đỉnh 27/11 trùng ngày buổi LEC 15 (buổi cuối giai đoạn 1). Chỉ nhóm <b>AI20K Level 3-4</b> có dùng sổ.</div>
  {legend([("Mở sổ", S1), ("Được nhận xét ≥ 1 ý", S2), ("Viết lại sau nhận xét", S3)])}{nb_svg}
  <h3 style="margin-top:10px">Phễu (người, từ 17/11)</h3>{funnel}</div>
 <div class="panel"><h3>Đọc nhanh</h3><div class="note" style="font-size:13px;color:var(--text-primary)">
  1. Chỉ <b>{p(*k['chuan_bi_truoc'])}</b> cặp người × bài được xem hết trước buổi; xem hết bất kỳ lúc nào: {p(d['north_star']['bat_ky'], d['north_star']['mau'])}. Preclass đang là công cụ <b>xem lại</b> nhiều hơn <b>học trước</b>.<br><br>
  2. Người tự viết hỏi AI xem hết {p(*d['gia_thuyet']['H1'][0])} cặp video, người không tự viết {p(*d['gia_thuyet']['H1'][1])}. Nhưng người tự viết vào học nhiều ngày hơn (median 4 so với 2 ngày); so người cùng ≥ 6 ngày học thì còn 66,3% so với 53,1%. Tự viết 1–4 tin hay ≥ 5 tin xem hết như nhau (60,9% · 59,5%): khác biệt nằm ở <b>có</b> tự viết, không ở <b>nhiều</b> tin. Tương quan, chưa phải nhân quả (<code>ch2_h1_phan_tang.py</code>).<br><br>
  3. Nhóm <b>AI20K Level 2</b> gần như không dùng: {d['N2']['AI20K Level 2'][0]} / {d['N2']['AI20K Level 2'][1]} tài khoản hoạt động, so với {p(*d['N2']['AI20K Level 3-4'])} ở Level 3-4.<br><br>
  4. Tin bấm nút tăng từ {p(*ai['bam_nut_tuan']['T1'])} (T1) lên {p(*ai['bam_nut_tuan']['T3'])} (T3): số tin AI tăng chưa chắc là người học chủ động hơn.</div></div>
</div>

<h2>C · Phân nhóm người dùng</h2>
<div class="sub">Chia theo số đếm hành vi (05–30/11): <b>Ghé qua</b> = &lt; 3 ngày có hành vi học · <b>Học đều</b> = ≥ 3 ngày, tự viết &lt; 5 tin AI và chưa viết sổ · <b>Học chủ động</b> = ≥ 3 ngày và (tự viết ≥ 5 tin AI hoặc ≥ 1 ý sổ được nhận xét). Cột có dấu * dùng để chia nhóm nên không dùng để kết luận nhóm khác nhau.</div>
<div class="grid3" style="grid-template-columns:1fr 2fr">
 <div class="panel"><h3>Quy mô nhóm (người hoạt động = {c4['nhom']['ghe_qua']['pct'][1]})</h3>{seg_bars}</div>
 <div class="panel"><h3>Ba nhóm dùng ba tính năng thế nào</h3><table style="width:100%"><tr><th>Chỉ số</th><th>Ghé qua</th><th>Học đều</th><th>Học chủ động</th></tr>{seg_rows}</table>
 <div class="note" style="margin-top:8px">4 pro user đọc kỹ (Chặng 4): 3/4 có tin hỏi sâu / nêu ý riêng 22–38%, 1 người nhắn 49 tin nhưng chỉ 4% sâu và 422/448 lần ghi video là tab chạy nền.</div></div>
</div>
<div class="note" style="margin-top:18px">Nguồn: <code>data/</code> 01–08 · lịch buổi LEC theo nhóm từ thời khoá biểu AI20K giai đoạn 1 (ngoài data Preclass) · tính bằng <code>work/NguyenXuanKhanhLinh-2A202603801/ch2_metrics.py</code>. File này chỉ chứa số đã tổng hợp.</div>
</div></body></html>"""
OUT.parent.mkdir(exist_ok=True)
OUT.write_text(page, encoding="utf-8")
print("Đã ghi", OUT)
