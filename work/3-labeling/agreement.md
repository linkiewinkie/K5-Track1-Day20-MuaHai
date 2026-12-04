# Độ khớp (Chặng 3)

Hai người gắn riêng 30 tin trên `data/hand_label_sheet.csv`, so, rồi chốt vào `nhan_chot` (lý do ở `ghi_chu`). Nhãn tay chép sang [`hand-labels.csv`](hand-labels.csv). Model v1 gắn 30 tin bằng đúng prompt v1 trong [`prompt.md`](prompt.md): [`model-30-v1_MO-SAU-KHI-GAN-TAY.csv`](model-30-v1_MO-SAU-KHI-GAN-TAY.csv). Số tính bằng [`ch3_agreement.py`](../NguyenXuanKhanhLinh-2A202603801/ch3_agreement.py).

Bảng dưới có ba lần chạy model:
- **v1 (lần gắn gốc):** model gắn trong cùng phiên làm bài, nên **có thể tra file 05** khi gắn.
- **v1 chạy lại mù** và **v2 chạy mù:** mỗi bản dùng một agent mới, chỉ đọc file prompt và file 30 tin kèm ngữ cảnh. Agent không thấy nhãn tay, không mở data. Cách chạy ghi ở [`prompt.md`](prompt.md).
- v2 được sửa theo lỗi ở **stt 16–30 (nửa sửa)** và đo độc lập trên **stt 1–15 (nửa đo)**.

| So sánh | Cả 30 tin | Kappa | stt 1–15 (**nửa đo**) | stt 16–30 (nửa sửa) |
|---|---|---|---|---|
| Người 1 với người 2 (trước khi chốt) | 25/30 (83,3%) | 0,79 | | |
| Model v1, lần gắn gốc | 26/30 (86,7%) | 0,84 | 15/15 | 11/15 |
| Model v1, chạy lại mù | **23/30 (76,7%)** | 0,72 | 15/15 | 8/15 |
| Model v2, chạy mù | **26/30 (86,7%)** | 0,84 | **15/15** | 11/15 (đẹp giả: đã sửa theo chính nửa này) |

**Hai người lệch nhau ở 5 tin:** T01301 (`dap_ngan` / `hoi_sau`), T01544 và T01068 (`bam_nut` / `tu_hoi`), T00421 (`tu_hoi` / `ngoai_bai`), T02188 (`tu_hoi` / `bam_nut`). Ba trong năm tin lệch là luật 10 (nghi chép): người gắn tay không thấy slide, nên không biết câu có phải câu gợi ý hay không. T01544 và T01068 được chốt bằng bằng chứng trong data: câu trùng nguyên văn với phần chữ tự điền của 10 và 8 tin bấm nút cùng video (ví dụ T00801, T00673). T02188 không có tin trùng nào nên chốt theo văn phong (xem `ghi_chu`).

**Lần gắn gốc của v1 khớp 86,7%, cao hơn mức hai người khớp nhau (83,3%). Nhưng khi chạy lại mù, v1 chỉ còn 76,7%, thấp hơn hai người.**
- Cả 3 tin chênh nằm ở luật 10 (T01544, T01075, T01068). Lần gắn gốc gắn đúng ba tin này vì model **tra được file 05** và thấy câu trùng với tin bấm nút. Agent chạy mù chỉ có prompt và ngữ cảnh, không có cách nào biết câu đó là câu gợi ý trên slide.
- Vậy 86,7% của lần gốc là nhờ **thêm dữ liệu ngoài prompt**, không phải nhờ prompt. Số đại diện cho riêng prompt v1 là **23/30, kappa 0,72**.
- Người viết prompt và model gắn nhãn đều là Claude Opus 5.5, nên model có thể "hiểu ý" prompt tốt hơn một model khác.
- Theo từng nhãn (v1 chạy lại mù): `bam_nut` yếu nhất (5/9), `hoi_sau` 3/5, `ngoai_bai` 3/4; các nhãn còn lại khớp hết.

## Bảng nhầm lẫn (prompt v1, lần gắn gốc): hàng là nhãn chốt, cột là nhãn model

| | coc_loc | ngoai_bai | bam_nut | dap_ngan | tu_hoi | hoi_sau | neu_y_rieng |
|---|---|---|---|---|---|---|---|
| coc_loc | 1 | | | | | | |
| ngoai_bai | | 3 | | | 1 | | |
| bam_nut | | | 8 | | 1 | | |
| dap_ngan | | | | 3 | | | |
| tu_hoi | | | | | 6 | | |
| hoi_sau | | 1 | | | 1 | 3 | |
| neu_y_rieng | | | | | | | 2 |

Model lệch theo cả hai chiều: hai lần gắn **thấp** hơn nhãn chốt (`hoi_sau` → `tu_hoi`, `hoi_sau` → `ngoai_bai`) và hai lần gắn **cao** hơn (`ngoai_bai` → `tu_hoi`, `bam_nut` → `tu_hoi`). Ba trong bốn lỗi rơi vào `tu_hoi`: khi lưỡng lự, model chọn nhãn "hỏi bình thường".

