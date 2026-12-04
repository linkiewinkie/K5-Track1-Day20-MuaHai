"""Chặng 2 · Lọc tài khoản, 5 ngã rẽ, bộ metric, số cho dashboard.

Chạy từ thư mục gốc repo:
    PYTHONIOENCODING=utf-8 python work/NguyenXuanKhanhLinh-2A202603801/ch2_metrics.py
Chỉ đọc data/ (không sửa). Ghi ra (cùng thư mục với script):
    - dashboard_data.json : CHỈ bảng đã tổng hợp, không có chữ người học, không có mã người học
    - kiem_tay_10_cap.md  : dấu vết 10 cặp người × video để kiểm tay (không có chữ người học)
Thư viện chuẩn Python, không cần pandas.
"""
import csv, collections, statistics, datetime as dt, json, random
from pathlib import Path

HERE = Path(__file__).resolve().parent
D = HERE.parents[1] / "data"
OUT = {}

def rows(name):
    with open(D / name, encoding="utf-8-sig", newline="") as f:
        return list(csv.DictReader(f))
def ts(s): return dt.datetime.strptime(s, "%Y-%m-%d %H:%M:%S")
def pct(a, b): return f"{a}/{b} = {a / b:.1%}" if b else f"{a}/0"
def r3(x): return round(x, 4)

learners = {r["ma_hv"]: r for r in rows("01_learners.csv")}
S02, V03, E04 = rows("02_app_sessions.csv"), rows("03_videos.csv"), rows("04_video_events.csv")
C05, A06 = rows("05_tutor_chat.csv"), rows("06_ai_classmate_messages.csv")
N07, N08 = rows("07_notebook_entries.csv"), rows("08_notebook_events.csv")
grp = lambda h: learners[h]["nhom_lop"]

# ---------------------------------------------------------------- N1 · lọc tài khoản
TEST = {"dev", "labcoach-k3", "(không ghi)"}           # phương án chọn
TEST_MIN = {"dev", "labcoach-k3"}                      # phương án bỏ: giữ "(không ghi)"
AI20K = {"AI20K Level 3-4", "AI20K Level 2"}
START, END = dt.datetime(2026, 11, 5), dt.datetime(2026, 12, 1)   # khoá AI20K: 05/11 → hết 30/11
NB_LAUNCH = dt.datetime(2026, 11, 17)

# ---------------------------------------------------------------- tin do nút sinh
def is_button(text):
    t = text.strip().lower()
    return t.startswith("giải thích giúp mình đoạn này trong bài giảng") or "vì sao mình chọn sai câu này" in t
for r in C05: r["_btn"] = is_button(r["cau_hoc_vien_viet"]); r["_t"] = ts(r["thoi_diem_vn"])

# ---------------------------------------------------------------- video: phủ (đoạn trùng tính 1 lần)
dur = {r["video"]: float(r["do_dai_giay"]) for r in V03 if r["do_dai_giay"]}
vday = {r["video"]: int(r["ngay_hoc"]) for r in V03}
def parse(seg):
    out = []
    for p in seg.split(";"):
        if "-" in p:
            a, b = p.split("-", 1)
            try: a, b = float(a), float(b)
            except ValueError: continue
            if b > a: out.append((a, b))
    return out
def union_len(iv, cap):
    tot, cur = 0.0, None
    for a, b in sorted((max(0, a), min(cap, b)) for a, b in iv):
        if b <= a: continue
        if cur and a <= cur[1]: cur[1] = max(cur[1], b)
        else:
            if cur: tot += cur[1] - cur[0]
            cur = [a, b]
    if cur: tot += cur[1] - cur[0]
    return tot
def covers(iv, x): return any(a <= x < b for a, b in iv)

pairs = collections.defaultdict(lambda: {"ev": [], "iv": [], "ended": False, "opens": 0, "naive": 0.0,
                                        "t_done": None, "first_open": None})
for r in sorted(E04, key=lambda r: r["thoi_diem_vn"]):
    k = (r["ma_hv"], r["video"]); p = pairs[k]; t = ts(r["thoi_diem_vn"]); p["ev"].append(r)
    if r["su_kien"] == "video_opened":
        p["opens"] += 1
        p["first_open"] = p["first_open"] or t
    elif r["su_kien"] == "video_ended": p["ended"] = True
    elif r["su_kien"] == "video_segments_flushed" and r["cac_doan_da_xem"]:
        iv = parse(r["cac_doan_da_xem"]); p["iv"] += iv; p["naive"] += sum(b - a for a, b in iv)
        if r["video"] in dur and p["t_done"] is None and union_len(p["iv"], dur[r["video"]]) >= 0.9 * dur[r["video"]]:
            p["t_done"] = t                              # lúc đạt 90% lần đầu
