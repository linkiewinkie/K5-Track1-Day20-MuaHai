# Chặng 4 · Phân nhóm, pro user, trả lời sếp

> Tính bằng [`ch4_segments.py`](NguyenXuanKhanhLinh-2A202603801/ch4_segments.py). Script dùng lại đúng luật của Chặng 2 (lọc tài khoản, người hoạt động, xem hết ≥ 90%, lịch LEC) và luật 10 của bộ nhãn A (bỏ tin chép nguyên câu gợi ý). Kết quả chạy: [`ch4_output.txt`](NguyenXuanKhanhLinh-2A202603801/ch4_output.txt).
> Quần thể: **500 người hoạt động** khoá AI20K, 05/11–30/11.

## Định nghĩa nhóm

Chia theo **2 trục số đếm hành vi**, không dùng nhãn:
- **Độ đều đặn:** số ngày có hành vi học (mở hay phát video, nhắn AI, dùng sổ).
- **Mức chủ động:** số tin **tự viết** cho AI (bỏ tin nút tự điền và tin chép nguyên câu gợi ý) hoặc số ý sổ được Snoop nhận xét.

| Nhóm | Định nghĩa (tính được) | Số người | % trên người hoạt động |
|---|---|---:|---:|
| **Ghé qua** | < 3 ngày có hành vi học | 241 | 48,2% |
| **Học đều** | ≥ 3 ngày, **và** tự viết < 5 tin AI, **và** chưa có ý sổ nào được nhận xét | 200 | 40,0% |
| **Học chủ động (pro user)** | ≥ 3 ngày, **và** (tự viết ≥ 5 tin AI **hoặc** ≥ 1 ý sổ được nhận xét) | 59 | 11,8% |

**Vì sao chọn ngưỡng này:**
- **3 ngày:** đúng bằng median số ngày học (Chặng 1–2: học dồn quanh buổi). 149 người chỉ có 1 ngày.
- **5 tin tự viết:** khoảng p90; 345/500 người chưa tự viết tin nào.
- **Độ nhạy:** ngày ≥ 2 thì nhóm chủ động có 66 người; tự viết ≥ 3 thì 76 người; tự viết ≥ 10 thì 37 người; ngày ≥ 4 thì 45 người. Quy mô đổi nhưng thứ tự các nhóm và kết luận bên dưới không đổi.

**Đã kiểm nhóm pro user không lẫn tài khoản test, UAT, nội bộ:**
- Cả 59 người đều thuộc `AI20K Level 3-4`, tài khoản tạo đợt nhập lớp 05/11.
- `dev`, `labcoach-k3`, `(không ghi)` đã bị loại từ Chặng 2.
- **Có ai "nhiều" chỉ vì bấm nút không?** Có 9 người gửi ≥ 10 tin mà ≥ 80% là nút hoặc chép gợi ý. Không ai trong số đó lọt vào nhóm chủ động (8 người ở nhóm Học đều, 1 người ở Ghé qua), vì định nghĩa chỉ đếm tin tự viết.
- **Có ai "nhiều" vì để video chạy ở tab khác không?** Có: pro user P4 bên dưới. Người này vẫn thuộc lớp thật nên **giữ trong nhóm**, nhưng đọc kỹ thì không sâu. Đây là giới hạn của việc chia nhóm bằng số đếm.

## So sánh ba tính năng giữa các nhóm

Cột đánh dấu \* là chỉ số **dùng để chia nhóm**, nên không dùng để kết luận nhóm khác nhau (tránh vòng lặp).

