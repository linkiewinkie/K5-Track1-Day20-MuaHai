"""Chặng 1 · Quan sát nhịp từ data (02_app_sessions, 04_video_events).
Chạy từ thư mục gốc repo:  PYTHONIOENCODING=utf-8 python work/NguyenXuanKhanhLinh-2A202603801/ch1_rhythm.py
Chỉ đọc data/, không sửa. Chưa lọc tài khoản test/UAT (việc của Chặng 2)."""
import csv, collections, statistics, datetime as dt
from pathlib import Path

D = Path(__file__).resolve().parents[2] / "data"
def rows(name):
    with open(D / name, encoding="utf-8-sig", newline="") as f:
        yield from csv.DictReader(f)
def ts(s): return dt.datetime.strptime(s, "%Y-%m-%d %H:%M:%S")
WD = ["T2", "T3", "T4", "T5", "T6", "T7", "CN"]

# --- nhóm lớp (để biết bức tranh trước khi lọc) ---
learners = {r["ma_hv"]: r for r in rows("01_learners.csv")}
print("Số tài khoản:", len(learners))
print("Nhóm lớp:", collections.Counter(r["nhom_lop"] for r in learners.values()).most_common())

# --- 02: phiên theo thứ trong tuần / giờ ---
sess = [r for r in rows("02_app_sessions.csv") if r["su_kien"] == "session_started"]
t = [ts(r["thoi_diem_vn"]) for r in sess]
print("\n[02] session_started:", len(sess), "| từ", min(t).date(), "đến", max(t).date())
print("Theo thứ:", {WD[k]: v for k, v in sorted(collections.Counter(x.weekday() for x in t).items())})
print("Theo giờ:", dict(sorted(collections.Counter(x.hour for x in t).items())))
print("Thiết bị:", collections.Counter(r["thiet_bi"] for r in sess))

# --- ngày hoạt động gộp 02 + 04 (từ 06/10, khi cả hai cùng ghi) ---
START = dt.datetime(2026, 10, 6)
days = collections.defaultdict(set)
for r in rows("02_app_sessions.csv"):
    x = ts(r["thoi_diem_vn"])
    if x >= START: days[r["ma_hv"]].add(x.date())
vev = list(rows("04_video_events.csv"))
for r in vev:
    x = ts(r["thoi_diem_vn"])
    if x >= START: days[r["ma_hv"]].add(x.date())
n_days = [len(v) for v in days.values()]
print("\n[02+04 từ 06/10] người có hoạt động:", len(days))
print("Số ngày hoạt động / người: median", statistics.median(n_days),
      "| phân bố", sorted(collections.Counter(min(n, 10) for n in n_days).items()), "(10 = 10+)")
gaps = []
for v in days.values():
    s = sorted(v)
    gaps += [(b - a).days for a, b in zip(s, s[1:])]
gc = collections.Counter(min(g, 15) for g in gaps)
print("Khoảng cách giữa 2 ngày hoạt động liên tiếp (ngày):", len(gaps), "khoảng; median",
      statistics.median(gaps), "| phân bố", sorted(gc.items()), "(15 = 15+)")
# số tuần ISO có hoạt động và số ngày/tuần
wk = collections.defaultdict(lambda: collections.Counter())
for h, v in days.items():
    for d in v: wk[h][d.isocalendar()[1]] += 1
per_week = [c for h in wk for c in wk[h].values()]
print("Số ngày hoạt động trong 1 tuần có hoạt động: median", statistics.median(per_week),
      "| phân bố", sorted(collections.Counter(per_week).items()))

# --- 04: nội dung ngày học N được xem vào ngày lịch nào ---
opened = [r for r in vev if r["su_kien"] == "video_opened"]
print("\n[04] video_opened:", len(opened))
by_day = collections.defaultdict(list)
for r in opened:
    by_day[int(r["ngay_hoc"])].append(ts(r["thoi_diem_vn"]).date())
print("ngay_hoc | lượt mở | người | ngày lịch đầu–cuối | 3 ngày lịch đông nhất (lượt)")
for n in sorted(by_day):
    ds = by_day[n]
    ppl = len({r["ma_hv"] for r in opened if int(r["ngay_hoc"]) == n})
    top = collections.Counter(ds).most_common(3)
    print(f"{n:>3} | {len(ds):>5} | {ppl:>4} | {min(ds)}–{max(ds)} | " +
          ", ".join(f"{d.strftime('%d/%m')}({WD[d.weekday()]}):{c}" for d, c in top))