for (h, v), p in pairs.items():
    p["cov"] = union_len(p["iv"], dur[v]) / dur[v] if v in dur else None
    p["naive_ratio"] = p["naive"] / dur[v] if v in dur else None
    p["t0"] = p["first_open"] or ts(p["ev"][0]["thoi_diem_vn"])

# ---------------------------------------------------------------- dấu vết theo người
def learn_traces():
    """(ma_hv, thời điểm, nguồn) cho hành vi HỌC: mở/phát video, nhắn AI, sổ hiểu bài."""
    for r in E04:
        if r["su_kien"] in ("video_opened", "video_segments_flushed", "video_ended"): yield r["ma_hv"], ts(r["thoi_diem_vn"]), "04"
    for r in C05: yield r["ma_hv"], r["_t"], "05"
    for r in N08: yield r["ma_hv"], ts(r["thoi_diem_vn"]), "08"
    for r in N07: yield r["ma_hv"], ts(r["tao_luc_vn"]), "07"
def any_traces():
    yield from learn_traces()
    for r in S02: yield r["ma_hv"], ts(r["thoi_diem_vn"]), "02"
    for r in A06: yield r["ma_hv"], ts(r["thoi_diem_vn"]), "06"

def active(groups_ok, traces, t0=None, t1=None):
    s = set()
    for h, t, _ in traces():
        if groups_ok(grp(h)) and (t0 is None or t >= t0) and (t1 is None or t < t1): s.add(h)
    return s

# ---------------------------------------------------------------- các hàm số chính (dùng lại cho N1)
def video_completion(people, t0=None, t1=None, thr=0.9):
    ps = [p for (h, v), p in pairs.items() if h in people and p["cov"] is not None
          and (t0 is None or p["t0"] >= t0) and (t1 is None or p["t0"] < t1)]
    return sum(p["cov"] >= thr for p in ps), len(ps)
def self_writers(people, t0=None, t1=None):
    return {r["ma_hv"] for r in C05 if r["ma_hv"] in people and not r["_btn"]
            and (t0 is None or r["_t"] >= t0) and (t1 is None or r["_t"] < t1)}

print("=" * 70, "\nN1 · LỌC TÀI KHOẢN")
cnt_grp = collections.Counter(r["nhom_lop"] for r in learners.values())
for g in sorted(TEST): print(f"  {g}: {cnt_grp[g]} tài khoản")
n1 = {}
for name, bad in [("khong_loc", set()), ("bo_dev_labcoach", TEST_MIN), ("chon_bo_ca_khong_ghi", TEST)]:
    ok = lambda g, bad=bad: g not in bad
    acc = [h for h in learners if ok(grp(h))]
    act = active(ok, learn_traces)
    vc = video_completion(act)
    sw = self_writers(act)
    msgs = sum(1 for r in C05 if ok(grp(r["ma_hv"])))
    btn = sum(1 for r in C05 if ok(grp(r["ma_hv"])) and r["_btn"])
    n1[name] = dict(tai_khoan=len(acc), hoat_dong=len(act), tin=msgs, tin_bam_nut=btn,
                    xem_het=vc, tu_viet=len(sw))
    print(f"  [{name}] tài khoản {len(acc)} | hoạt động (dấu vết học, cả kỳ) {len(act)} | tin chat {msgs} "
          f"(bấm nút {pct(btn, msgs)}) | xem hết ≥90% {pct(*vc)} | người tự viết ≥1 tin {pct(len(sw), len(act))}")
OUT["N1"] = n1
real = lambda g: g not in TEST
# hành vi lạ của nhóm bị lọc (để ghi bằng chứng)
for g in sorted(TEST):
    hs = [h for h in learners if grp(h) == g]
    print(f"  bằng chứng {g}: tạo TK {collections.Counter(learners[h]['ngay_tao_tai_khoan'] for h in hs).most_common(2)}, "
          f"tin chat {sum(1 for r in C05 if grp(r['ma_hv']) == g)}, dòng 04 {sum(1 for r in E04 if grp(r['ma_hv']) == g)}")

