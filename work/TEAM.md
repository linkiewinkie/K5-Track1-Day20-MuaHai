# Nhóm

| | Họ tên | GitHub |
|---|---|---|
| Người 1 (vai **Data**) | Nguyễn Xuân Khánh Linh · 2A202603801 | linkiewinkie |
| Người 2 (vai **Product**) | Đặng Minh Thu · 2A202604009 | minhthu27 |

## Ai làm phần nào

| Phần | Người làm chính | Người soát |
|---|---|---|
| Chặng 1 · Hiểu sản phẩm | Cả hai (mỗi người tự dùng thử). Người 1: bản đồ dấu vết + quan sát nhịp từ data. Người 2: Core Action Card + kết luận nhịp | Chéo nhau |
| Chặng 2 · Bộ metric | Người 2 (bảng metric, retention 6 thành phần, North Star, chỉ số canh chừng, 3 giả thuyết) | Người 1 (kiểm từng metric tính được từ file/cột nào) |
| Chặng 2 · Tính từ data, ngã rẽ | Người 1 (lọc tài khoản N1, N2, N3, N5, kiểm tay 10 dòng). Người 2: N4 (Sổ hiểu bài) + kiểm AI 2 câu hỏi | Người 2 soát N1–N3, N5; Người 1 soát N4 |
| Chặng 2 · Dashboard | Người 2 (chọn 6 thẻ, định nghĩa + mẫu số, phần A, B, 3 insight). Người 1 xuất bảng tổng hợp cho biểu đồ | Người 1 (đối chiếu số trên thẻ với số đã tính) |
| Chặng 3 · Gắn tay 30 tin | Cả hai (gắn riêng từng người), rồi cùng chốt `nhan_chot` | Cả hai |
| Chặng 3 · Bộ nhãn B, chạy model, độ khớp | Người 2: đọc 50 tin, dựng bộ nhãn B, viết prompt v1. Người 1: lấy mẫu 300 tin (có seed), chạy model, đo độ khớp, bảng nhầm lẫn. Cùng sửa prompt v2 | Chéo nhau |
| Chặng 4 · Phân nhóm, pro user | Người 1: định nghĩa nhóm, đếm số người, bảng so 3 tính năng, phần C dashboard. Cả hai: mỗi người đọc 2 pro user, gắn nhãn A | Chéo nhau |
| Chặng 4 · Trả lời sếp | Người 2 | Người 1 |
| `AI_SUPPORT_LOG.md` | Mỗi người ghi phần mình làm | — |

Hai người đều phải bảo vệ được mọi phần.

## Thứ tự và điểm giao nhau

| Mốc | Người 1 (Data) | Người 2 (Product) | Giao cho nhau |
|---|---|---|---|
| 0–30' · Chặng 1 | Dùng thử app; bản đồ dấu vết; xem `02`/`04` để tìm nhịp | Dùng thử app; Core Action Card; kết luận nhịp | Mỗi người 1 ảnh chụp Snoop |
| 30–60' | **Lọc tài khoản test/UAT trước tiên** → lưu danh sách vào `work/` | Bảng metric, retention, 3 giả thuyết | **Người 1 gửi danh sách đã lọc** (Chặng 3, 4 cần dùng) |
| 60–105' | N2, N3, N5 theo 2 phương án; kiểm tay 10 cặp người × video | N4; kiểm AI 2 câu hỏi; phác dashboard | Người 1 gửi số + bảng tổng hợp → Người 2 dựng thẻ |
| 105–150' · Chặng 3 | Cả hai gắn tay 30 tin riêng (không nhìn bài nhau) → so, chốt. Sau đó: lấy mẫu 300, chạy model, đo khớp | … → dựng bộ nhãn B, viết prompt v1 | Người 2 gửi prompt → Người 1 chạy; cùng sửa v2 (sửa trên 15 tin đầu, đo trên 15 tin sau) |
| 150–180' · Chặng 4 | Phân nhóm, phần C; đọc 2 pro user | Đọc 2 pro user; 3 insight Chặng 2; trả lời sếp | Gộp chân dung 4 pro user, tìm pattern lặp ở ≥2 người |
| Trước khi nộp | Soát "Trả lời sếp" + 8 câu tự soi | Soát số trên dashboard khớp với file tính | **Đổi vai giải thích cho nhau** 10' để cả hai bảo vệ được mọi phần |

## Cách làm chung trên Git

- Người 1 sửa các mục số liệu/ngã rẽ, Người 2 sửa các mục metric/dashboard/insight trong `2-metrics-dashboard.md`; luôn `git pull` trước khi sửa và push sớm, push thường để tránh conflict.
- Code tính toán và bảng đã làm sạch để trong `work/`, không sửa gì trong `data/` (trừ 2 cột nhãn tay trên `data/hand_label_sheet.csv`).