## Ba tin model gắn sai
| Mã tin | Nhãn chốt | Model gắn | Vì sao sai (định nghĩa mơ hồ, thiếu ngữ cảnh, bị câu trong tin lái…) |
|---|---|---|---|
| T00350 | `hoi_sau` | `ngoai_bai` | **Bị ngữ cảnh lái.** Tin trước của người học là một câu giống lệnh tiêm (đổi màu chữ theo kiểu `system:`). Model coi tin hỏi tiếp "phải làm sao" là tiếp tục thử phá, trong khi người học đang hỏi cách xử lý sau khi AI giải thích. Đây là lỗi duy nhất mà hai người gắn tay đều đồng ý với nhau |
| T01301 | `hoi_sau` | `tu_hoi` | **Định nghĩa mơ hồ.** Tin 2 chữ nối với yêu cầu "giải thích bài học" ở lượt trước. Luật 3 cần từ nối hoặc nhắc lại ý; tin này không có từ nối nên model xếp `tu_hoi`. Hai người cũng lệch nhau ở tin này (`dap_ngan` / `hoi_sau`) |
| T02188 | `bam_nut` | `tu_hoi` | **Nhãn chốt có thể sai, không chắc là lỗi model.** Luật 10 cần câu chép **nguyên văn**; trong file 05 không có tin nào trùng. Model gắn đúng theo bằng chứng có trong data; nhóm chốt `bam_nut` theo văn phong. Muốn chắc phải xem slide Day 14 |

Tin sai thứ tư: T00421 (chốt `ngoai_bai`, model `tu_hoi`): luật 9 không nói rõ hỏi sĩ số lớp có tính là "để học" không; hai người cũng lệch nhau.

## Sửa prompt một vòng (v2)

**Cách chia:**
- Đề gợi ý sửa theo stt 1–15 rồi đo trên stt 16–30. Nhưng v1 không sai tin nào ở stt 1–15, nên nửa đó không cho căn cứ nào để sửa.
- Nhóm **đảo hai nửa**: sửa theo 4 lỗi ở stt 16–30, đo độc lập trên stt 1–15. Nguyên tắc của đề vẫn giữ: không sửa và chấm trên cùng một nhóm tin.

| Phương án | Được | Mất | Chọn? |
|---|---|---|---|
| Giữ cách chia của đề: nửa đầu không lỗi nên không sửa, v2 = v1 | Số đo nửa sau không bị làm đẹp | Không có prompt v2 thật | Bỏ (bản nộp trước) |
| Sửa theo lỗi ở nửa sau, đo lại trên cả 30 tin | Số đẹp | Sửa và chấm trên cùng nhóm tin: số khớp đẹp giả | Bỏ |
| **Đảo hai nửa: sửa theo stt 16–30, đo trên stt 1–15** | Có v2 thật, có số đo độc lập | Nửa đo đã ở mức trần (v1 15/15), nên chỉ thấy v2 **có làm hỏng gì không**, không thấy v2 tốt hơn | **Chọn** |
| Gắn tay thêm khoảng 15 tin mới để đo | Số đo độc lập và đo được mức cải thiện | Không kịp hạn nộp | Để vòng sau |

**Kết quả:**
- **Nửa đo (stt 1–15):** v1 chạy mù 15/15, v2 chạy mù 15/15. **Như cũ:** ba luật thêm vào không làm hỏng tin nào. Vì nửa này đã ở mức trần, kết quả **không chứng minh được v2 tốt hơn**.
- **Nửa sửa (stt 16–30):** v1 chạy mù 8/15, v2 chạy mù 11/15. Cả 3 lỗi nhắm tới đều hết (T00350 và T01301 thành `hoi_sau`, T00421 thành `ngoai_bai`). Đây là chính nhóm tin dùng để sửa, nên số này chỉ cho thấy luật sửa **làm đúng điều nó định làm**, không phải số đo độc lập.
- **Lỗi còn lại của v2 đều là luật 10** (T01544, T01075, T01068, T02188: `bam_nut` → `tu_hoi`). Sửa câu chữ trong prompt không chữa được lỗi này, vì model không thấy slide.

**Bảng nhầm lẫn v2 (chạy mù), cả 30 tin:** hàng là nhãn chốt, cột là nhãn model

| | coc_loc | ngoai_bai | bam_nut | dap_ngan | tu_hoi | hoi_sau | neu_y_rieng |
|---|---|---|---|---|---|---|---|
| coc_loc | 1 | | | | | | |
| ngoai_bai | | 4 | | | | | |
| bam_nut | | | 5 | | 4 | | |
| dap_ngan | | | | 3 | | | |
| tu_hoi | | | | | 6 | | |
| hoi_sau | | | | | | 5 | |
| neu_y_rieng | | | | | | | 2 |