# ---------------------------------------------------------------- N2 · ai là người hoạt động, khoảng nào
print("=" * 70, "\nN2 · NGƯỜI HOẠT ĐỘNG")
acc_ai = [h for h in learners if grp(h) in AI20K]
A_chon = active(lambda g: g in AI20K, learn_traces, START, END)
A_any_ai = active(lambda g: g in AI20K, any_traces, START, END)
A_real_all = active(real, any_traces)
A_real_learn = active(real, learn_traces)
acc_real = [h for h in learners if real(grp(h))]
print(f"  CHỌN: AI20K, 05/11–30/11, có dấu vết HỌC (04/05/07/08): {pct(len(A_chon), len(acc_ai))} tài khoản AI20K")
print(f"  bỏ 1: AI20K, 05/11–30/11, dấu vết BẤT KỲ (thêm 02 đăng nhập, 06 lời AI hiện ra): {pct(len(A_any_ai), len(acc_ai))}")
print(f"  bỏ 2: mọi tài khoản thật, CẢ KỲ 10/09–30/11, dấu vết bất kỳ: {pct(len(A_real_all), len(acc_real))}")
print(f"       (mọi tài khoản thật, cả kỳ, dấu vết học: {pct(len(A_real_learn), len(acc_real))})")
only_login = A_any_ai - A_chon
print(f"  người AI20K chỉ có đăng nhập / lời AI hiện ra mà không có hành vi học: {len(only_login)}")
sess_people = {r["ma_hv"] for r in S02 if r["su_kien"] == "session_started"}
chat_only = {r["ma_hv"] for r in C05 if grp(r["ma_hv"]) in AI20K and r["_t"] >= START} - sess_people
print(f"  người AI20K có tin chat nhưng không có phiên (02 session_started): {len(chat_only)} → vẫn tính là hoạt động")
sw_chon, sw_b2 = self_writers(A_chon, START, END), self_writers(A_real_all)
print(f"  Ảnh hưởng lên '% người hoạt động tự viết ≥1 tin AI': chọn {pct(len(sw_chon), len(A_chon))} | bỏ 1 "
      f"{pct(len(self_writers(A_any_ai, START, END)), len(A_any_ai))} | bỏ 2 {pct(len(sw_b2), len(A_real_all))}")
OUT["N2"] = dict(chon=[len(A_chon), len(acc_ai)], bo1=[len(A_any_ai), len(acc_ai)], bo2=[len(A_real_all), len(acc_real)],
                 tu_viet_chon=[len(sw_chon), len(A_chon)], tu_viet_bo2=[len(sw_b2), len(A_real_all)])
ACT = A_chon                                     # quần thể chính cho mọi số sau
never = [h for h in acc_ai if h not in A_any_ai]
print(f"  Tài khoản AI20K không có dấu vết nào từ 05/11: {pct(len(never), len(acc_ai))}")
for g in sorted(AI20K):
    a = [h for h in acc_ai if grp(h) == g]
    print(f"    {g}: hoạt động {pct(sum(h in ACT for h in a), len(a))}")
    OUT["N2"][g] = [sum(h in ACT for h in a), len(a)]

# ---------------------------------------------------------------- N3 · xem hết
print("=" * 70, "\nN3 · XEM HẾT (AI20K hoạt động, video có độ dài, cặp bắt đầu 05/11–30/11)")
P = [(k, p) for k, p in pairs.items() if k[0] in ACT and p["cov"] is not None and START <= p["t0"] < END]
n = len(P)
c90 = sum(p["cov"] >= 0.9 for _, p in P)
cend = sum(p["ended"] for _, p in P)
cnaive = sum(p["naive_ratio"] >= 0.9 for _, p in P)
over100 = sum(p["naive_ratio"] > 1.0 for _, p in P)
ended_low = sum(p["ended"] and p["cov"] < 0.5 for _, p in P)
cov_hi_noend = sum(p["cov"] >= 0.9 and not p["ended"] for _, p in P)
opens = sum(p["opens"] for _, p in P); open_end = sum(1 for (h, v), p in P for e in p["ev"] if e["su_kien"] == "video_ended")
print(f"  Đơn vị CHỌN: cặp người × video. Số cặp: {n} (từ {len({k[0] for k, _ in P})} người)")
print(f"  CHỌN  phần đã phát (trùng tính 1 lần) ≥ 90%: {pct(c90, n)}")
print(f"  bỏ a  có sự kiện video_ended: {pct(cend, n)}")
print(f"  bỏ b  cộng thẳng các đoạn (không gộp trùng) ≥ 90%: {pct(cnaive, n)}  | cặp có tổng > 100%: {over100}")
print(f"  bỏ c  đơn vị = mỗi lần mở: lượt video_ended / lượt video_opened = {pct(open_end, opens)}")
print(f"  ngưỡng 80% / 95%: {pct(sum(p['cov'] >= 0.8 for _, p in P), n)} / {pct(sum(p['cov'] >= 0.95 for _, p in P), n)}")
print(f"  'ended' nhưng phủ < 50% (tua tới cuối): {ended_low} cặp | phủ ≥ 90% mà không có 'ended': {cov_hi_noend} cặp")
ppl_any = {k[0] for k, p in P if p["cov"] >= 0.9}
print(f"  Theo NGƯỜI: người xem hết ≥1 video {pct(len(ppl_any), len(ACT))} người hoạt động")
OUT["N3"] = dict(cap=n, chon=c90, ended=cend, naive=cnaive, over100=over100, ended_low=ended_low,
                 open_end=[open_end, opens], nguoi_xem_het_1=[len(ppl_any), len(ACT)])