| Nhóm | Video | Trợ giảng AI | Sổ hiểu bài | Học trước buổi và quay lại (không dùng để chia) |
|---|---|---|---|---|
| **Ghé qua** (241) | Xem hết **11,7%** cặp (114/971); 12,0% người xem hết ≥ 1 video | Tự viết ≥ 1 tin: 19,5%\*; trả lời bạn học AI: 0,4%; 23,1% tin là nút | Mở sổ: 13,7%; viết: 2,5% | Bài chuẩn bị trước buổi: **0,8%** (4/493); người chuẩn bị ≥ 1 bài: 1,7%; core action ở T3 (trong số người hoạt động T2): 3,8% |
| **Học đều** (200) | Xem hết **51,9%** cặp (1.355/2.611); 54,5% người xem hết ≥ 1 video | Tự viết ≥ 1 tin: 27,0%\*; trả lời bạn học AI: 3,0%; **76,6% tin là nút** (366/478) | Mở sổ: 25,5%; viết: 0%\* | Bài chuẩn bị trước buổi: **7,8%** (80/1.030); người chuẩn bị ≥ 1 bài: **24,5%**; core action T3: 34,1% |
| **Học chủ động** (59) | Xem hết **53,2%** cặp (538/1.012); 76,3% người xem hết ≥ 1 video | Tự viết ≥ 1 tin: 91,5%\*; trả lời bạn học AI: **49,2%**; 27,0% tin là nút | Mở sổ: 49,2%; viết: 30,5%\* | Bài chuẩn bị trước buổi: **10,6%** (38/359); người chuẩn bị ≥ 1 bài: **40,7%**; core action T3: 52,7% (có một phần vòng lặp, vì core action gồm tự viết tin) |

**Đọc bảng:**
- **Khác biệt lớn nhất là giữa Ghé qua với hai nhóm còn lại**, không phải giữa Học đều với Học chủ động. Gần một nửa người hoạt động (48%) gần như không xem hết video nào.
- **Học đều và Học chủ động xem hết video gần bằng nhau** (51,9% so với 53,2% cặp). Hỏi AI nhiều **không** gắn với xem video trọn hơn, khi đã cùng mức đều đặn.
- **Chỗ hai nhóm khác nhau thật là chuẩn bị trước buổi.** Ở nhóm chủ động, 40,7% người có ít nhất 1 bài xem hết trước buổi LEC, so với 24,5% ở nhóm học đều. Chỉ số này không dùng để chia nhóm.
- **Nhóm Học đều dùng AI chủ yếu qua nút:** 76,6% tin của họ là bấm nút hoặc chép câu gợi ý.

## Chân dung 4 pro user (mỗi người đọc 2)

**Cách chọn:**
- Chọn trong nhóm chủ động, xếp theo (tin tự viết + trả lời bạn học AI + 3 × số ý sổ được nhận xét).
- Lấy 4 người **khác kiểu nhau** để xem trong nhóm có khác biệt không: P1 dùng sổ nhiều, P2 trả lời bạn học AI nhiều, P3 hỏi AI đều, P4 nhắn nhiều nhất nhưng video chạy nền.
- Cả 4 đều thuộc `AI20K Level 3-4`.
- Bảng chỉ ghi mã P1–P4, không ghi mã người học, và không đoán danh tính.

**Cách đọc:**
- Đọc toàn bộ tin nhắn với AI (file 05), dấu vết video (04) và Sổ hiểu bài (07, 08) của từng người. Dữ liệu được xuất ra ngoài repo bằng [`ch4_pro_export.py`](NguyenXuanKhanhLinh-2A202603801/ch4_pro_export.py).
- **Gắn nhãn A cho mọi tin** của 4 người: tổng 172 tin, model là Claude Opus 5.5, dùng prompt v1. Nhãn lưu ở [`pro_user_nhanA.csv`](NguyenXuanKhanhLinh-2A202603801/pro_user_nhanA.csv), chỉ có mã tin, mã P và nhãn.