# lượt mở video theo ngày lịch (để thấy đợt cao điểm)
cal = collections.Counter(ts(r["thoi_diem_vn"]).date() for r in opened)
print("\nLượt mở video theo ngày lịch (top 15):")
for d, c in cal.most_common(15):
    print(f"  {d} {WD[d.weekday()]}: {c}")

# --- Độ dồn: % lượt mở của ngày học N rơi vào ngày lịch đông nhất ±1 ngày ---
print("\nĐộ dồn quanh ngày cao điểm (ngày học 1–15):")
tot = near = 0
for n in range(1, 16):
    ds = by_day.get(n, [])
    if not ds: continue
    peak = collections.Counter(ds).most_common(1)[0][0]
    k = sum(abs((d - peak).days) <= 1 for d in ds)
    tot += len(ds); near += k
    print(f"  ngày học {n:>2}: cao điểm {peak.strftime('%d/%m')} {WD[peak.weekday()]} | {k}/{len(ds)} = {k/len(ds):.0%}")
print(f"  Gộp: {near}/{tot} = {near/tot:.0%}")

# --- Giờ mở video ---
print("\n[04] video_opened theo giờ:", dict(sorted(collections.Counter(ts(r['thoi_diem_vn']).hour for r in opened).items())))
print("[04] video_opened theo thứ:", {WD[k]: v for k, v in sorted(collections.Counter(ts(r['thoi_diem_vn']).weekday() for r in opened).items())})

# --- Theo nhóm lớp: ngày lịch đầu tiên mở video ---
first = {}
for r in opened:
    x = ts(r["thoi_diem_vn"]).date()
    h = r["ma_hv"]
    if h not in first or x < first[h]: first[h] = x
g = collections.defaultdict(list)
for h, d in first.items():
    g[learners.get(h, {}).get("nhom_lop", "?")].append(d)
print("\nNgày đầu mở video theo nhóm lớp (người | sớm nhất | median):")
for k, v in sorted(g.items(), key=lambda kv: -len(kv[1])):
    v.sort()
    print(f"  {k}: {len(v)} | {v[0]} | {v[len(v)//2]}")

# --- Đối chiếu lịch lớp (thông tin từ nhóm, không có trong data):
#     lớp sáng từ 9h, lớp chiều từ 14h. Giả định mỗi buổi ~3 giờ (9–12h, 14–17h), học ngày thường.
def slot(x):
    h = x.hour
    if 9 <= h < 12: return "trong_buoi_sang"
    if 14 <= h < 17: return "trong_buoi_chieu"
    if 6 <= h < 9: return "sang_som_truoc_9h"
    if 12 <= h < 14: return "trua_12_14h"
    if 17 <= h < 21: return "chieu_toi_17_21h"
    return "dem_21_6h"
print("\nLượt mở video theo khung giờ (gộp, chỉ ngày thường T2–T6):")
wk_open = [r for r in opened if ts(r["thoi_diem_vn"]).weekday() < 5]
c = collections.Counter(slot(ts(r["thoi_diem_vn"])) for r in wk_open)
for k, v in c.most_common(): print(f"  {k}: {v} ({v/len(wk_open):.0%})")

print("\nTheo nhóm lớp (ngày thường): % trong buổi sáng | % trong buổi chiều | % ngoài giờ lớp | lượt")
gr = collections.defaultdict(collections.Counter)
for r in wk_open:
    gr[learners.get(r["ma_hv"], {}).get("nhom_lop", "?")][slot(ts(r["thoi_diem_vn"]))] += 1
for k, cc in sorted(gr.items(), key=lambda kv: -sum(kv[1].values())):
    n = sum(cc.values())
    print(f"  {k}: {cc['trong_buoi_sang']/n:.0%} | {cc['trong_buoi_chieu']/n:.0%} | "
          f"{1-(cc['trong_buoi_sang']+cc['trong_buoi_chieu'])/n:.0%} | {n}")