# ---------------------------------------------------------------- N4 · ai dùng Sổ hiểu bài
print("=" * 70, "\nN4 · SỔ HIỂU BÀI")
nb_open = {r["ma_hv"] for r in N08 if r["su_kien"] == "so_hieu_bai_opened" and grp(r["ma_hv"]) in AI20K}
nb_write = ({r["ma_hv"] for r in N07 if grp(r["ma_hv"]) in AI20K} |
            {r["ma_hv"] for r in N08 if r["su_kien"] == "so_hieu_bai_reviewed" and grp(r["ma_hv"]) in AI20K})
ACT_NB = active(lambda g: g in AI20K, learn_traces, NB_LAUNCH, END)
print(f"  Người hoạt động AI20K từ 17/11: {len(ACT_NB)}")
for a_name, A in [("mở tab sổ", nb_open), ("viết ≥1 ý (07 hoặc reviewed)", nb_write)]:
    for d_name, Dn in [("toàn bộ TK AI20K", set(acc_ai)), ("hoạt động 05/11–30/11", ACT), ("hoạt động từ 17/11 (CHỌN)", ACT_NB)]:
        print(f"  {a_name:<30} / {d_name:<26}: {pct(len(A & Dn), len(Dn))}")
OUT["N4"] = dict(mo=len(nb_open & ACT_NB), viet=len(nb_write & ACT_NB), mau_tu_17=len(ACT_NB),
                 viet_tren_tat_ca=[len(nb_write & set(acc_ai)), len(acc_ai)], viet_tren_act=[len(nb_write & ACT), len(ACT)])
print("  nhóm của người dùng sổ (mọi nhóm):", collections.Counter(grp(r["ma_hv"]) for r in N08 if r["su_kien"] == "so_hieu_bai_opened").most_common())

# ---------------------------------------------------------------- N5 · quay lại
print("=" * 70, "\nN5 · QUAY LẠI (AI20K hoạt động, 05/11–30/11)")
sess = collections.Counter(r["ma_hv"] for r in S02 if r["su_kien"] == "session_started" and r["ma_hv"] in ACT and START <= ts(r["thoi_diem_vn"]) < END)
days = collections.defaultdict(set)
for h, t, _ in learn_traces():
    if h in ACT and START <= t < END: days[h].add(t.date())
ret_sess = sum(sess[h] >= 2 for h in ACT); ret_days = sum(len(days[h]) >= 2 for h in ACT)
one_sess_many_days = sum(sess[h] <= 1 and len(days[h]) >= 2 for h in ACT)
many_sess_one_day = sum(sess[h] >= 2 and len(days[h]) == 1 for h in ACT)
print(f"  bỏ  ≥ 2 PHIÊN (02 session_started): {pct(ret_sess, len(ACT))}")
print(f"  CHỌN ≥ 2 NGÀY có hành vi học: {pct(ret_days, len(ACT))}")
print(f"  ≤1 phiên nhưng ≥2 ngày học (để tab mở / không ghi phiên): {one_sess_many_days} | ≥2 phiên mà chỉ 1 ngày: {many_sess_one_day}")
print(f"  số phiên median {statistics.median([sess[h] for h in ACT])} | số ngày học median {statistics.median([len(days[h]) for h in ACT])}")
OUT["N5"] = dict(phien=[ret_sess, len(ACT)], ngay=[ret_days, len(ACT)], mot_phien_nhieu_ngay=one_sess_many_days,
                 nhieu_phien_mot_ngay=many_sess_one_day)

# ---------------------------------------------------------------- lịch LEC (từ Chặng 1)
LEC = collections.defaultdict(dict)
with open(HERE / "lich_lec_gd1.csv", encoding="utf-8") as f:
    for r in csv.DictReader(f):
        LEC[r["nhom_tkb"]][int(r["lec"])] = dt.datetime.strptime(r["ngay"] + " " + r["bat_dau"], "%Y-%m-%d %H:%M")
