# Chặng 1 · Hiểu sản phẩm

> Bản làm của Nguyễn Xuân Khánh Linh (2A202603801). Số liệu tính bằng [`ch1_rhythm.py`](NguyenXuanKhanhLinh-2A202603801/ch1_rhythm.py), **chưa lọc tài khoản test/UAT** (lọc ở Chặng 2, N1), nên chỉ dùng để thấy hình dạng nhịp, không dùng làm KPI.

## Bản đồ dấu vết (Bước 1)

| Bước bạn làm | File và sự kiện | Cột quan trọng | Dấu vết này nói được gì, không nói được gì |
|---|---|---|---|
| Đăng nhập, vào **Lớp học AI** | `02` · `logged_in`, `session_started`, `view_opened` (`man_hinh = classroom`) | `thoi_diem_vn`, `thiet_bi`, `man_hinh` | **Nói được:** vào app lúc nào, máy gì, mở màn nào. **Không nói được:** ở lại bao lâu (không có sự kiện đóng màn; `logged_out` rất hiếm). **Có thể nói sai:** file 02 ghi từ 25/09 nhưng `logged_in`/`session_started` chỉ có từ **06/10**; trước đó chỉ có `view_opened`. Đếm "phiên" trên cả file sẽ thiếu 25/09–05/10 |
| Mở video, xem ≥ 3 phút | `04` · `video_opened`, `video_segments_flushed`, `video_seeked`, `video_ended` | `mo_tu_giay`, `cac_doan_da_xem`, `ly_do_ghi`, `so_lan_chuyen_tab`, `toc_do_phat`, `tua_den_giay` | **Nói được:** đoạn nào đã **phát**, có dừng, chuyển tab, tua không. **Không nói được:** có **nhìn** màn hình không. **Có thể nói sai:** (1) `video_ended` sinh ra cả khi tua thẳng tới cuối (có 5.954 lượt tua), nên "ended" ≠ xem hết; (2) tua lại xem tiếp thì một đoạn bị ghi nhiều lần, cộng thẳng ra > 100%; (3) video vẫn phát khi tab chạy nền |
| Trả lời câu hỏi bật lên giữa video | **Không có dấu vết trực tiếp.** Chỉ có `04 · video_seeked` với `tua_qua_cau_hoi = 1` khi tua **vượt** câu hỏi (27 lượt), và `05 · dang_lam_bai` nếu hỏi AI lúc đang làm | `tua_qua_cau_hoi`, `dang_lam_bai`, `lan_hoi_thu_ve_cung_cau` | **Không nói được:** người học trả lời gì, đúng hay sai. Đây là dấu vết gần nhất với "hiểu bài" nhưng log **không ghi** → một sự kiện còn thiếu |
| Hỏi trợ giảng **Snoop** | `05` · `kenh = video_question`, `kieu = question` | `cau_hoc_vien_viet`, `cau_ai_tra_loi`, `agent_tra_loi`, `vi_tri_trong_video_giay`, `do_tre_ms` | **Nói được:** hỏi gì, ở giây nào của bài, AI trả lời gì, mất bao lâu. **Không nói được:** người học có hiểu sau câu trả lời không. **Có thể nói sai:** hỏi Snoop nhưng 82/1.977 tin `video_question` (4%) lại do bạn học AI khác trả lời (Cụt 29, Ducky 21, Naveen 19, Dino 13) |
| Bạn học AI lên tiếng, mình trả lời | `06` (lời AI hiện ra) → `05` · `kenh = video_discussion_reply`, `kieu = reply` | `06.agent`, `06.loi_ai_ma`; `05.dang_tra_loi_loi_ai_ma`, `loi_ai_dang_duoc_tra_loi` | **Nói được:** lời nào hiện ra, người học có trả lời không, trả lời lời nào (nối qua `loi_ai_ma`, chỉ từ 23/09). **Có thể nói sai:** `06` ghi "đã hiện", không phải "đã đọc"; xem lại đoạn đó thì lời hiện lại và bị đếm thêm |
| Bôi đen câu trên slide rồi bấm hỏi | `05` · `kieu = question` (giống hệt câu tự gõ) | `cau_hoc_vien_viet` bắt đầu bằng "giải thích giúp mình đoạn này…" | **Có thể nói sai mạnh nhất:** không có cột nào đánh dấu "do nút sinh". **539/2.213 tin (24%)** là câu tự điền (bôi đen slide hoặc "Vì sao mình chọn sai câu này?"), đều mang `kieu = question`. Đếm "người tự hỏi AI" mà không tách thì phóng đại mức chủ động |
| Mở **Sổ hiểu bài**, viết một ý, nhờ Snoop nhận xét | `08` · `so_hieu_bai_opened`, `so_hieu_bai_reviewed`, `so_hieu_bai_closed`; `07` (bản viết) | `08.so_y_da_viet`, `lan_nho_nhan_xet`, `so_giay`; `07.hoc_vien_viet`, `snoop_nhan_xet`, `so_lan_nho_nhan_xet` | **Nói được:** đã mở, đã viết ý nào, nhờ nhận xét mấy lần. **Không nói được:** các bản nháp trước đó (07 chỉ giữ **bản cuối**), nên không thấy người học sửa thế nào sau nhận xét. **Có thể nói sai:** `so_giay` lúc đóng sổ tính cả lúc để tab không làm gì |

