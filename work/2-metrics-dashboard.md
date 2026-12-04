# Chặng 2 · Đo và dựng dashboard

> Mọi số tính bằng [`ch2_metrics.py`](NguyenXuanKhanhLinh-2A202603801/ch2_metrics.py) (Python thư viện chuẩn, chỉ đọc `data/`). Kết quả chạy đầy đủ: [`ch2_output.txt`](NguyenXuanKhanhLinh-2A202603801/ch2_output.txt).
> **Quần thể chính** (nếu không ghi khác): khoá **AI20K** (`AI20K Level 3-4` + `AI20K Level 2`), **05/11–30/11/2026**, đã lọc tài khoản không phải người học (N1), người hoạt động theo N2 = **500 người**.

## Bộ metric (Bước 1)

| # | Metric | Định nghĩa | Tính từ file và cột nào | Output hay outcome | Vì sao chọn |
|---|---|---|---|---|---|
| 1 | **Activation 72 giờ** | % người mở video lần đầu mà xem hết (≥ 90%) ít nhất 1 video trong 72 giờ kể từ lần mở đầu | `04` (`video_opened`, `cac_doan_da_xem`, `thoi_diem_vn`), `03.do_dai_giay` | Outcome (gần) | Lần đầu nhận được nội dung một bài trọn vẹn. Không dùng ngày tạo tài khoản vì 1.083 tài khoản AI20K được tạo cùng ngày 05/11 |
| 2 | **Engagement: số ngày học** | Số ngày có hành vi học (mở/phát video, nhắn AI, dùng sổ) mỗi người hoạt động, 05/11–30/11 | `04`, `05`, `07`, `08` · `thoi_diem_vn` | Output | Đo tần suất theo nhịp (Chặng 1: học dồn quanh buổi). Không dùng số phiên vì phiên bị ghi thiếu (N5) |
| 3 | **Retention theo tuần khoá** | % người bắt đầu core action ở tuần T có core action lại ở tuần T+1, T+2 (6 thành phần ở dưới) | `04`, `05` (bỏ tin bấm nút), `08.so_hieu_bai_reviewed` | Outcome | Người học quay lại vì bài học có ích, không phải vì được nhắc đăng nhập |
| 4 | **North Star: bài được chuẩn bị trước buổi** | % cặp người × bài N (1–15) có ≥ 1 video của bài N xem hết ≥ 90% **trước giờ bắt đầu buổi LEC N** | `04`, `03` (`ngay_hoc`, `do_dai_giay`) + lịch LEC theo nhóm ([`lich_lec_gd1.csv`](NguyenXuanKhanhLinh-2A202603801/lich_lec_gd1.csv), ngoài data) | **Outcome** | Đúng lời hứa của sản phẩm: "học trước buổi lớp" |
| 5 | **Video: tỷ lệ xem hết** | % cặp người × video đã mở có phần đã phát (đoạn trùng tính 1 lần) ≥ 90% độ dài | `04.cac_doan_da_xem`, `03.do_dai_giay` | Outcome (gần) | Metric của tính năng video; luật chốt ở N3 |
| 6 | **Trợ giảng AI: người tự viết** | % người hoạt động gửi ≥ 1 tin **tự gõ** (bỏ tin do nút tự điền) | `05.cau_hoc_vien_viet` (nhận diện câu tự điền theo tiền tố), `ma_hv` | Output | Đo mức chủ động với AI; độ sâu đo ở Chặng 3 (bộ nhãn A) |
| 7 | **Sổ hiểu bài: người viết** | % người hoạt động **từ 17/11** có ≥ 1 ý được Snoop nhận xét | `07`, `08.so_hieu_bai_reviewed` | Output (gần outcome) | Viết lại ý chính bằng lời mình là dấu vết gần nhất với "hiểu". Mẫu số từ ngày ra mắt (N4) |
| 8 | **Chỉ số canh chừng: tin bấm nút + độ trễ AI** | % tin AI do nút tự điền; độ trễ trả lời p90 | `05.cau_hoc_vien_viet`, `05.do_tre_ms` | Output (canh chừng) | Nếu đội được thưởng theo "số tin AI", cách nhanh nhất là đẩy nút bấm sẵn; số tin tăng mà người học không chủ động hơn. AI chậm thì người học bỏ hỏi |

**Activation:** sự kiện bắt đầu = **lần đầu `video_opened`** từ 05/11 · sự kiện activation = **một video đạt ≥ 90% phần đã phát** (gộp đoạn trùng) · khung thời gian = **72 giờ** (Chặng 1: một bài được học dồn trong 1–2 ngày quanh buổi LEC; 72 giờ bao được cả bài trước và bài kế tiếp).