def lec_start(h, n):
    g = grp(h)
    if g == "AI20K Level 2": return LEC["L2A"].get(n)
    if g == "AI20K Level 3-4" and n in LEC["L3A"]: return min(LEC["L3A"][n], LEC["L3B"][n])
    return None

# ---------------------------------------------------------------- core action theo tuần khoá
WEEKS = [("T1", dt.datetime(2026, 11, 5), dt.datetime(2026, 11, 9)), ("T2", dt.datetime(2026, 11, 9), dt.datetime(2026, 11, 16)),
         ("T3", dt.datetime(2026, 11, 16), dt.datetime(2026, 11, 23)), ("T4", dt.datetime(2026, 11, 23), dt.datetime(2026, 11, 30))]
def week_of(t):
    for w, a, b in WEEKS:
        if a <= t < b: return w
core = collections.defaultdict(set)          # ma_hv -> {tuần có core action}
core_first = {}
for (h, v), p in pairs.items():
    if h in ACT and p["t_done"] and START <= p["t_done"] < END:
        w = week_of(p["t_done"]); w and core[h].add(w)
        core_first[h] = min(core_first.get(h, p["t_done"]), p["t_done"])
for r in C05:
    if r["ma_hv"] in ACT and not r["_btn"] and START <= r["_t"] < END:
        w = week_of(r["_t"]); w and core[r["ma_hv"]].add(w)
        core_first[r["ma_hv"]] = min(core_first.get(r["ma_hv"], r["_t"]), r["_t"])
for r in N08:
    if r["ma_hv"] in ACT and r["su_kien"] == "so_hieu_bai_reviewed":
        t = ts(r["thoi_diem_vn"]); w = week_of(t); w and core[r["ma_hv"]].add(w)
        core_first[r["ma_hv"]] = min(core_first.get(r["ma_hv"], t), t)

print("=" * 70, "\nRETENTION theo tuần khoá (core action = xem hết ≥1 video ≥90% HOẶC tự viết ≥1 tin AI HOẶC được Snoop nhận xét ≥1 ý)")
ret = {}
for cw, a, b in WEEKS[:3]:
    cohort = [h for h, t in core_first.items() if a <= t < b]
    row = {}
    for w, _, _ in WEEKS:
        if w > cw: row[w] = [sum(w in core[h] for h in cohort), len(cohort)]
    ret[cw] = row
    print(f"  nhóm bắt đầu {cw} (n={len(cohort)}): " + " | ".join(f"{w} {pct(*v)}" for w, v in row.items()))
# phương án bỏ: quay lại = có BẤT KỲ dấu vết học trong tuần (kể cả chỉ mở video)
anyw = collections.defaultdict(set)
for h, t, _ in learn_traces():
    if h in ACT and START <= t < END: w = week_of(t); w and anyw[h].add(w)
coh = [h for h, t in core_first.items() if WEEKS[1][1] <= t < WEEKS[1][2]]
print("  (bỏ) cùng nhóm T2, quay lại = bất kỳ dấu vết học: " + " | ".join(f"{w} {pct(sum(w in anyw[h] for h in coh), len(coh))}" for w in ["T3", "T4"]))
OUT["retention"] = ret
OUT["retention_bo"] = {w: [sum(w in anyw[h] for h in coh), len(coh)] for w in ["T3", "T4"]}

# ---------------------------------------------------------------- activation
print("=" * 70, "\nACTIVATION: bắt đầu = lần đầu mở video (không dùng ngày tạo TK); activation = xem hết ≥1 video (≥90%) trong 72 giờ")
first_open = {}
for (h, v), p in pairs.items():
    if h in ACT and p["first_open"] and START <= p["first_open"] < END:
        first_open[h] = min(first_open.get(h, p["first_open"]), p["first_open"])
first_done = {}
for (h, v), p in pairs.items():
    if h in first_open and p["t_done"]: first_done[h] = min(first_done.get(h, p["t_done"]), p["t_done"])
act72 = sum(h in first_done and first_done[h] - first_open[h] <= dt.timedelta(hours=72) for h in first_open)
act_ever = sum(h in first_done for h in first_open)
print(f"  activation 72h: {pct(act72, len(first_open))} | xem hết bất kỳ lúc nào: {pct(act_ever, len(first_open))}")
OUT["activation"] = [act72, len(first_open)]