# Mỗi người: buổi nào chiếm đa số trong giờ lớp → đoán lớp sáng/chiều
per = collections.defaultdict(collections.Counter)
for r in wk_open:
    per[r["ma_hv"]][slot(ts(r["thoi_diem_vn"]))] += 1
lab = collections.Counter()
for h, cc in per.items():
    s, a = cc["trong_buoi_sang"], cc["trong_buoi_chieu"]
    lab["sang" if s > 2 * a and s >= 3 else "chieu" if a > 2 * s and a >= 3 else "khong_ro"] += 1
print("\nĐoán lớp theo giờ xem (≥3 lượt và gấp đôi buổi kia):", dict(lab))

# Lần đầu mở bài N so với ngày cao điểm của bài: trước ngày đó, đúng ngày (trước/trong/sau giờ), hay sau
print("\nLần đầu mỗi người mở bài N (ngày học 1–15), so với ngày cao điểm của bài:")
peak = {n: collections.Counter(by_day[n]).most_common(1)[0][0] for n in range(1, 16) if n in by_day}
firstopen = {}
for r in opened:
    n = int(r["ngay_hoc"])
    if n not in peak: continue
    k = (r["ma_hv"], n); x = ts(r["thoi_diem_vn"])
    if k not in firstopen or x < firstopen[k]: firstopen[k] = x
cat = collections.Counter()
for (h, n), x in firstopen.items():
    d = (x.date() - peak[n]).days
    if d < 0: cat["truoc_ngay_cao_diem"] += 1
    elif d == 0:
        cat["dung_ngay_truoc_9h" if x.hour < 9 else "dung_ngay_9_12h" if x.hour < 12 else
            "dung_ngay_12_14h" if x.hour < 14 else "dung_ngay_14_17h" if x.hour < 17 else "dung_ngay_sau_17h"] += 1
    else: cat["sau_ngay_cao_diem"] += 1
tot = sum(cat.values())
for k in ["truoc_ngay_cao_diem", "dung_ngay_truoc_9h", "dung_ngay_9_12h", "dung_ngay_12_14h",
          "dung_ngay_14_17h", "dung_ngay_sau_17h", "sau_ngay_cao_diem"]:
    print(f"  {k}: {cat[k]} ({cat[k]/tot:.0%})")
print("  tổng cặp người × bài:", tot)

# Tinh hơn: với người đoán được lớp (sáng 9h / chiều 14h), lần đầu mở bài N là trước, trong hay sau buổi lớp
# (lấy ngày cao điểm của bài làm ngày buổi lớp, buổi dài 3 giờ)
klass = {}
for h, cc in per.items():
    s, a = cc["trong_buoi_sang"], cc["trong_buoi_chieu"]
    if s > 2 * a and s >= 3: klass[h] = 9
    elif a > 2 * s and a >= 3: klass[h] = 14
res = collections.defaultdict(collections.Counter)
for (h, n), x in firstopen.items():
    if h not in klass: continue
    start = dt.datetime.combine(peak[n], dt.time(klass[h]))
    k = "truoc_buoi" if x < start else "trong_buoi" if x < start + dt.timedelta(hours=3) else "sau_buoi"
    res["sang" if klass[h] == 9 else "chieu"][k] += 1
print("\nLần đầu mở bài N so với buổi lớp (chỉ người đoán được lớp):")
for g, cc in res.items():
    n = sum(cc.values())
    print(f"  lớp {g}: trước {cc['truoc_buoi']/n:.0%} | trong {cc['trong_buoi']/n:.0%} | sau {cc['sau_buoi']/n:.0%} | {n} cặp")
allc = sum(res.values(), collections.Counter()); n = sum(allc.values())
print(f"  gộp: trước {allc['truoc_buoi']/n:.0%} | trong {allc['trong_buoi']/n:.0%} | sau {allc['sau_buoi']/n:.0%} | {n} cặp")