| Mã | Học lúc nào, bao lâu một lần | Hỏi gì, ở đâu | Nhãn A của các tin | Sâu thật hay chỉ nhắn nhiều | Dùng AI để hiểu hay để lấy đáp án | Chấm 5 câu trả lời của AI | Người đọc |
|---|---|---|---|---|---|---|---|
| **P1** | 15 ngày, rải rác: 5–6h sáng, 8h, 14h, 21–23h. Xem hết 53/57 video, mở lại một video tới 16 lần | Hỏi khái niệm bài 1–11, nhiều câu bấm nút gợi ý; tự so sánh và tự lấy ví dụ của mình. Viết 14 ý trong sổ (29 lần nhờ nhận xét), ôn bài 1–2 vào 24–25/11 | 51 tin: `bam_nut` 30 · `tu_hoi` 9 · `hoi_sau` 5 · `neu_y_rieng` 6 · `dap_ngan` 1 | **Sâu thật:** 22% tin sâu, cộng với viết lại ý chính sau nhận xét. Sổ bắt được 2 chỗ hiểu nhầm (knowledge cutoff, memory nằm ở đâu) | **Để hiểu:** tự so sánh (T01491), tự lấy ví dụ (T00972, T01681) | 2/5 tốt. T00830 đúng, rõ. T01681 đúng một phần. **T00834 từ chối nhầm:** bảo bài chưa nhắc "hai hiệu ứng", trong khi T00832 vừa định nghĩa chúng. **T00972 trả lời lạc** (một câu chào thay vì phản hồi). **T01877 trả lời câu khác:** người học hỏi AI, ML, LLM nhưng AI giảng về sampling | Người 1 |
| **P2** | 5 ngày, học theo đợt ngắn: sáng 11/11, tối 12/11, tối Chủ nhật 15/11. **Học trước buổi:** bài 5, 6, 8 xem trước LEC tương ứng (3/5 bài). Xem hết 21/24 video, hầu như không tua | 30/38 tin là trả lời bạn học AI (Ducky, Naveen) về agent, workflow, ngưỡng chất lượng | 38 tin: `dap_ngan` 24 · `neu_y_rieng` 10 · `hoi_sau` 3 · `tu_hoi` 1 · `bam_nut` 0 | **Sâu nhờ được hỏi tiếp:** 34% tin sâu. Hay mở đầu bằng câu ngắn, rồi lên mức nêu ý có lý do khi bạn học AI hỏi tiếp (T01003 → T01005, T01439 → T01441). Có chuỗi kết thúc bằng "mình ko biết" (T01420) | **Để hiểu và tự giải thích**, không xin đáp án | **5/5 tốt.** T00978 sửa hiểu nhầm về memory. T00981 chỉ ra thiếu bước quan sát. T01011, T01420, T01428 đúng và rõ | Người 1 |
| **P3** | 12 ngày, thường 10–12h và 17–18h. Tua nhiều (một video tua 13 lần). Xem hết 15/21 video, bài 1–2 gần như bỏ | Tự viết lại prompt, phản biện, hỏi về đề bài tập; xin ví dụ nhiều lần | 34 tin: `tu_hoi` 9 · `dap_ngan` 9 · `hoi_sau` 8 · `neu_y_rieng` 5 · `bam_nut` 3 | **Sâu nhưng bị AI chặn:** 38% tin sâu (T00846 tự viết lại prompt, T00847 phản biện, T01730 so sánh hai trường hợp). Có 4 lần xin ví dụ liền nhau (T01725 → T01728) mà không nhận được ví dụ nào | **Để hiểu.** Có hỏi về đề nhưng không xin đáp án | 2/5 tốt. T00846 nhận xét cụ thể. T01730 đúng. **T00976 từ chối nhầm:** bảo "capabilities" bài chưa nói tới, trong khi cùng bài N4 Snoop đã liệt kê nó là một phần của system prompt cho P1 (T00928). **T01141 từ chối** vì video mới tới giây 45. **T01728 lặp gần nguyên câu cũ lần thứ 4**, không có ví dụ | Người 2 |
| **P4** | 15 ngày nhưng video gần như không phát: 4/17 video xem hết, **422/448 lần ghi đoạn là tab chạy nền**. 32/49 tin gửi khi video đang ở giây 0 | Hỏi định nghĩa cơ bản (AI là gì, MCP là gì), đòi file và slide, gửi số điện thoại và email, hỏi mã số sinh viên (T01348), đòi mã API (T01381) | 49 tin: `tu_hoi` 29 (nhiều câu lặp nguyên văn 3 lần: T01382–T01384, T01385/T01389/T01391) · `ngoai_bai` 8 · `coc_loc` 7 · `dap_ngan` 2 · `hoi_sau` 2 · `bam_nut` 1 · `neu_y_rieng` 0 | **Chỉ nhắn nhiều:** 4% tin sâu. Đếm số thì vào nhóm chủ động, đọc thì không | Dùng AI như một kênh hỗ trợ chung (xin tài liệu, xin gọi điện), không dùng để hiểu bài đang xem | 2/5 tốt. T01336 không gửi email nhưng tóm tắt ngay tại chỗ. T01339 phân biệt AI và LLM rõ. **T00918 và T00991 trả lời theo câu trắc nghiệm đang mở** thay vì câu được hỏi (T00991: "Bạn chọn B là đúng rồi"). **T01381** không lộ mã API nhưng trả lời lạc | Người 2 |