**Câu hỏi Snoop và câu trả lời** (ảnh chụp): ![](./NguyenXuanKhanhLinh-2A202603801/img/snoop-1.png)

Câu trả lời đó có giúp bạn hiểu không, vì sao: **hiểu một phần.**
- **Được:** Snoop nối đúng với ví dụ về attention vừa có trong bài, trả lời ngắn gọn, và nêu được ý chính là biểu diễn của một chữ đổi theo ngữ cảnh.
- **Chưa trúng chỗ thắc mắc:** hai câu có **cùng các chữ**, chỉ khác **thứ tự**. Vì vậy câu "chữ xung quanh khác" chưa giải thích được vì sao model phân biệt được hai câu. Phần quyết định là thông tin vị trí (positional encoding), nhưng Snoop không nhắc tới.
- **Dấu vết trong log:** chỉ ghi câu hỏi và câu trả lời (file 05). Log không ghi mình có hiểu hay không, và cũng không ghi mình có hỏi tiếp không vì chưa hiểu.

## Core Action Card (Bước 2)

**Core job của người học:** hiểu đủ nội dung của ngày học N **trước** buổi lớp N, để vào lớp theo kịp và làm được bài/thảo luận.

| | Core action (ai · làm gì · với cái gì · thế nào là xong) | Core value event | Vì sao không phải chỉ là thao tác |
|---|---|---|---|
| **Cả Preclass** | Người học · học bài của ngày học N · bằng video + một tương tác chủ động (tự hỏi/trả lời AI hoặc viết sổ) · **xong** khi đã phát đủ phần video của ngày N (ngưỡng chốt ở N3) **và** có ít nhất một lần tự diễn đạt hay tự hỏi về bài đó, trước ngày cao điểm của bài | Người học **tự giải thích lại được** một ý chính của bài N (gần nhất trong log: bản viết sổ được Snoop nhận xét, hoặc tin `neu_y_rieng`/`hoi_sau` ở Chặng 3) | "Mở app", "mở video" là output: 193/599 người có hoạt động chỉ xuất hiện **1 ngày**. Có mặt không có nghĩa là đã hiểu |
| **Xem video** | Người học · xem · video của ngày học N · **xong** khi phần video **đã phát** (đoạn trùng tính một lần, chia `do_dai_giay`) ≥ ngưỡng, không tính phần tua qua | Đã nghe hết nội dung cốt lõi của bài | `video_opened` không cần xem giây nào; `video_ended` sinh ra cả khi tua tới cuối |
| **Trợ giảng AI** | Người học · **tự viết** câu hỏi hoặc câu trả lời về nội dung bài · với Snoop/bạn học AI · **xong** khi câu hỏi được trả lời và người học đi tiếp (hỏi sâu hơn, nêu ý riêng, hoặc không phải hỏi lại cùng câu) | Một vướng mắc được gỡ: người học nối tiếp bằng `hoi_sau`/`neu_y_rieng`, hoặc `lan_hoi_thu_ve_cung_cau` không tăng | "Gửi tin cho AI" gồm 24% tin do nút tự điền và các tin cộc lốc; hỏi rất nhiều có khi vì AI trả lời chưa trúng (chỉ số canh chừng) |
| **Sổ hiểu bài** | Người học · viết lại ≥ 1 ý chính bằng lời mình · trong Sổ hiểu bài · **xong** khi đã nhờ Snoop nhận xét (`so_hieu_bai_reviewed`) | Bản tự viết được Snoop xác nhận đúng ý chính (phần "đã đúng" trong `snoop_nhan_xet`), hoặc viết lại sau nhận xét (`lan_nho_nhan_xet ≥ 2`) | Mở tab sổ (`so_hieu_bai_opened`) không cần viết gì; `so_giay` lớn có thể chỉ là để tab mở |

