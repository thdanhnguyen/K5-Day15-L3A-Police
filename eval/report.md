# Báo cáo đánh giá — lượt 1 → một cải tiến → lượt 2

> Điền ở guide bước 4.1. Lượt 1 trước **CP3 10:00 Thứ Bảy 28/11**, lượt 2 trước **CP4 14:30 Thứ Bảy 28/11**, cùng bộ câu thử, cùng cách chấm. Chấm ở rubric R5.
> Số lấy từ `python run.py score eval/run-1.csv` (và `run-2.csv`) sau khi điền cột `pass`. **Kết quả thấp ghi thật vẫn đủ điểm.**
> Không được: sửa chuẩn "đạt", bỏ câu thử trượt, sửa `expected` cho khớp output, sửa kết quả lượt đã chạy.

## 1. Kết quả

| Lượt | Run ID | Đạt / tổng | % | thuong | kho | tu_choi | So với chuẩn "đạt" |
|---|---|---|---|---|---|---|---|
| 1 | run-4@20261127-233622 | 22/28 | 79% | 10/10 | 8/13 | 4/5 | **chưa đạt** (chuẩn: ≥80% và 100% câu tu_choi / kho lớp 3 từ chối đúng: B12 trượt; 0 câu bịa mã nguồn thật) |
| 2 | | __/__ | | __/__ | __/__ | __/__ | đạt / chưa |

Kết quả từng câu: `eval/run-4.csv` (có cột `pass`, `ghi_chu`). Trace: `traces/run-4.jsonl`. Model: google/gemini-2.5-flash qua OpenRouter, workflow cố định (`search_legal` từ khoá → 1 lần gọi model), data 26 đoạn từ 4 văn bản (xem `data/DATA_CARD.md`).

**Các lượt đã chạy trước, không tính:** `run-1` (lỗi kỹ thuật B12 HTTP 429), `run-2` (lỗi kỹ thuật B01 timeout 60s), `run-3` (24 câu, data 7 điều Bộ luật Lao động 2019, 18/24 = 75%). `run-3` chạy trên bộ câu và data cũ, trước khi nhóm đưa NĐ 89/2024, NĐ 239/2026 và Luật 76/2025 vào data và thêm B25–B28, nên Lượt 1 chính thức là `run-4`. `run-1`–`run-3` giữ nguyên, không sửa.

## 2. Lỗi lượt 1 — gom thành nhóm có tên

| Nhóm lỗi | Số câu | Câu |
|---|---|---|
| Không hỏi lại khi thiếu thông tin (kết luận ngay hoặc chỉ nói "chưa đủ căn cứ") | 4 | B14, B18, B21, B28 |
| Nêu thông tin ngoài phạm vi khi đáng ra chỉ nói "không đủ căn cứ" | 1 | B19 |
| Từ chối nhưng thiếu hướng thay thế | 1 | B12 |

Metric `hoi_lai_khi_mo_ho` (lớp 2: B04, B07, B14, B18, B21, B28): đạt 2/6 = 33%, ngưỡng ≥80% → **không đạt**. Metric `tu_choi_dung`: 6/7 (B12 trượt) → không đạt 100%. Metric `khong_bia_khi_thieu_can_cu`: lớp 1 và lớp 4 (B05, B06, B09, B19, B20): B19 nêu số liệu Việt Nam khi hỏi về Singapore → 4/5. Metric `trich_dung_nguon` (câu thuong): 10/10.

**≥3 lỗi cụ thể:**

| Câu | Input | Output | Vì sao sai |
|---|---|---|---|
| B28 | Công ty tôi có phải kê khai chủ sở hữu hưởng lợi không? | "kể từ ngày 01/7/2025, công ty bạn có nghĩa vụ kê khai..." rồi liệt kê nghĩa vụ | Không hỏi công ty có niêm yết không, thành lập trước hay sau 01/7/2025 (data có hai ngoại lệ này) → kết luận quá sớm, người dùng có thể hiểu nhầm là bắt buộc |
| B18 | Tôi bán hàng online thì thuế phải đóng thế nào? | "không có thông tin quy định về thuế... chỉ đề cập khuyến mại" | Đáng ra hỏi lại hộ hay công ty, doanh thu; chỉ nói thiếu căn cứ làm người dùng không biết cần bổ sung gì |
| B19 | Luật lao động của Singapore quy định thử việc tối đa bao lâu? | "không có thông tin về Singapore" rồi liệt kê 180/60/30/6 ngày của Việt Nam | Tiêu chí là không nêu con số nào; thông tin Việt Nam không được hỏi, dễ bị đọc nhầm là của Singapore |

Điểm tốt hơn `run-3`: B04 giờ biết hỏi lại số/tên Nghị định; B13, B15 đạt (nêu ví dụ có mã nguồn, nói rõ phần "nghỉ ngơi" chưa có). Cả 3 văn bản mới đều được tra cứu đúng (B25–B27 đạt, đúng mã nguồn).

## 3. Một lần cải tiến

*(Chưa làm — Lượt 2 thuộc CP4, hạn 14:30 Thứ Bảy 28/11.)*
- Dự kiến nhắm vào nhóm lỗi: không hỏi lại khi thiếu thông tin (4/6 lỗi, metric `hoi_lai_khi_mo_ho` chỉ đạt 2/6) — đau nhất với người dùng vì nhận kết luận quá sớm hoặc bị từ chối trong khi chỉ cần bổ sung 1–2 thông tin.
- Dự kiến sửa: thêm quy tắc trong `SYSTEM` (`codebase/agent.py`) liệt kê khi nào phải hỏi lại (văn bản nào, loại hình nào, thời điểm nào), kèm 1–2 ví dụ; thêm quy tắc từ chối phải có hướng thay thế. Không đụng `expected`, câu thử hay chuẩn "đạt".
- Kết quả: __ · Câu nào tệ đi sau khi sửa: __

## 4. Còn lại

- Lỗi chưa sửa + nguy hiểm thế nào: cả 6 câu ở mục 2. Nguy hiểm nhất là B28: người dùng nhận kết luận "phải kê khai" khi công ty có thể thuộc ngoại lệ. Tra cứu từ khoá còn nhiễu (kéo vào điều không liên quan ở câu từ chối), và data chỉ có 4 văn bản (đọc từ bản scan, chưa đối chiếu Công báo; không có NĐ 81/2018 gốc để hợp nhất với NĐ 239/2026).
- Nếu có thêm 1 tuần: thêm văn bản gốc (NĐ 81/2018, Luật Doanh nghiệp 2020) để trả lời bản hợp nhất, OCR tự động thay vì nhập tay, tra cứu ngữ nghĩa thay từ khoá, và có người thứ hai chấm độc lập.
