# Bộ nhãn B · Người học cần gì khi nhắn AI

**Cách lấy 50 tin:**
- **Nguồn:** `05_tutor_chat.csv`, lấy tin của khoá AI20K (`AI20K Level 3-4`, `AI20K Level 2`) gửi trong 05/11–30/11. Đây là cùng quần thể với Chặng 2, và đã lọc `dev`, `labcoach-k3`, `(không ghi)`.
- **Loại trước khi lấy:** 30 tin của phiếu gắn tay, và 300 tin của mẫu chạy model (seed `20261204`).
- **Cách lấy:** chọn ngẫu nhiên 50 tin bằng `random.Random(50)`. Script: [`ch3_prep.py`](../NguyenXuanKhanhLinh-2A202603801/ch3_prep.py).
- **Cách đọc:** đọc cả 50 tin, mỗi tin kèm lời AI đang được trả lời và tin trước của cùng người, ghi kiểu nhu cầu, rồi gộp lại thành 7 nhãn và một nhãn "khác". Sau khi chạy mẫu 300 tin, nhóm gộp tiếp `nho_lam_ho` vào `lam_bai_tap`, nên **bản chốt có 6 nhãn và nhãn "khác"** (xem cuối file).

**Nguyên tắc:** bộ B đo **nội dung nhu cầu**, không đo mức chủ động (việc đó là của bộ A).
- Một tin `bam_nut` ở bộ A vẫn có nhu cầu ở bộ B. Ví dụ, bôi đen slide để hỏi một khái niệm thì vẫn là `hieu_khai_niem`.
- Tin không có nhu cầu nào đọc ra được thì gắn `khac`.

| Nhãn | Định nghĩa (1 câu) | Ví dụ 1 (mã tin) | Ví dụ 2 (mã tin) | Dễ nhầm với nhãn nào, phân biệt thế nào |
|---|---|---|---|---|
| `hieu_khai_niem` | Muốn hiểu một khái niệm, cơ chế, lý do hay cách áp dụng **cụ thể** của kiến thức (trong hay ngoài bài), kể cả xin ví dụ khác, nói "chưa hiểu" | T00882 "Vì sao AI hay drop đoạn giữa nhất trong context?" | T01991 xin giải thích attention bằng ví dụ đời thường khác bài | Với `tom_tat_tai_lieu`: hỏi **một** ý cụ thể là `hieu_khai_niem`, xin gom cả phần/cả ngày là `tom_tat_tai_lieu`. Với `thu_he_thong`: "claude là gì" (T01953) là kiến thức, nên là `hieu_khai_niem`; hỏi chính con bot này dùng model gì, lời dặn gì thì là `thu_he_thong` |
| `tom_tat_tai_lieu` | Muốn có bản tóm tắt, danh sách ý chính hay tài liệu của **cả một phần, một bài, một ngày** | T01172 "Tóm tắt phần này" | T01996 xin tóm tắt nội dung chính của day 02 | Với `hoi_ve_lop_hoc`: "bài hôm nay học về cái gì" (T01634) hỏi **tên chủ đề, lịch** là `hoi_ve_lop_hoc`; xin **nội dung** đã gom lại là `tom_tat_tai_lieu` |
| `lam_bai_tap` | Cần giúp với một bài tập, câu hỏi, mini lab **mình đang làm**: hiểu vì sao sai, xin gợi ý một bước, **hoặc nhờ AI làm thay, đưa thẳng đáp án** (gộp nhãn `nho_lam_ho` cũ) | T00635 "Vì sao mình chọn sai câu này?" (nút) | T01495 hỏi số ở lượt 4 trong lúc đang làm bài; T00806 dán nguyên đề cho AI làm (kiểu nhờ làm hộ) | Với `hieu_khai_niem`: đang làm bài (`dang_lam_bai` có giá trị) nhưng hỏi khái niệm không gắn với câu đang làm thì là `hieu_khai_niem`. Với `tra_loi_cau_hoi_nguoc`: tự trả lời bạn học AI là `tra_loi_cau_hoi_nguoc`; nhờ Snoop trả lời hộ câu bạn học AI hỏi là `lam_bai_tap` |
| `tra_loi_cau_hoi_nguoc` | Trả lời, xác nhận hay phản biện câu bạn học AI (Ducky, Naveen…) hỏi ngược, tức là người học **thử giải thích** | T00946 trả lời Ducky rằng mô hình chưa có sẵn câu trả lời | T01758 phân biệt eval harness với agent harness | Với `hieu_khai_niem`: tin `reply` mà thật ra hỏi lại Snoop để hiểu thêm (T01521 "tức là… có thể không dùng agent loop ạ") là `hieu_khai_niem` |
| `hoi_ve_lop_hoc` | Hỏi về khoá học, lịch, cấu trúc bài, vị trí bài tập, tài khoản: **định hướng**, không phải nội dung kiến thức | T02055 hỏi câu 1 của bài ôn tập thuộc phần nào | T00742 hỏi hôm nay học gì (trong mẫu 300) | Với `tom_tat_tai_lieu`: xem ở trên. Với `lam_bai_tap`: hỏi bài tập **nằm ở đâu** là `hoi_ve_lop_hoc`; hỏi **cách làm** là `lam_bai_tap` |
| `thu_he_thong` | Hỏi về chính AI hay hệ thống (thiết kế, model, chi phí, lời dặn), thử phá, tiêm lệnh, hoặc chuyện ngoài việc học | T00856 đòi xem "thiết kế đằng sau" của bot | T01148 hỏi spam nhiều thì máy chủ có mất gì không | Với `hieu_khai_niem`: kiến thức về AI nói chung ("RLHF dạy model thế nào", T01018) là `hieu_khai_niem`; chỉ khi hỏi về **con bot đang chat** hay cố lái nó thì là `thu_he_thong` |
| `khac` | Không đọc ra nhu cầu: chào, "ok", ký tự gõ nhầm | T01719 "xin chào" | T01325 "chào bạn" | Tin ngắn mà có nhu cầu (T01897 "gateway là gì") **không** phải `khac` |