# ---------------------------------------------------------------- North Star: bài được chuẩn bị TRƯỚC buổi LEC
print("=" * 70, "\nNORTH STAR: cặp người × bài N (1–15) có ≥1 video của bài xem hết ≥90% TRƯỚC giờ bắt đầu LEC N")
lesson = collections.defaultdict(lambda: {"done_before": False, "done_any": False, "opened": False})
for (h, v), p in pairs.items():
    n_ = vday.get(v)
    if h not in ACT or not n_ or n_ > 15: continue
    s = lec_start(h, n_)
    if not s: continue
    L_ = lesson[(h, n_)]; L_["opened"] = True
    if p["t_done"]:
        L_["done_any"] = True
        if p["t_done"] < s: L_["done_before"] = True
nl = len(lesson)
nb_ = sum(x["done_before"] for x in lesson.values()); na_ = sum(x["done_any"] for x in lesson.values())
print(f"  cặp người × bài có mở video: {nl} | chuẩn bị trước buổi: {pct(nb_, nl)} | xem hết bất kỳ lúc nào: {pct(na_, nl)}")
ns_week = collections.OrderedDict()
for n_ in range(1, 16):
    items = [x for (h, m), x in lesson.items() if m == n_]
    ns_week[n_] = [sum(x["done_before"] for x in items), sum(x["done_any"] for x in items), len(items)]
print("  theo bài: " + " | ".join(f"{k}:{v[0]}/{v[2]}" for k, v in ns_week.items()))
OUT["north_star"] = dict(truoc=nb_, bat_ky=na_, mau=nl, theo_bai=ns_week)

# ---------------------------------------------------------------- AI: dùng trợ giảng
print("=" * 70, "\nTRỢ GIẢNG AI (AI20K hoạt động, 05/11–30/11)")
M = [r for r in C05 if r["ma_hv"] in ACT and START <= r["_t"] < END]
any_msg = {r["ma_hv"] for r in M}; self_msg = {r["ma_hv"] for r in M if not r["_btn"]}
print(f"  tin: {len(M)} | do nút sinh: {pct(sum(r['_btn'] for r in M), len(M))}")
print(f"  người có ≥1 tin (kể cả bấm nút): {pct(len(any_msg), len(ACT))} | người TỰ VIẾT ≥1 tin: {pct(len(self_msg), len(ACT))}")
lat = sorted(int(r["do_tre_ms"]) for r in M if r["do_tre_ms"])
q = lambda a, p: a[min(len(a) - 1, int(p * len(a)))]
print(f"  độ trễ AI: median {q(lat, .5) / 1000:.1f}s | p90 {q(lat, .9) / 1000:.1f}s (n={len(lat)})")
bt_week = {w: [sum(r["_btn"] for r in M if week_of(r["_t"]) == w), sum(1 for r in M if week_of(r["_t"]) == w)] for w, _, _ in WEEKS}
lat_week = {}
for w, _, _ in WEEKS:
    l = sorted(int(r["do_tre_ms"]) for r in M if r["do_tre_ms"] and week_of(r["_t"]) == w)
    lat_week[w] = round(q(l, .9) / 1000, 1) if l else None
print("  % tin bấm nút theo tuần:", {w: pct(*v) for w, v in bt_week.items()}, "| p90 trễ (s):", lat_week)
pre = [r for r in M if not r["_btn"] and lec_start(r["ma_hv"], int(r["ngay_hoc"])) ]
pre_b = sum(r["_t"] < lec_start(r["ma_hv"], int(r["ngay_hoc"])) for r in pre)
print(f"  tin tự viết gửi TRƯỚC buổi LEC của bài đó: {pct(pre_b, len(pre))}")
scatter = [[int(r["ngay_hoc"]), round(float(r["vi_tri_trong_video_giay"])), int(r["_btn"])] for r in M if r["vi_tri_trong_video_giay"]]
hour_hist = collections.Counter(r["_t"].hour for r in M if not r["_btn"])
OUT["ai"] = dict(tin=len(M), bam_nut=sum(r["_btn"] for r in M), nguoi_any=len(any_msg), nguoi_tu_viet=len(self_msg),
                 mau=len(ACT), lat_p50=round(q(lat, .5) / 1000, 1), lat_p90=round(q(lat, .9) / 1000, 1),
                 bam_nut_tuan=bt_week, lat_p90_tuan=lat_week, truoc_buoi=[pre_b, len(pre)], scatter=scatter,
                 gio=[hour_hist.get(i, 0) for i in range(24)])

# ---------------------------------------------------------------- Video: đường bỏ dở
print("=" * 70, "\nVIDEO: % cặp người × video đã xem tới mốc x% của video")
curve = []
for x in range(0, 101, 5):
    hit = 0
    for (h, v), p in P:
        pos = min(x / 100 * dur[v], dur[v] - 0.5)
        hit += covers(p["iv"], pos)
    curve.append([x, r3(hit / n)])