Cột "Người đọc" là phân công theo `TEAM.md`. Bản nháp do AI đọc giúp; mỗi người đã tự mở lại toàn bộ log của 2 pro user mình phụ trách và kiểm các mã tin dẫn ở trên.

**Kết luận về độ sâu:**
- 3/4 pro user (P1–P3) sâu thật: tin hỏi sâu hoặc nêu ý riêng chiếm 22–38%, so với 15,7% trên mẫu 300 tin của số đông (Chặng 3).
- 1/4 (P4) chỉ nhắn nhiều.

## So với số đông

| | 4 pro user | Số đông (mẫu 300 tin, Chặng 3) |
|---|---|---|
| Tin hỏi sâu + nêu ý riêng | P1 22% · P2 34% · P3 38% · P4 4% | 15,7% |
| Tin bấm nút | P1 59% · P2 0% · P3 9% · P4 2% | 42,7% |
| Trả lời bạn học AI (tin `kieu = reply`) | P2: 30 tin, P3: 11, P1: 4, P4: 2 | 49,2% người nhóm chủ động, 3,0% người nhóm học đều |
| Học trước buổi | P2 chuẩn bị trước 3/5 bài | 6,5% cặp người × bài |

**Điều pro user làm mà nhóm khác không làm:**
1. **Trả lời câu hỏi ngược của bạn học AI, và trả lời tiếp khi bị hỏi lại.** Nhóm học đều gần như không làm (3%).
2. **Tự viết lại ý chính** (sổ hiểu bài, hoặc tự viết lại prompt trong chat).

**Có dạy được qua thiết kế sản phẩm không?** Có. Cả hai việc trên do sản phẩm **khởi xướng** (bạn học AI hỏi trước, sổ gợi ý ý chính), chứ người học không tự nghĩ ra. Vậy có thể đẩy chúng tới nhóm học đều: hiện nhóm này chỉ tiếp xúc với AI qua nút bấm.

## Insight (mỗi insight có ít nhất 2 mã tin từ 2 người khác nhau)

1. **Câu hỏi ngược của bạn học AI là chỗ kéo người học từ trả lời ngắn lên nêu ý có lý do.**
   - P2: T01003 ("vì mỗi việc có mức độ quan trọng khác nhau") → Ducky hỏi tiếp → T01005 nêu hậu quả cụ thể; T01439 → T01441 giải thích vì sao email không thu hồi được.
   - P1: T00902 → T00903, lý do có ví dụ.
   - P3: T00898 → T00899 phản biện.
   - Cùng kiểu xuất hiện ở 3/4 người. Trong mẫu 300 tin, 11/32 tin `tra_loi_cau_hoi_nguoc` là `neu_y_rieng`.
   - **Nhưng** chuỗi hỏi quá dài thì người học bỏ cuộc (P2 T01420 "mình ko biết"; P4 T00995 → T00997 vẫn mơ hồ).
2. **Snoop làm hỏng đúng những lúc người học hỏi sâu: từ chối nhầm, trả lời lệch câu và lặp lại.**
   - **Từ chối nhầm "ngoài bài":** P1 T00834, P3 T00976 (cùng bài đó Snoop đã giảng khái niệm này cho P1 ở T00928), P3 T01141.
   - **Trả lời theo câu trắc nghiệm đang mở thay vì câu được hỏi:** P1 T01877, P4 T00918, P4 T00991.
   - **Lặp lại khi được xin ví dụ:** P3 T01725 → T01728.
   - Trong 20 câu trả lời đã chấm, **11/20 tốt**. Riêng P2, người chỉ trả lời bạn học AI, được 5/5. Lỗi dồn vào các câu hỏi ra ngoài khuôn của bài hoặc của câu trắc nghiệm.