## Kết luận nhịp (Bước 3)

> Với người học Preclass, core action **học bài của ngày học N** thường xảy ra **dồn quanh buổi LEC N** (gần như mỗi ngày làm việc có một buổi, nên một bài mới), và phần lớn là **trong hoặc sau buổi** (bài 5–15: chỉ 30% lần bắt đầu học là trước buổi, 46% là sau buổi), vì người học học theo lịch khoá chứ không theo thói quen hằng ngày. Vì vậy nhịp đo hợp là **theo buổi học (ngày học N ↔ LEC N)**, tách "học trước buổi" và "xem lại sau buổi", không phải **DAU hay số phiên mỗi ngày**.

**Quan sát từ `04_video_events.csv` và `02_app_sessions.csv`:**

1. **Mỗi ngày học có một ngày lịch cao điểm riêng, nối đuôi nhau.** Từ 09/11: ngày học 3 cao điểm 11/11 (T4), ngày 5 → 12/11 (T5), ngày 6 → 13/11 (T6), ngày 7 → 14/11 (T7), ngày 8 → 16/11 (T2), ngày 9 → 17/11 (T3), ngày 10 → 18/11 (T4), ngày 11 → 19/11 (T5). Gộp ngày học 1–15: **46%** lượt mở video của một bài rơi vào ngày cao điểm ±1 ngày (ngày học 8: 79%). Nội dung được xem theo **lịch bài**, không rải đều.
2. **Người học vào theo đợt, không đều đặn.** Trong 599 tài khoản có hoạt động từ 06/10 (file 02 + 04, chưa lọc): median **2 ngày hoạt động**; trong một tuần có hoạt động, median chỉ **1 ngày**; nhưng 55% khoảng cách giữa hai ngày hoạt động liền nhau là đúng 1 ngày, tức là vào dồn mấy ngày liền rồi nghỉ. DAU sẽ chấm nhóm này là "kém", trong khi họ có thể học đủ bài.
3. **Theo thứ và giờ:** thứ Hai đông nhất (2.240 lượt mở video, gấp 2,5 lần Chủ nhật: 906). Theo giờ có ba đỉnh: **9h** (1.565 lượt, 16%), **14h** và **22–23h**. 9h và 14h là giờ bắt đầu buổi học trong thời khoá biểu, nên một phần lớn lượt xem diễn ra **ngay trong hoặc sát giờ lớp**.