**Retention (6 thành phần):**
1. **Ai:** người hoạt động khoá AI20K (N1 + N2), đã có core action ít nhất một lần.
2. **Mốc bắt đầu:** tuần khoá có core action **đầu tiên** của người đó (không dùng ngày tạo tài khoản).
3. **Hành vi tính là quay lại:** core action trong tuần: xem hết ≥ 1 video (≥ 90%), **hoặc** tự viết ≥ 1 tin cho AI (không tính bấm nút), **hoặc** được Snoop nhận xét ≥ 1 ý trong sổ. Chỉ mở video hay đăng nhập thì **không** tính.
4. **Nhịp:** **tuần khoá học** (T1 05–08/11, T2 09–15/11, T3 16–22/11, T4 23–29/11; 23–24/11 nghỉ lễ). Chặng 1 cho thấy học theo buổi; tuần gom 5–6 buổi nên ổn định hơn từng buổi.
5. **Kỳ đo:** tuần +1 và tuần +2 sau tuần bắt đầu.
6. **Mẫu số:** số người có core action đầu tiên trong tuần bắt đầu đó (nhóm T2: 138 người).

**North Star:** % cặp người × bài được xem hết trước buổi LEC (6,5%) · **Chỉ báo sớm:** % lần đầu mở bài N diễn ra trước buổi LEC N (bài 5–15: 30%, xem Chặng 1); nhích được con số này thì North Star mới lên · **Chỉ số canh chừng:** % tin bấm nút và độ trễ AI p90 (4,7 giây).
- **% tin bấm nút = 33,1%** (526/1.587 tin của khoá AI20K, 05/11–30/11, nhận diện theo tiền tố nút). Tính thêm tin chép nguyên câu gợi ý trên slide (luật 10, Chặng 3) thì được **41,4%** (657/1.587), gần với 42,7% `bam_nut` trên mẫu 300 tin.
- Số **25,7%** ở bảng lọc tài khoản bên dưới là quần thể khác: mọi tài khoản thật, **cả kỳ** 16/09–30/11, có cả khoá `K4`. Cả 526 tin bấm nút đều thuộc khoá AI20K; 462 tin còn lại (2.049 − 1.587) đều của khoá `K4` (`3A`, `3B`), dùng bản app cũ, không có tin bấm nút nào. Mẫu số lớn hơn thì tỷ lệ thấp hơn: 526/2.049 = 25,7%. Hai số không mâu thuẫn nhau; dashboard dùng 33,1% vì cùng quần thể với các thẻ khác.

## Ba giả thuyết
1. **H1.** Người học tự viết hỏi AI thì xem hết video nhiều hơn, vì người đã chủ động hỏi là người đang thật sự học bài chứ không mở cho có.
2. **H2.** Người học chuẩn bị trước buổi (xem hết ≥ 1 bài trước buổi LEC) ở tuần T2 thì quay lại học ở tuần T3 nhiều hơn, vì họ thấy học trước giúp theo kịp lớp.
3. **H3.** Sau khi Sổ hiểu bài ra mắt, người viết sổ xem hết video nhiều hơn người không viết, vì tự viết lại ý chính buộc họ xem kỹ hơn.