**Đề xuất cho sản phẩm:**
**Đưa câu hỏi ngược của bạn học AI thành bước cuối của mỗi bài, và nhắc làm vào tối hôm trước buổi LEC.**
- **Cách làm:** mỗi bài một câu, người học trả lời bằng lời mình. Bạn học AI hỏi tiếp **tối đa 2 lượt**, rồi Snoop chốt lại.
- **Đo bằng:** North Star (bài chuẩn bị trước buổi), và % tin `neu_y_rieng` ở nhóm học đều.
- **Điều kiện để đề xuất có tác dụng:** luật "ngoài bài" của Snoop phải dựa vào **cả khoá đã học**, không chỉ vị trí video hiện tại. Nếu không, người học hỏi tiếp sẽ bị từ chối nhầm như ở insight 2.

**Sự kiện còn thiếu:**
- **Kết quả câu hỏi giữa video:** người học chọn gì, đúng hay sai, làm lại mấy lần.
- Đây là dấu vết gần nhất với "hiểu bài", và cũng là cách duy nhất để biết lượt trao đổi với bạn học AI có **làm người học trả lời đúng hơn ở câu sau** hay không. Hiện log chỉ ghi được khi người học tua vượt qua câu hỏi (`tua_qua_cau_hoi`).

## Trả lời sếp (Bước 3)

**Câu hỏi:** Sản phẩm có đang giúp người học hiểu bài trước buổi lớp không, và tính năng AI có đáng đầu tư tiếp không?

**Kết luận:** **Chưa đủ chứng cứ:** người học đang dùng Preclass để xem lại sau buổi nhiều hơn để học trước, log chưa đo được "hiểu bài", và tính năng AI chỉ đáng đầu tư tiếp ở phần bạn học AI hỏi ngược.

| Con số chứng minh | Định nghĩa | Mẫu số |
|---|---|---|
| **6,5%** (122/1.882); xem hết vào lúc nào đó: 28,2% | Cặp người × bài (bài 1–15) có ≥ 1 video của bài xem hết ≥ 90% (gộp đoạn trùng) **trước giờ bắt đầu buổi LEC** của bài đó (lịch theo nhóm, từ thời khoá biểu AI20K) | 1.882 cặp người × bài có mở video, của 500 người hoạt động khoá AI20K, 05/11–30/11 |
| **15,7%** (47/300); 42,7% tin là bấm nút | Tin gửi trợ giảng AI được gắn `hoi_sau` hoặc `neu_y_rieng` (bộ nhãn A, model gắn bằng prompt v1 ở lần gắn gốc, có tra file 05; lần này khớp nhãn tay 26/30, chạy lại mù chỉ còn 23/30. `hoi_sau` chỉ khớp 3/5 và model hay gắn thiếu nhãn này, nên số thật có thể cao hơn một chút. Xem `agreement.md`) | Mẫu ngẫu nhiên 300 tin của khoá AI20K, 05/11–30/11, đã lọc tài khoản test |
| **40,7%** (24/59) so với **24,5%** (49/200) | Người có ≥ 1 bài được xem hết trước buổi LEC, ở nhóm Học chủ động so với nhóm Học đều (chỉ số này không dùng để chia nhóm) | Người trong từng nhóm. Hai nhóm có cùng mức đều đặn (≥ 3 ngày học) |

**Một đề xuất cho đội sản phẩm:** biến câu hỏi ngược của bạn học AI thành bước cuối của mỗi bài, nhắc làm vào tối trước buổi LEC (tối đa 2 lượt hỏi tiếp), và đo bằng North Star theo tuần.
- **Vì sao:** đây là chỗ duy nhất kéo người học lên mức nêu ý có lý do, gặp ở 3/4 pro user (insight 1). Nhắc vào tối trước buổi là để kéo việc học về **trước** buổi, đúng chỗ North Star đang thấp (6,5%); hiệu quả phải đo bằng thử nghiệm, chưa có trong data.
- **Rủi ro cần canh:** nếu Snoop vẫn từ chối nhầm "ngoài bài" (insight 2), người học hỏi tiếp sẽ bị chặn. Theo dõi tỷ lệ Snoop từ chối như một chỉ số canh chừng.

**Một điều tracking còn thiếu:** kết quả câu hỏi giữa video (người học chọn gì, đúng hay sai). Thiếu dấu vết này, nhóm không chứng minh được người học **hiểu** hơn, chỉ chứng minh được họ **làm** nhiều hơn. (Lịch buổi lớp gắn với từng tài khoản cũng còn thiếu, nhưng đã ghi ở Chặng 1.)