4. **Đối chiếu với thời khoá biểu thật (giai đoạn 1, 05–28/11).** Nguồn: TKB AI20K, chỉ lấy lịch buổi **LEC** theo **nhóm** (`L3A`, `L3B`, `L2A`, `L2B`), không dùng thông tin học viên; lưu ở [`lich_lec_gd1.csv`](NguyenXuanKhanhLinh-2A202603801/lich_lec_gd1.csv). Đây là nguồn **ngoài data Preclass**.
   - **Ngày học N trên Preclass khớp với buổi LEC N:** ngày cao điểm của bài 5–11, 13, 15 trùng đúng ngày LEC N của nhóm Level 3. Bài 1–4 thì lệch (cao điểm 09–11/11, sau LEC 1–4 từ 05–11/11): tuần đầu người học vào Preclass muộn rồi học bù.
   - Lịch "lớp sáng từ 9h, lớp chiều từ 14h" là của **giai đoạn 2 (từ 30/11)**, nằm ngoài khoảng data. Ở giai đoạn 1, giờ LEC của mỗi nhóm đổi theo ngày (9h, 14h, 16h, 16h30), và Level 3 tách `L3A`/`L3B` lệch giờ nhau.
   - **Lần đầu một người mở bài N, so với buổi LEC N của nhóm mình** (bài 1–15, nhóm `AI20K Level 3-4` và `AI20K Level 2`, 1.882 cặp người × bài):

     | | Trước, từ hôm trước trở về | Trước, cùng ngày | Trong buổi / không rõ | Sau buổi | n |
     |---|---:|---:|---:|---:|---:|
     | Bài 1–4 (tuần đầu) | 6% | 3% | 15% | **76%** | 1.026 |
     | Bài 5–15 | 16% | 14% | 23% | **46%** | 856 |
     | Gộp | 10% | 8% | 19% | **63%** | 1.882 |

     Tính trên **mọi lượt mở** (không chỉ lần đầu), 76% diễn ra sau buổi LEC.
   - **Ý nghĩa cho câu hỏi của sếp:** Preclass định vị là "học **trước** buổi lớp", nhưng kể cả khi bỏ tuần đầu, chỉ **30%** lần bắt đầu học một bài là trước buổi LEC; **46%** là sau buổi (trong đó phần lớn từ 1 ngày trở lên). Thực tế người học đang dùng Preclass nhiều để **xem lại, học bù** hơn là chuẩn bị trước. Chặng 2 cần một metric tách "học trước buổi" khỏi "xem lại sau buổi".
   - **Giới hạn:** (a) Preclass gộp `L3A` và `L3B` thành một nhóm `AI20K Level 3-4`, nên "trước" tính theo buổi **sớm hơn** của hai nhóm và "sau" theo buổi **muộn hơn**; phần giữa xếp vào "trong buổi / không rõ"; (b) giả định ngày học N = LEC N, cần hỏi đội sản phẩm; (c) nhóm Level 2 chỉ có 26 cặp, quá ít để kết luận riêng; (d) nhóm `3A`/`3B` (khoá `K4`) và `2A`/`2B` (khoá `L2-L3`) là khoá trước: tài khoản tạo 10/09, hoạt động chủ yếu 16/09 – tháng 10, chỉ còn 48 dòng log từ 05/11; TKB giai đoạn 1 là của khoá AI20K hiện tại nên không áp được cho họ. `2A`/`2B` trùng tên nhưng **không phải** `L2A`/`L2B` trong TKB. **Tracking còn thiếu:** lịch buổi lớp gắn với từng ngày học, và mỗi tài khoản thuộc lớp `A` hay `B`.
5. **Có hai khoá chạy lệch nhau:** nhóm `3A`/`3B` bắt đầu xem từ 06/10 (median 14/10, nội dung ngày học 4, 26, 27); nhóm `AI20K Level 3-4` bắt đầu từ 05/11 (median 10/11, ngày học 1–15). Nhịp phải tính theo **ngày học của từng khoá**, không gộp theo ngày lịch.
6. Ngày học 1 có đuôi dài (cao điểm chỉ chiếm 29%, có thêm đỉnh 27/11): nhiều người vào muộn hoặc xem lại bài đầu. Cần cẩn thận khi đọc "bài 1 được xem nhiều nhất".

**Ghi chú phương pháp:** gộp ngày hoạt động của 02 và 04 chỉ từ 06/10, là ngày cả hai file cùng có ghi, để tránh lệch nguồn. Nhóm `dev` (5) và `labcoach-k3` (21) chưa bị loại; Chặng 2 sẽ lọc rồi tính lại.
