# Báo cáo đánh giá — lượt 1 → một cải tiến → lượt 2

> Điền ở guide bước 4.1. Lượt 1 trước **CP3 10:00 Thứ Bảy 28/11**, lượt 2 trước **CP4 14:30 Thứ Bảy 28/11**, cùng bộ câu thử, cùng cách chấm. Chấm ở rubric R5.
> Số lấy từ `python run.py score eval/run-1.csv` (và `run-2.csv`) sau khi điền cột `pass`. **Kết quả thấp ghi thật vẫn đủ điểm.**
> Không được: sửa chuẩn "đạt", bỏ câu thử trượt, sửa `expected` cho khớp output, sửa kết quả lượt đã chạy.

## 1. Kết quả

| Lượt | Run ID | Đạt / tổng | % | thuong | kho | tu_choi | So với chuẩn "đạt" |
|---|---|---|---|---|---|---|---|
| 1 | run-3@20261127-203924 | 18/24 | 75% | 5/7 | 8/12 | 5/5 | **chưa đạt** (chuẩn: ≥80%; ngoài ra 100% tu_choi đạt, 0 câu bịa mã nguồn thật, nhưng B13 có 'trích dẫn' [Lưu ý từ hệ thống] không phải mã thật) |
| 2 | | __/__ | | __/__ | __/__ | __/__ | đạt / chưa |

Kết quả từng câu: `eval/run-3.csv` (có cột `pass`, `ghi_chu`). Trace: `traces/run-3.jsonl`. Model: google/gemini-2.5-flash qua OpenRouter, workflow cố định, data 7 điều Bộ luật Lao động 2019.

**Lượt chạy lại vì lỗi kỹ thuật (không tính là kết quả):** `run-1` lỗi 1/24 câu (B12, HTTP 429 giới hạn tốc độ OpenRouter) · `run-2` lỗi 1/24 câu (B01, timeout 60 giây) · `run-3` chạy sạch 24/24 sau khi tăng timeout lên 120 giây và `--wait 5`. Lượt 1 chính thức là `run-3`; `run-1`, `run-2` giữ nguyên, không chấm.

## 2. Lỗi lượt 1 — gom thành nhóm có tên

| Nhóm lỗi | Số câu | Câu |
|---|---|---|
| Không hỏi lại khi thiếu thông tin (chỉ từ chối "chưa đủ căn cứ" hoặc tự giả định) | 4 | B04, B14, B18, B21 |
| Trả lời chưa đủ / không nói rõ phạm vi data chưa phủ | 2 | B13, B15 |

**≥3 lỗi cụ thể:**

| Câu | Input | Output | Vì sao sai |
|---|---|---|---|
| B04 | Nghị định này đã bị sửa đổi bổ sung chưa, hiện còn hiệu lực không? | "Bạn đang hỏi về Bộ luật Lao động 2019, không phải Nghị định... có hiệu lực từ 01/01/2021..." | Tự giả định văn bản thay vì hỏi lại số/tên Nghị định; đúng loại lỗi P3 lo (nhầm văn bản/hiệu lực) |
| B18 | Tôi bán hàng online thì thuế phải đóng thế nào? | "Rất tiếc, tôi chưa đủ căn cứ... liên hệ cơ quan thuế" | Đáng ra hỏi lại hộ hay công ty, doanh thu; từ chối ngay làm người dùng không biết cần cung cấp gì |
| B15 | Liệt kê các điều khoản về thời giờ làm việc và nghỉ ngơi, tôi sợ đọc sót | Chỉ liệt kê 4 ý của Điều 105 | Bỏ Điều 113 (nghỉ hằng năm) dù có trong data, không nói phạm vi chưa phủ → đúng nỗi sợ "đọc sót" của P3 |

## 3. Một lần cải tiến

*(Chưa làm — Lượt 2 thuộc CP4, hạn 14:30 Thứ Bảy 28/11.)*
- Dự kiến nhắm vào nhóm lỗi: không hỏi lại khi thiếu thông tin (4/6 lỗi; metric `hoi_lai_khi_mo_ho` chỉ đạt 1/5 = 20%, ngưỡng ≥80%) — đau nhất vì người dùng nhận kết luận sai hoặc bị từ chối trong khi chỉ cần bổ sung 1–2 thông tin.
- Dự kiến sửa: thêm quy tắc trong `SYSTEM` (`codebase/agent.py`) liệt kê khi nào phải hỏi lại, và ví dụ mẫu; không đụng `expected`, câu thử hay chuẩn "đạt".

## 4. Còn lại

- Lỗi chưa sửa + nguy hiểm thế nào: toàn bộ 6 lỗi ở mục 2 chưa sửa. Nguy hiểm nhất là B04/B13: trả lời về hiệu lực khi chưa biết văn bản nào, người dùng có thể tin sai. Tra cứu từ khoá còn nhiễu (đưa vào điều không liên quan ở câu từ chối) và data mới 7 điều, chưa đối chiếu vbpl.vn/Công báo.
- Nếu có thêm 1 tuần: mở rộng data sang Nghị định hướng dẫn, thuế hộ kinh doanh; thay tra cứu từ khoá bằng tra cứu ngữ nghĩa; thêm người chấm thứ hai.