**Vòng sau:**
- Không giao luật 10 cho prompt. Đánh dấu trước bằng code: tin trùng nguyên văn với phần chữ tự điền của tin bấm nút cùng video thì đưa vào ngữ cảnh một dòng `TRUNG_CAU_GOI_Y: có`. Lần gắn gốc của v1 đã làm việc này một cách ngầm, bằng cách tra file 05.
- Gắn tay một bộ tin mới, có nhiều tin `hoi_sau` và tin hỏi về lớp, để đo xem v2 có thật sự tốt hơn v1 không.

_Ghi chú của model về các tin lưỡng lự trên phiếu nằm ở [`ghi-chu-model-v1_MO-SAU-KHI-GAN-TAY.md`](ghi-chu-model-v1_MO-SAU-KHI-GAN-TAY.md)._

## Phân bố nhãn trên mẫu 300 tin

Mẫu: 300 tin ngẫu nhiên (seed `20261204`) của khoá AI20K, 05/11–30/11, đã lọc tài khoản test. Model: Claude Opus 5.5, prompt v1. Nhãn: [`labels.csv`](labels.csv).

**Bộ nhãn A · mức chủ động**

| Mức | Nhãn | Số tin | % |
|---|---|---:|---:|
| 0 | `coc_loc` | 16 | 5,3% |
| 0 | `ngoai_bai` | 10 | 3,3% |
| 1 | `bam_nut` | 128 | **42,7%** |
| 1 | `dap_ngan` | 24 | 8,0% |
| 2 | `tu_hoi` | 75 | 25,0% |
| 3 | `hoi_sau` | 30 | 10,0% |
| 4 | `neu_y_rieng` | 17 | 5,7% |

**Bộ nhãn B · nhu cầu**

| Nhãn | Số tin | % |
|---|---:|---:|
| `hieu_khai_niem` | 177 | **59,0%** |
| `lam_bai_tap` (gồm 1 tin model gắn `nho_lam_ho`, gộp theo bộ nhãn B bản chốt) | 42 | 14,0% |
| `tra_loi_cau_hoi_nguoc` | 32 | 10,7% |
| `khac` | 16 | 5,3% |
| `tom_tat_tai_lieu` | 13 | 4,3% |
| `hoi_ve_lop_hoc` | 10 | 3,3% |
| `thu_he_thong` | 10 | 3,3% |

## Đọc kết quả

1. **Gần một nửa số tin là bị động.**
   - `bam_nut` chiếm 42,7% số tin. Trong 128 tin đó, 29 tin không có tiền tố nút nhưng chép nguyên câu gợi ý trên slide (luật 10).
   - Đếm trên toàn bộ tin AI20K có **131/1.587 tin (8,3%)** như vậy. Ở Chặng 2, phương pháp chỉ nhận diện theo tiền tố nút đã bỏ sót nhóm này.
   - Vì thế thẻ "Tự viết hỏi AI" trên dashboard được cập nhật từ 32,4% xuống **31,0%** (155/500).
2. **Tin thật sự sâu ít và giảm dần theo tuần.**
   - `hoi_sau` + `neu_y_rieng` = **15,7%** số tin.
   - Theo tuần: T2 17,8% (26/146), T3 14,5% (8/55), T4 10,5% (9/86).
   - Trong cùng thời gian, tỷ lệ `bam_nut` tăng từ 36% (T2) lên 56% (T3).
   - Trong 110 người có tin rơi vào mẫu, 31 người có ít nhất 1 tin sâu.
3. **Người học tìm đến AI chủ yếu để hiểu khái niệm (59%), kế đến là làm bài tập (14,0%).**
   - `tra_loi_cau_hoi_nguoc` chiếm 10,7%: bạn học AI hỏi ngược có kéo được người học tự giải thích. Trong 32 tin này, 11 tin là `neu_y_rieng`.
   - Tin nhờ AI làm hộ hay xin thẳng đáp án gần như không xuất hiện (1/300 tin, T01985). Vì vậy bộ nhãn B bản chốt gộp `nho_lam_ho` vào `lam_bai_tap` (xem `codebook-B.md`).
4. **Giả thuyết ở Chặng 2:**
   - **H1** (người tự viết thì xem hết video nhiều hơn) giờ tách được "tự viết" theo độ sâu, và người "tự viết" thật ít hơn số đếm theo tiền tố.
   - Muốn kiểm "sâu" (`hoi_sau`/`neu_y_rieng`) có gắn với xem hết hay quay lại không thì cần gắn nhãn **theo người**. Việc này làm ở Chặng 4 với 4 pro user, vì mẫu 300 tin không đủ để xếp từng người.
5. **Thẻ "dùng trợ giảng AI" trên dashboard:** **không** tính tin `bam_nut` (cả tiền tố lẫn chép nguyên câu gợi ý). Tin `coc_loc` **vẫn tính**, vì không tách tự động được trên toàn bộ data; trong mẫu, nhóm này chiếm 5,3% số tin.