# ======================================================================
# Đối chiếu LỊCH LEC THẬT giai đoạn 1 (05–28/11), lấy từ TKB AI20K ở mức NHÓM
# (lich_lec_gd1.csv: nhom_tkb, lec, ngay, bat_dau, ket_thuc). Không dùng dữ liệu học viên.
# Giả định: ngay_hoc N trên Preclass = buổi LEC N. Nối nhóm:
#   Preclass "AI20K Level 2"   -> L2A/L2B (hai nhóm cùng lịch LEC)
#   Preclass "AI20K Level 3-4" -> L3A hoặc L3B (Preclass không tách A/B):
#       "trước" = trước buổi sớm hơn của hai nhóm; "sau" = sau khi buổi muộn hơn kết thúc; còn lại = "trong/không rõ"
# Nhóm 3A/3B/2A/2B (khoá tháng 10) không có trong TKB này -> không tính.
# ======================================================================
LEC = collections.defaultdict(dict)
with open(Path(__file__).with_name("lich_lec_gd1.csv"), encoding="utf-8") as f:
    for r in csv.DictReader(f):
        s = dt.datetime.strptime(r["ngay"] + " " + r["bat_dau"], "%Y-%m-%d %H:%M")
        e = dt.datetime.strptime(r["ngay"] + " " + r["ket_thuc"], "%Y-%m-%d %H:%M")
        LEC[r["nhom_tkb"]][int(r["lec"])] = (s, e)
def window(nhom, n):
    if nhom == "AI20K Level 2": return LEC["L2A"].get(n)
    if nhom == "AI20K Level 3-4":
        a, b = LEC["L3A"].get(n), LEC["L3B"].get(n)
        if a and b: return (min(a[0], b[0]), max(a[1], b[1]))
    return None

print("\nKhớp ngày cao điểm của bài N với ngày LEC N:")
for n in range(1, 16):
    if n in peak:
        print(f"  bài {n:>2}: cao điểm {peak[n]} | L3A {LEC['L3A'][n][0]:%d/%m %H:%M} | "
              f"L3B {LEC['L3B'][n][0]:%d/%m %H:%M} | L2 {LEC['L2A'][n][0]:%d/%m %H:%M}")

def classify(x, w):
    s, e = w
    if x < s:
        return "truoc_ngay_hom_truoc_tro_ve" if x.date() < s.date() else "truoc_cung_ngay"
    return "trong_buoi_hoac_khong_ro" if x < e else "sau_buoi"
ORDER = ["truoc_ngay_hom_truoc_tro_ve", "truoc_cung_ngay", "trong_buoi_hoac_khong_ro", "sau_buoi"]
for label, src in [("LẦN ĐẦU mở bài N", firstopen.items()),
                   ("MỌI lượt mở bài N", (((r["ma_hv"], int(r["ngay_hoc"])), ts(r["thoi_diem_vn"])) for r in opened))]:
    res = collections.defaultdict(collections.Counter)
    for (h, n), x in src:
        nhom = learners.get(h, {}).get("nhom_lop")
        w = window(nhom, n) if 1 <= n <= 15 else None
        if w: res[nhom][classify(x, w)] += 1
    print(f"\n{label} so với buổi LEC N (bài 1–15):")
    tot = sum(res.values(), collections.Counter())
    for k, cc in list(res.items()) + [("GỘP", tot)]:
        n_ = sum(cc.values())
        print(f"  {k}: " + " | ".join(f"{o} {cc[o]/n_:.0%}" for o in ORDER) + f" | n={n_}")

# Tách bài 1–4 (tuần đầu, nhiều người vào Preclass muộn rồi học bù) và bài 5–15
for lo, hi in [(1, 4), (5, 15)]:
    cc = collections.Counter()
    for (h, n), x in firstopen.items():
        if not lo <= n <= hi: continue
        w = window(learners.get(h, {}).get("nhom_lop"), n)
        if w: cc[classify(x, w)] += 1
    n_ = sum(cc.values())
    print(f"\nLẦN ĐẦU mở bài {lo}–{hi}: " + " | ".join(f"{o} {cc[o]/n_:.0%}" for o in ORDER) + f" | n={n_}")
    # "sau buổi" thì sau bao lâu
    lag = collections.Counter()
    for (h, n), x in firstopen.items():
        if not lo <= n <= hi: continue
        w = window(learners.get(h, {}).get("nhom_lop"), n)
        if w and x >= w[1]:
            d = (x.date() - w[1].date()).days
            lag["cung_ngay" if d == 0 else "1_ngay" if d == 1 else "2_6_ngay" if d < 7 else "7+_ngay"] += 1
    print("   trong số 'sau buổi':", dict(lag))