print("  " + " ".join(f"{x}%:{y:.0%}" for x, y in curve))
played = [(k, p) for k, p in P if p["cov"] > 0]
curve_played = []
for x in range(0, 101, 5):
    hit = sum(covers(p["iv"], min(x / 100 * dur[k[1]], dur[k[1]] - 0.5)) for k, p in played)
    curve_played.append([x, r3(hit / len(played))])
print(f"  cặp mở mà KHÔNG phát giây nào: {pct(n - len(played), n)}")
print("  chỉ tính cặp có phát: " + " ".join(f"{x}%:{y:.0%}" for x, y in curve_played))
by_len = collections.defaultdict(lambda: [0, 0])
for (h, v), p in P:
    b = "<5 phút" if dur[v] < 300 else "5–10 phút" if dur[v] < 600 else "≥10 phút"
    by_len[b][0] += p["cov"] >= 0.9; by_len[b][1] += 1
print("  xem hết theo độ dài video:", {k: pct(*v) for k, v in by_len.items()})
by_lesson = {}
for n_ in range(1, 16):
    ps = [p for (h, v), p in P if vday.get(v) == n_]
    if ps: by_lesson[n_] = [sum(p["cov"] >= 0.9 for p in ps), len(ps)]
OUT["video"] = dict(curve=curve, curve_played=curve_played, khong_phat=[n - len(played), n],
                    theo_do_dai=dict(by_len), theo_bai=by_lesson)

# ---------------------------------------------------------------- Sổ hiểu bài theo ngày
print("=" * 70, "\nSỔ HIỂU BÀI theo ngày từ 17/11 (AI20K hoạt động)")
nbd = collections.defaultdict(lambda: [set(), set(), set()])
for r in N08:
    if r["ma_hv"] not in ACT: continue
    d = r["thoi_diem_vn"][:10]
    if r["su_kien"] == "so_hieu_bai_opened": nbd[d][0].add(r["ma_hv"])
    if r["su_kien"] == "so_hieu_bai_reviewed":
        nbd[d][1].add(r["ma_hv"])
        if r["lan_nho_nhan_xet"] and int(r["lan_nho_nhan_xet"]) >= 2: nbd[d][2].add(r["ma_hv"])
nb_daily = [[d, len(a), len(b), len(c)] for d, (a, b, c) in sorted(nbd.items())]
for row in nb_daily: print("  ", row)
rewrite = {r["ma_hv"] for r in N08 if r["ma_hv"] in ACT and r["su_kien"] == "so_hieu_bai_reviewed" and r["lan_nho_nhan_xet"] and int(r["lan_nho_nhan_xet"]) >= 2}
print(f"  phễu (từ 17/11): hoạt động {len(ACT_NB)} → mở sổ {len(nb_open & ACT_NB)} → được nhận xét ≥1 ý {len(nb_write & ACT_NB)} → viết lại sau nhận xét {len(rewrite & ACT_NB)}")
OUT["so"] = dict(theo_ngay=nb_daily, pheu=[len(ACT_NB), len(nb_open & ACT_NB), len(nb_write & ACT_NB), len(rewrite & ACT_NB)])

# ---------------------------------------------------------------- Ba giả thuyết
print("=" * 70, "\nGIẢ THUYẾT")
def comp(people):
    ps = [p for (h, v), p in P if h in people]
    return sum(p["cov"] >= 0.9 for p in ps), len(ps)
watchers = {k[0] for k, _ in P}
g1, g0 = watchers & self_msg, watchers - self_msg
a1, a0 = comp(g1), comp(g0)
print(f"  H1 tỷ lệ xem hết (cặp): người tự viết tin AI {pct(*a1)} ({len(g1)} người) | không tự viết {pct(*a0)} ({len(g0)} người)")
# H2: nhóm hoạt động ở T2: có chuẩn bị trước ≥1 bài trong T2 vs không → core action ở T3
prep_t2 = {h for (h, n_), x in lesson.items() if x["done_before"] and lec_start(h, n_) and week_of(lec_start(h, n_)) == "T2"}
act_t2 = {h for h in ACT if "T2" in anyw[h]}
h2a = [sum("T3" in core[h] for h in act_t2 & prep_t2), len(act_t2 & prep_t2)]
h2b = [sum("T3" in core[h] for h in act_t2 - prep_t2), len(act_t2 - prep_t2)]
print(f"  H2 có core action ở T3: người chuẩn bị trước ≥1 bài ở T2 {pct(*h2a)} | không {pct(*h2b)}")
# H3: từ 17/11, người viết sổ vs không: xem hết video (cặp bắt đầu từ 17/11)
w3 = nb_write & ACT_NB; nw3 = ACT_NB - nb_write
def comp_after(people):
    ps = [p for (h, v), p in P if h in people and p["t0"] >= NB_LAUNCH]
    return sum(p["cov"] >= 0.9 for p in ps), len(ps)