Kết quả kiểm ở mục [Ba insight](#ba-insight).

## Lọc tài khoản (Bước 2)

Lọc **3 nhóm, 79 tài khoản**, dựa vào cột `01.nhom_lop` cộng hành vi:

| Nhóm | Tài khoản | Bằng chứng (cột / hành vi) | Quyết định |
|---|---:|---|---|
| `dev` | 5 | Tên nhóm là đội phát triển. 3 người có dấu vết nhưng gửi **134 tin** (người dùng nhiều nhất toàn bộ data là một tài khoản `dev` với 81 tin) và 1.278 dòng video, nhiều tin thử hệ thống: "tôi tên là gì" (T00502), "hi" lặp lại (T00001, T00479, T00590). Có cả dùng thử Sổ hiểu bài (12 lần mở sổ) | Bỏ |
| `labcoach-k3` | 21 | Tên nhóm là coach; khoá `L2-L3`; **không có dấu vết nào**. Không ảnh hưởng tử số nhưng làm phình mẫu số nếu chia cho tổng tài khoản | Bỏ |
| `(không ghi)` | 53 | Không thuộc lớp nào; 47/53 tài khoản tạo **15/09**, không trùng hai ngày nhập danh sách lớp (10/09, 05/11). Hành vi giống kiểm thử: hỏi slide do ai làm (T00515, T00523), gửi lặp "mcp là gì" 3 lần trong vài tin (T00528, T00530, T00531), có mở sổ hiểu bài | Bỏ (xem ngã rẽ N1) |

**Tài khoản có sẵn nhưng chưa từng dùng:** 579/1.083 tài khoản AI20K (**53,5%**) không có dấu vết nào từ 05/11. Riêng `AI20K Level 2` chỉ **15/362** tài khoản có hành vi học (4,1%), so với 485/721 (67,3%) ở `AI20K Level 3-4`. `2A` có 0 dấu vết, `2B` có 9 dòng. Vì vậy **không chia cho tổng tài khoản**; mọi tỷ lệ chia cho người hoạt động (N2).

**Số chính đổi bao nhiêu khi lọc** (toàn bộ data, cả kỳ):

| | Không lọc | Chỉ bỏ `dev`, `labcoach-k3` | **Bỏ cả 3 nhóm (chọn)** |
|---|---:|---:|---:|
| Tài khoản | 2.115 | 2.089 | **2.036** |
| Người hoạt động (dấu vết học) | 673 | 670 | **661** |
| Tin chat | 2.213 | 2.079 | **2.049** (−7,4%) |
| % tin do nút sinh | 24,4% | 25,3% | **25,7%** |
| Xem hết (cặp người × video) | 40,6% | 41,1% | **41,2%** |
| % người hoạt động tự viết ≥ 1 tin | 40,0% | 39,9% | **39,5%** |

Ba nhóm bị lọc không thuộc khoá AI20K, nên quần thể chính (500 người AI20K) không đổi; lọc chủ yếu tác động tới số tin chat (−164 tin) và danh sách "người dùng nhiều nhất" (tài khoản `dev` đứng đầu nếu không lọc). Trong khoá AI20K, người nhắn nhiều nhất (72 tin, 2.221 dòng video) **giữ lại**: thuộc nhóm lớp thật; chưa đủ cơ sở để coi là tài khoản thử, sẽ đọc kỹ ở Chặng 4.

## Năm ngã rẽ (Bước 3)

| # | Ngã rẽ | Phương án chọn | Số | Phương án bỏ | Số | Vì sao chọn |
|---|---|---|---|---|---|---|
| N1 | Lọc tài khoản | Bỏ `dev`, `labcoach-k3` **và** `(không ghi)` | 2.036 tài khoản · 2.049 tin · 39,5% người hoạt động tự viết | Chỉ bỏ `dev`, `labcoach-k3`, giữ `(không ghi)` | 2.089 tài khoản · 2.079 tin · 39,9% | `(không ghi)` không có lớp, tạo ngày lạ (15/09), hành vi thử hệ thống. Giữ thì lẫn 30 tin kiểm thử vào phân tích chat ở Chặng 3 |
| N2 | Ai là người hoạt động, khoảng nào | Khoá **AI20K**, **05/11–30/11**, có **hành vi học** (04 mở/phát video, 05 nhắn AI, 07/08 sổ) | **500/1.083 = 46,2%** · tự viết AI 32,4% | (a) AI20K, cùng khoảng, dấu vết **bất kỳ** (thêm 02 đăng nhập, 06 lời AI hiện ra) · (b) mọi tài khoản thật, **cả kỳ 10/09–30/11**, dấu vết bất kỳ | (a) 504/1.083 = 46,5% · (b) 674/2.036 = 33,1%, tự viết AI 38,7% | Câu hỏi của sếp là về sản phẩm **hiện tại**; khoá `K4` (`3A`/`3B`) dùng bản cũ (kênh `session_question`), lịch khác, và các file bắt đầu ghi lệch nhau (02 phiên chỉ có từ 06/10, 04 từ 06/10, 05 từ 16/09) nên gộp cả kỳ là tử số và mẫu số khác khoảng. Đăng nhập hay "lời AI hiện ra" không phải hành vi học (4 người chỉ có loại này). Người chỉ có chat mà không có phiên: 0 người ở AI20K, vẫn tính là hoạt động |
| N3 | Thế nào là xem hết (và một lượt xem là gì) | Đơn vị **cặp người × video**; xem hết = phần **đã phát**, **đoạn trùng tính 1 lần**, ≥ **90%** `do_dai_giay` | **2.007/4.594 = 43,7%** | (a) có sự kiện `video_ended` · (b) cộng thẳng các đoạn ≥ 90% · (c) đơn vị = mỗi lần mở: `video_ended`/`video_opened` | (a) 1.912/4.594 = 41,6% · (b) 2.058/4.594 = 44,8%, **930 cặp tổng > 100%** · (c) 2.139/9.032 = **23,7%** | (a) `video_ended` sinh ra cả khi tua tới cuối: **37 cặp** có `ended` mà phủ < 50%; ngược lại 152 cặp xem ≥ 90% nhưng dừng trước giây cuối. (b) đoạn xem lại bị đếm hai lần. (c) mở lại để xem tiếp bị tính là "bỏ dở", nên phạt người học kỹ. Ngưỡng ít nhạy: 80% → 44,9%, 95% → 42,1%. Bỏ 6 video không có độ dài. Tốc độ phát > 1 rất hiếm (18 lần ghi) |
| N4 | Ai dùng Sổ hiểu bài, mẫu số | **Viết ≥ 1 ý** (được Snoop nhận xét) / người hoạt động **từ 17/11** | **25/305 = 8,2%** | Mở tab sổ / toàn bộ tài khoản AI20K · (khác: mở / hoạt động từ 17/11; viết / toàn bộ tài khoản) | **113/1.083 = 10,4%** · (37,0% · 2,3%) | Mở tab không cần viết gì (giá trị nằm ở việc tự diễn đạt). Mẫu số toàn bộ tài khoản phạt tính năng mới vì tính cả người đã nghỉ trước khi sổ ra mắt và 53% tài khoản chưa từng dùng |
| N5 | Thế nào là quay lại | Đếm **số ngày có hành vi học**; quay lại = **≥ 2 ngày** | **351/500 = 70,2%** | Đếm **số phiên** (`02 session_started`); quay lại = ≥ 2 phiên | **305/500 = 61,0%** | **71 người** chỉ có ≤ 1 phiên nhưng học ≥ 2 ngày (để tab mở nhiều ngày, phiên không được ghi lại); 25 người có ≥ 2 phiên trong cùng 1 ngày (mở lại tab) nên bị tính là "quay lại" dù không. Ngày học sát với nhịp buổi hơn |

## Kiểm tay 10 cặp người × video (Bước 4)

10 cặp lấy ngẫu nhiên (seed `20261204`) trong 4.594 cặp của quần thể chính; dấu vết từng cặp (không có mã người học) ở [`kiem_tay_10_cap.md`](NguyenXuanKhanhLinh-2A202603801/kiem_tay_10_cap.md).

Hai người kiểm riêng từng cặp; kết luận của từng người ghi ngay dưới mỗi cặp trong file đó.

| | Khớp |
|---|---|
| Người 1 (Linh) với luật | **10/10** |
| Người 2 (Thu) với luật | **9/10**, lệch C8 |
| Người 1 với Người 2 | **9/10**, lệch C8 |

Lệch duy nhất: **C8**. Người 1 kết luận xem hết (khớp luật); Người 2 kết luận không\* (lệch luật). **Kết luận chốt của nhóm: xem hết** (theo Người 1, khớp luật). Lý do: kể cả loại hẳn đoạn `hidden`, phần có bằng chứng phát khi tab hiển thị vẫn là 93,2%, trên ngưỡng 90% mà nhóm dùng ở mọi chỗ khác. Đòi 100% chỉ riêng cho ca này là đổi ngưỡng giữa chừng.
- **C8, video 195s:** 0–124.2s phát bình thường; 124.2–154.8s ghi `hidden` (30,6s); 154.8–195.1s phát tới cuối, có `video_ended`; lần mở lại phát 106.3–141.5s, bù được một phần đoạn `hidden`. Loại phần `hidden` thì phần có bằng chứng phát khi tab hiển thị phủ (141.5 + 40.3)/195 = **93,2%**; còn 141.5–154.8s (13,3s) chưa có bằng chứng.
- **Vì sao hai người lệch:** Người 1 áp ngưỡng 90% như luật, nên 93,2% vẫn là xem hết. Người 2 dùng tiêu chí nghiêm hơn (dưới đây), nên 13,3s thiếu bằng chứng đủ để kết luận không.
- \* Kết luận của Người 2 theo tiêu chí nghiêm: phải có bằng chứng phát **toàn bộ** nội dung khi tab không bị ẩn.
- **Ý nghĩa với luật N3:** luật không sai về phép tính: gộp các đoạn phát và ra độ phủ 100% là chính xác. Vấn đề ở cách diễn giải: video **đã phát hết** không đồng nghĩa người học **đã nhìn thấy** hết. Phần gộp đoạn trùng vẫn cần giữ: C5 cộng thẳng ra 204%, C10 ra 272%, gộp trùng thì đều là 100%. 3/10 cặp chỉ có `video_opened` mà không có đoạn phát nào (C3, C4, C9). **Nhóm giữ luật hiện tại.** Ngoài lý do ngưỡng ở trên, `ly_do_ghi = hidden` là lý do của **lần gửi** (trình phát gửi các đoạn vừa phát lúc người học chuyển tab), nên đoạn đi kèm nhiều khả năng đã phát **trước** khi tab bị ẩn; loại các đoạn này có thể bỏ nhầm phần người học đã xem. Giới hạn ghi nhận: luật đo "đã phát", không đo "đã nhìn".

## Đối chiếu với AI (Bước 4)

**Công cụ:** Gemini (Google), cùng các file data (không có `02_app_sessions.csv`). Câu trả lời dán nguyên văn bên dưới. Chỉ bỏ ký tự "≥" bị lặp khi copy công thức, và các nhãn trích nguồn `data-dictionary.md`.

### Câu hỏi 1: "Bao nhiêu % người học xem hết video?"

**Câu trả lời của AI:**

> Tùy theo cách định nghĩa mẫu số (người có mở video hay toàn bộ tài khoản) và tiêu chí xem hết (chạm giây cuối video_ended hay tổng thời lượng thực xem), tỷ lệ người học xem hết ít nhất 1 video nằm trong khoảng 33,5% – 36,0% (tính trên 594 người có mở video) hoặc 9,4% – 10,1% (tính trên 2.115 tài khoản).
>
> **1. Theo cấp độ người học (xem hết ít nhất 1 video)**
>
> | Tiêu chí "xem hết video" | Số người học | % trên người có mở video (n = 594) | % trên tổng tài khoản (n = 2.115) |
> |---|---|---|---|
> | Có sự kiện video_ended | 214 | 36,03% | 10,12% |
> | Thực xem ≥ 80% độ dài video | 211 | 35,52% | 9,98% |
> | Thực xem ≥ 90% độ dài video | 199 | 33,50% | 9,41% |
> | Thực xem ≥ 95% độ dài video | 194 | 32,66% | 9,17% |
> | Thực xem 100% độ dài video | 187 | 31,48% | 8,84% |
>
> Nếu siết chặt thành xem hết tất cả video họ đã mở, chỉ có 5 / 594 người (0,84%) đạt theo video_ended và 3 / 594 người (0,51%) đạt ngưỡng thực xem ≥ 90%.
>
> **2. Theo cấp độ lượt xem (cặp người học – video)**
>
> Tổng cộng có 5.063 cặp (ma_hv, video) trong 04_video_events.csv, trong đó 5.030 cặp có thông tin do_dai_giay từ 03_videos.csv (33 cặp thuộc 6 video bị trống độ dài).
>
> | Tiêu chí hoàn thành lượt xem | Số cặp | Tỷ lệ |
> |---|---|---|
> | Có video_ended (trên 5.063 cặp) | 2.001 | 39,52% |
> | Thực xem ≥ 80% (trên 5.030 cặp) | 2.105 | 41,85% |
> | Thực xem ≥ 90% (trên 5.030 cặp) | 2.040 | 40,56% |
> | Thực xem ≥ 95% (trên 5.030 cặp) | 1.961 | 38,99% |
>
> **3. Lưu ý khi chọn con số báo cáo**
>
> Nên dùng mẫu số 594 thay vì 2.115: Phần lớn tài khoản trong 01_learners.csv được tạo hàng loạt theo danh sách lớp (không phản ánh người thực dùng), đồng thời 04_video_events.csv mới bắt đầu ghi dữ liệu từ ngày 06/10/2026.
>
> Chênh lệch giữa video_ended và thời lượng thực xem: Thời lượng thực xem được tính bằng cách gộp các đoạn không trùng lặp trong cac_doan_da_xem rồi chia cho do_dai_giay. Đối chiếu 2 cách đo trên 5.030 cặp có độ dài cho thấy:
>
> Trong 2.001 cặp có video_ended, trung vị thực xem là 100% (trung bình 96,6%), nhưng vẫn có 103 cặp (5,15%) thực xem dưới 80% (72 cặp dưới 50% — nhiều khả năng do tua thẳng tới cuối).
>
> Ngược lại, trong 3.029 cặp không có video_ended, có 154 cặp (5,08%) đã thực xem từ 90% trở lên (tắt sớm vài giây cuối).
>
> Nếu bạn muốn đào sâu thêm theo từng nhóm lớp (nhom_lop), khóa (khoa), hoặc tìm xem những video nào có tỷ lệ bỏ dở cao nhất, bạn cứ cho biết để mình chạy tiếp.

**Số của chúng tôi:** **43,7%** cặp người × video đã mở (2.007/4.594), luật N3. Theo người: **36,6%** người hoạt động xem hết ≥ 1 video (183/500). Nếu đếm theo lần mở: 23,7%.

**Khác ở đâu, vì sao:**
- **Cùng luật, khác quần thể.** Gemini cũng gộp đoạn trùng, dùng ngưỡng 90% và bỏ 6 video không có độ dài. Số theo cặp của Gemini (2.040/5.030 = 40,6%) **trùng đúng** cột "Không lọc" của bảng lọc tài khoản ở trên. Chênh lệch với 43,7% của nhóm đến hoàn toàn từ việc chọn ai:
  - Gemini **không lọc** tài khoản không phải người học. Trong 594 người mở video có 10 người thuộc `dev` và `(không ghi)`.
  - Gemini **gộp khoá cũ `K4`**: 85 người thuộc `3A`/`3B`, dùng bản app cũ và học theo lịch khác.
  - Gemini lấy **cả kỳ** từ 06/10; nhóm chỉ lấy khoá AI20K, 05/11–30/11.
- **Con số chính khác đơn vị.** Câu mở đầu của Gemini (33,5–36,0%) tính **theo người** (xem hết ≥ 1 video). Số tương ứng của nhóm là 36,6% (183/500), không phải 43,7%.
- **Gemini làm tốt:** gộp đoạn trùng; tự bắt được bẫy `video_ended` (72 cặp có `ended` mà phủ < 50%, nhiều khả năng do tua; nhóm đếm được 37 cặp như vậy trong quần thể AI20K); đưa nhiều ngưỡng; khuyên không chia cho 2.115 tài khoản.
- **Gemini bỏ sót:** không hỏi ai là người học thật; không nêu phương án "mỗi lần mở là một lượt xem" (23,7%); đưa một khoảng số thay vì chọn một số và nói vì sao.

**Bên nào đúng hơn, theo tiêu chí nào:** phép tính của hai bên đều đúng. Số của nhóm sát câu hỏi của sếp hơn, theo tiêu chí **cùng quần thể người học thật, dùng sản phẩm hiện tại**. Số của Gemini lẫn tài khoản đội phát triển và khoá cũ.

### Câu hỏi 2: "Bao nhiêu % người học dùng trợ giảng AI?"

**Câu trả lời của AI:**

> Tùy vào mẫu số sử dụng, tỷ lệ người học dùng tính năng trợ giảng AI (gửi ít nhất 1 tin trong 05_tutor_chat.csv) là 35,2% nếu xét cùng khung thời gian trên nhóm có mở video (từ 06/10/2026), hoặc 14,1% nếu tính trên toàn bộ tài khoản đã tạo.
>
> **1. Tỷ lệ theo từng mẫu số**
>
> Do 05_tutor_chat.csv ghi dữ liệu từ 16/09/2026 còn 04_video_events.csv mới ghi từ 06/10/2026, có 78 người chỉ xuất hiện trong file chat trước ngày 06/10 (và 1 người sau 06/10 không có log mở video).
>
> | Cách chọn mẫu số | Số người dùng AI | Mẫu số | Tỷ lệ |
> |---|---|---|---|
> | Người có mở video — cùng khung thời gian từ 06/10 | 209 | 594 | 35,19% |
> | Người có mở video — chat bất kỳ lúc nào (16/09–30/11) | 220 | 594 | 37,04% |
> | Người có hoạt động (mở video hoặc chat AI) | 299 | 673 | 44,43% |
> | Toàn bộ tài khoản (01_learners.csv) | 299 | 2.115 | 14,14% |
>
> (Lưu ý: File 02_app_sessions.csv chưa có trong bộ dữ liệu tải lên nên chưa tính được tỷ lệ trên tổng số người đã từng đăng nhập app.)
>
> **2. Phân tách theo mức độ và cách dùng**
>
> Nếu chỉ đếm "có ít nhất 1 tin", kết quả sẽ gộp cả người bấm thử nút tự điền của app lẫn người thực sự đặt câu hỏi. Dưới đây là chi tiết khi tách nhỏ:
>
> Tự gõ tin nhắn vs. chỉ bấm nút tự điền: Trong 2.213 tin nhắn, có 539 tin (24,36%) là hai câu app tự điền sẵn ("giải thích giúp mình đoạn này trong bài giảng: …" — 434 tin; "Vì sao mình chọn sai câu này?" — 105 tin).
>
> Có 30 / 299 người (10,03%) chỉ bấm nút tự điền mà chưa từng tự gõ.
>
> Nếu chỉ tính người tự gõ ít nhất 1 tin: 269 / 2.115 tài khoản (12,72%), hoặc 179 / 594 người xem video từ 06/10 (30,13%).
>
> Trợ giảng Snoop vs. Bạn học AI: Trong 299 người dùng, 293 người tương tác với Trợ giảng Snoop (34,85% nhóm xem video từ 06/10), còn 69 người tương tác với 4 bạn học AI (Ducky, Naveen, Cụt, Dino — 6,73% nhóm xem video từ 06/10); chỉ có 6 người tương tác với bạn học AI mà chưa hỏi Snoop.
>
> Độ sâu sử dụng (trên 299 người có chat): Trung vị là 3 tin/người (trung bình 7,4 tin, cao nhất 81 tin).
>
> Chỉ gửi đúng 1 tin: 81 người (27,09%).
>
> Gửi ≥ 2 tin: 218 người (72,91%) — tương đương 25,76% nhóm xem video từ 06/10 (153/594).
>
> Gửi ≥ 5 tin: 128 người (42,81%) — tương đương 16,33% nhóm xem video từ 06/10 (97/594).
>
> Để báo cáo gọn và công bằng nhất giữa hai file hiện có, con số 35,2% (209/594) là mốc so sánh sạch nhất về mặt thời gian — và đạt 30,1% (179/594) nếu chỉ tính người thực sự tự gõ câu hỏi. Bạn có muốn kiểm tra thêm xem nhóm dùng trợ giảng AI có tỷ lệ xem hết video cao hơn nhóm không dùng không?

**Số của chúng tôi:** **31,0%** người hoạt động AI20K **tự viết** ≥ 1 tin (155/500), không tính tin bấm nút và tin chép nguyên câu gợi ý trên slide (luật 10, Chặng 3). Nếu chỉ bỏ tin có tiền tố nút: 32,4% (162/500). Tính cả tin bấm nút: 38,4% (192/500). Chia cho toàn bộ tài khoản AI20K: 17,7% (192/1.083).

**Khác ở đâu, vì sao:**
- **Con số Gemini khuyên báo cáo (35,2%) tính cả tin bấm nút.** Đây đúng là cái bẫy đề cảnh báo: bấm nút không phải người học chủ động dùng AI. Gemini có tách tin bấm nút (539 tin = 24,4%, trùng cột "Không lọc" của nhóm), và có đưa số chỉ tính tin tự gõ (30,1%), nhưng vẫn chọn con số gộp làm số chính.
- **Không lọc tài khoản.** 164 tin đến từ `dev` và `(không ghi)`. "Cao nhất 81 tin" mà Gemini báo là của một tài khoản `dev`, không phải người học.
- **Gộp khoá cũ `K4`.** Trong 79 người có chat mà không mở video (Gemini nhắc tới 78 + 1), 76 người thuộc `3A`/`3B`, tức khoá cũ.
- **Chỉ nhận diện tin bấm nút bằng tiền tố.** Như vậy bỏ sót 131 tin chép nguyên câu gợi ý trên slide. Nhóm cũng mắc lỗi này ở Chặng 2 và chỉ phát hiện khi gắn nhãn ở Chặng 3.
- **Mẫu số "người có mở video"** bỏ ngoài những người chỉ dùng AI mà không mở video. Ở khoá AI20K chỉ có 1 người như vậy, nên khác biệt này không đáng kể.
- **Gemini làm tốt:** đưa nhiều mẫu số và nói rõ từng cái; tự cảnh báo chuyện lệch ngày bắt đầu ghi giữa các file; tách Snoop với bạn học AI.

**Bên nào đúng hơn, theo tiêu chí nào:** số của nhóm (31,0%), theo tiêu chí **người học thật, khoá hiện tại, tự chủ động gửi tin**. Đây là ý của câu hỏi "dùng trợ giảng AI" khi sếp muốn biết AI có đáng đầu tư không.

**Nhận xét chung:** Gemini không chỉ đưa một con số: nó thấy nhiều ngã rẽ về mẫu số và tiêu chí. Nhưng nó chọn số chính theo tiêu chí "sạch về thời gian" chứ không theo **ý nghĩa** của câu hỏi, và không tự đặt câu hỏi "ai là người học thật". Đó là phần luật nhóm phải tự quyết.

## Dashboard (Bước 5)

**Ảnh dashboard:** [`dashboard/dashboard.png`](dashboard/dashboard.png) · **Nguồn:** [`dashboard/dashboard.html`](dashboard/dashboard.html) (một trang HTML tự chứa, chỉ có số đã tổng hợp; dựng bằng [`build_dashboard.py`](NguyenXuanKhanhLinh-2A202603801/build_dashboard.py))

### A. Tổng quan (tối đa 6 thẻ)

| Thẻ | Con số | Định nghĩa | Mẫu số | Output hay outcome |
|---|---|---|---|---|
| Bài được chuẩn bị trước buổi (North Star) | **6,5%** (T2 9,8% · T3 11,5% · T4 7,8%) | ≥ 1 video của bài N xem hết ≥ 90% trước giờ bắt đầu buổi LEC N | 1.882 cặp người × bài (1–15) có mở video | Outcome |
| Xem hết video | **43,7%** (T2 39,3% · T3 58,2% · T4 37,8%) | Phần đã phát, gộp đoạn trùng, ≥ 90% | 4.594 cặp người × video đã mở | Outcome (gần) |
| Activation 72 giờ | **25,1%** (bất kỳ lúc nào: 36,7%) | Xem hết ≥ 1 video trong 72 giờ từ lần mở video đầu | 499 người có mở video | Outcome |
| Quay lại học tuần sau | **44,2%** (tuần +2: 21,0%) | Có core action ở T3 | 138 người có core action đầu tiên ở T2 | Outcome |
| Tự viết hỏi AI | **31,0%** (155/500; nếu chỉ bỏ tin có tiền tố nút: 32,4%. Tin hỏi sâu hoặc nêu ý riêng: 15,7% mẫu 300 tin) | ≥ 1 tin tự gõ. **Không** tính tin do nút tự điền và tin chép nguyên câu gợi ý trên slide (131 tin, luật 10 bộ nhãn A, cập nhật sau Chặng 3). Tin cộc lốc **vẫn tính** vì không tách tự động được (5,3% số tin trong mẫu) | 500 người hoạt động | Output |
| Viết ≥ 1 ý trong sổ | **8,2%** (mở sổ: 37,0%) | ≥ 1 ý được Snoop nhận xét | 305 người hoạt động từ 17/11 | Output |

### B. Theo tính năng
- **Video:** **38,9%** cặp người × video được mở mà **không phát giây nào**. Đây là chỗ rơi lớn nhất. Trong các cặp có phát, đường giữ chân giảm đều và 68% xem tới cuối video. Video 5–10 phút xem hết 23,7%, video < 5 phút 50,0%.
- **Trợ giảng AI:** biểu đồ chấm (ngày học × giây trong video, 1.281 tin) cho thấy **91%** tin rơi vào **bài 1–9** (riêng bài 1: 408 tin), từ bài 10 trở đi gần như vắng. Tin rải khắp chiều dài video, không dồn ở một đoạn (34% gửi trong 2 phút đầu). Tin bấm nút chiếm hơn nửa ở bài 5, 7, 8 (52–57%). Chỉ **19,7%** tin tự viết được gửi trước buổi LEC của bài đó. Tin tự viết nhiều nhất lúc 9–10h, đúng giờ vào lớp, và 22–23h. Độ trễ AI median 2,4 giây, p90 4,7 giây.
- **Sổ hiểu bài:** từ 17/11, mỗi ngày 4–11 người mở sổ, nhưng chỉ 0–4 người viết; riêng **27/11** (buổi LEC 15) có 45 người mở, 9 người viết. Phễu: 305 người hoạt động → 113 mở sổ → 25 được nhận xét → 15 viết lại sau nhận xét. Chỉ nhóm `AI20K Level 3-4` có dùng.

### C. Phân nhóm người dùng (điền ở Chặng 4)
Ba nhóm theo số đếm hành vi (định nghĩa và bảng đầy đủ ở [`4-segments.md`](4-segments.md)):
- **Ghé qua:** 241 người (48,2%), xem hết 11,7% cặp người × video.
- **Học đều:** 200 người (40,0%), xem hết 51,9%; 76,6% tin AI của nhóm là bấm nút.
- **Học chủ động:** 59 người (11,8%), xem hết 53,2%; 40,7% người chuẩn bị trước ít nhất 1 bài, so với 24,5% ở nhóm Học đều.

### Ba insight

| # | Điều thấy (có số) | Vì sao có thể như vậy | Nên làm gì hoặc kiểm gì tiếp |
|---|---|---|---|
| 1 | **Preclass đang được dùng để xem lại nhiều hơn để học trước.** Chỉ **6,5%** cặp người × bài được xem hết **trước** buổi LEC, trong khi 28,2% được xem hết vào lúc nào đó. Với bài 5–15, chỉ 30% lần đầu mở bài là trước buổi, 46% là sau buổi (Chặng 1) | Gần như ngày nào cũng có buổi LEC nên không còn thời gian học trước; video có thể được mở ngay trên lớp; app không nhắc trước buổi | Thử nhắc học bài N vào tối hôm trước buổi N; đo lại North Star theo tuần. Hỏi đội sản phẩm: bài N có được mở khoá trước buổi N không (nếu không, North Star bị chặn bởi thiết kế chứ không phải người học) |
| 2 | **Video mất người ở trước nút phát, không phải giữa video.** **38,9%** cặp người × video được mở mà không phát giây nào; ai đã phát thì **68%** xem tới cuối. Video 5–10 phút xem hết 23,7% so với 50,0% của video < 5 phút | Người học mở để lướt danh sách hay xem trước tiêu đề; hoặc `video_opened` được ghi khi trang tải chứ không phải khi người học thật sự vào xem | Kiểm tracking: `video_opened` ghi lúc nào. Thêm sự kiện "bấm phát". Thử tách video > 5 phút thành hai phần |
| 3 | **Người tự viết hỏi AI xem hết video nhiều hơn, nhưng khác biệt nằm ở chỗ *có* tự viết hay không, không ở *số* tin (kiểm H1).** Người tự viết xem hết **54,6%** cặp người × video, người không tự viết **31,5%**. So người cùng mức số ngày học, khoảng cách hẹp lại mà vẫn còn: 3–5 ngày học **42,4%** so với **25,8%**; ≥ 6 ngày **66,3%** so với **53,1%**. Trong người học ≥ 3 ngày: 0 tin 41,2%, 1–4 tin 60,9%, ≥ 5 tin 59,5% ([`ch2_h1_phan_tang.py`](NguyenXuanKhanhLinh-2A202603801/ch2_h1_phan_tang.py)) | Một phần khoảng cách đến từ **độ đều đặn**: người tự viết có median **4** ngày học, người không tự viết **2** ngày, nên so thẳng hai nhóm là phóng đại. Phần còn lại có thể vì người đã hỏi AI là người đang thật sự học bài, hoặc vì hỏi AI giúp gỡ vướng để xem tiếp; data không tách được hai khả năng này. Vẫn là tương quan, chưa phải nhân quả | Đừng dùng "số tin AI" làm KPI: tin bấm nút tăng từ 6,0% (T1) lên 49,8% (T3), trong khi tỷ lệ người tự viết chỉ nhích từ 17,6% lên 26,3% số người hoạt động mỗi tuần. Muốn biết AI có **gây ra** học trọn hơn không thì cần thử nghiệm A/B |

**Giả thuyết ở Bước 1 được kiểm:**
- **H1 đúng một phần** (insight 3). So thẳng thì khoảng cách là 23 điểm (54,6% so với 31,5%). So người cùng mức số ngày học thì còn 13–17 điểm, và không tăng theo số tin tự viết (1–4 tin 60,9%, ≥ 5 tin 59,5%). Điều này khớp với Chặng 4: nhóm Học đều và nhóm Học chủ động xem hết gần bằng nhau (51,9% so với 53,2%). Vẫn chỉ là tương quan.
- **H2 đúng, nhưng chỉ là tương quan.** Người chuẩn bị trước ≥ 1 bài ở T2 có core action ở T3 **53,1%** (n = 49), người không chuẩn bị **20,6%** (n = 344). Nhóm chuẩn bị trước nhỏ (49 người), và người chuẩn bị trước có thể vốn đã là người học đều hơn.
- **H3 sai, hoặc chưa đủ data.** Người viết sổ xem hết **48,9%** cặp video, người không viết **47,4%**: không thấy khác biệt. Nhưng chỉ có 25 người viết, và sổ mới ra 2 tuần. Đo lại khi có ≥ 100 người viết sổ.