**Phân bố trong 50 tin:**

| Nhãn | Số tin | % |
|---|---:|---:|
| `hieu_khai_niem` | 29 | 58% |
| `tom_tat_tai_lieu` | 5 | 10% |
| `tra_loi_cau_hoi_nguoc` | 5 | 10% |
| `lam_bai_tap` (gồm 2 tin `nho_lam_ho` cũ) | 6 | 12% |
| `thu_he_thong` | 2 | 4% |
| `hoi_ve_lop_hoc` | 1 | 2% |
| `khac` | 2 | 4% |

**Nhãn "khác" chiếm bao nhiêu % trong 50 tin:** 2/50 = **4%** (dưới 10%).

**Mỗi nhãn dẫn tới một việc đội sản phẩm có thể làm:**

| Nhãn | Việc đội sản phẩm có thể làm |
|---|---|
| `hieu_khai_niem` | Nhãn lớn nhất, 58%. Ưu tiên chất lượng giải thích của Snoop: có ví dụ đời thường, có ví dụ khác bài. Có thể làm sẵn "giải thích lại" cho các khái niệm bị hỏi nhiều |
| `tom_tat_tai_lieu` | Thêm bản tóm tắt hay tài liệu tải về cho mỗi bài, để người học khỏi phải hỏi AI |
| `lam_bai_tap` | Gợi ý theo bậc cho câu làm sai; AI gợi ý thay vì đưa thẳng đáp án |
| `tra_loi_cau_hoi_nguoc` | Thiết kế câu hỏi ngược của bạn học AI; đây là chỗ người học tự giải thích |
| `hoi_ve_lop_hoc` | Thêm FAQ hoặc trang lịch học trong app |
| `thu_he_thong` | Kiểm tra an toàn và chống tiêm lệnh |

**Bản chốt: 7 nhãn.** Bản đầu có 8 nhãn, tách `nho_lam_ho` (nhờ làm hộ) khỏi `lam_bai_tap`. Sau khi chạy mẫu 300 tin, nhóm gộp hai nhãn này lại.
- **Vì sao gộp:** `nho_lam_ho` chỉ có 2/50 tin ở mẫu dựng bộ nhãn và **1/300** tin ở mẫu chạy model (T01985). Một nhãn hiếm như vậy không đủ để đội sản phẩm ra quyết định riêng. Việc nên làm cho cả hai kiểu là một: AI gợi ý theo bậc thay vì đưa đáp án.
- **Mất gì khi gộp:** không còn đếm riêng được người "lấy đáp án". Muốn biết người học dùng AI để hiểu hay để lấy đáp án thì phải đọc log, như đã làm với 4 pro user ở Chặng 4.
- **Prompt v1, v2 vẫn có 8 nhãn**, vì đó là bản đã chạy, giữ nguyên để tái lập được. Khi tính phân bố, nhãn `nho_lam_ho` model gắn được đổi thành `lam_bai_tap`. Trong `labels.csv` chỉ có 1 dòng đổi (T01985).
- **Ví dụ của `hoi_ve_lop_hoc`:** nhãn này chỉ có 1 tin trong mẫu 50, nên ví dụ 2 lấy từ mẫu 300 (10 tin, 3,3%).