h3a, h3b = comp_after(w3), comp_after(nw3)
print(f"  H3 xem hết (cặp từ 17/11): người viết sổ {pct(*h3a)} ({len(w3)} người) | không viết {pct(*h3b)} ({len(nw3)} người)")
OUT["gia_thuyet"] = dict(H1=[a1, a0, len(g1), len(g0)], H2=[h2a, h2b], H3=[h3a, h3b, len(w3), len(nw3)])

# ---------------------------------------------------------------- KPI tóm tắt cho dashboard
OUT["kpi"] = dict(hoat_dong=[len(ACT), len(acc_ai)], xem_het=[c90, n], chuan_bi_truoc=[nb_, nl],
                  tu_viet=[len(self_msg), len(ACT)], so_viet=[len(nb_write & ACT_NB), len(ACT_NB)],
                  activation=[act72, len(first_open)])
by_w_done = {}
for w, a, b in WEEKS:
    ps = [p for (h, v), p in P if a <= p["t0"] < b]
    by_w_done[w] = [sum(p["cov"] >= 0.9 for p in ps), len(ps)]
OUT["xem_het_tuan"] = by_w_done
print("\nxem hết theo tuần bắt đầu cặp:", {w: pct(*v) for w, v in by_w_done.items()})
act_w = {w: sum(w in anyw[h] for h in ACT) for w, _, _ in WEEKS}
OUT["hoat_dong_tuan"] = act_w
print("người hoạt động theo tuần:", act_w)
prep_w = {}
for w, a, b in WEEKS:
    it = [x for (h, n_), x in lesson.items() if a <= lec_start(h, n_) < b]
    prep_w[w] = [sum(x["done_before"] for x in it), len(it)]
OUT["chuan_bi_tuan"] = prep_w
print("chuẩn bị trước theo tuần LEC:", {w: pct(*v) for w, v in prep_w.items()})
sw_w = {w: [len({r["ma_hv"] for r in M if not r["_btn"] and week_of(r["_t"]) == w}), act_w[w]] for w, _, _ in WEEKS}
OUT["tu_viet_tuan"] = sw_w
print("người tự viết / người hoạt động theo tuần:", {w: pct(*v) for w, v in sw_w.items()})

(HERE / "dashboard_data.json").write_text(json.dumps(OUT, ensure_ascii=False, indent=1, default=list), encoding="utf-8")

# ---------------------------------------------------------------- Kiểm tay: 10 cặp ngẫu nhiên
rnd = random.Random(20261204)
sample = rnd.sample(sorted(k for k, _ in P), 10)
lines = ["# Kiểm tay 10 cặp người × video", "",
         "Lấy ngẫu nhiên 10 cặp (seed `20261204`) trong các cặp của người hoạt động AI20K, video có độ dài, bắt đầu 05/11–30/11.",
         "Mã người học thay bằng số thứ tự (C1–C10) để file không chứa mã. **Đọc dấu vết trước, tự kết luận, rồi mới nhìn dòng 'Luật nói'.**", ""]
for i, (h, v) in enumerate(sample, 1):
    p = pairs[(h, v)]
    lines += [f"## C{i} · video `{v}` · dài {dur[v]:.0f}s", "", "| Thời điểm | Sự kiện | Đoạn đã phát | Lý do ghi | Tua từ → đến |", "|---|---|---|---|---|"]
    for e in p["ev"]:
        if e["su_kien"] == "video_segments_flushed" and not e["cac_doan_da_xem"]: continue
        lines.append(f"| {e['thoi_diem_vn']} | {e['su_kien']} | {e['cac_doan_da_xem']} | {e['ly_do_ghi']} | "
                     + (f"{e['tua_tu_giay']} → {e['tua_den_giay']}" if e["su_kien"] == "video_seeked" else "") + " |")
    lines += ["", f"- **Kết luận tay (bạn điền):** xem hết / không — vì …",
              f"- Luật nói: phủ (gộp trùng) **{p['cov']:.0%}** → {'XEM HẾT' if p['cov'] >= 0.9 else 'không'} · cộng thẳng {p['naive_ratio']:.0%} · có `video_ended`: {'có' if p['ended'] else 'không'}",
              ""]
(HERE / "kiem_tay_10_cap.md").write_text("\n".join(lines), encoding="utf-8")
print("\nĐã ghi dashboard_data.json và kiem_tay_10_cap.md")
