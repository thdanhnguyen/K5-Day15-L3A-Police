# Reflection — Nguyễn Thị Hồng San

1. **Vai trò + phần mình làm:** Bộ câu thử và đánh giá. `eval/benchmark.csv` (28 câu: thuong 10 · kho 13 · tu_choi 5, nguồn người dùng và data thật 12/28), `eval/metric_spec.yaml` (4 metric), chuẩn "đạt" ở `spec.md` §7, `eval/README.md`, `eval/report.md`, `data/DATA_CARD.md`. Ở CP3–CP4 mình cũng nối model thật (`codebase/ai.py`), viết `search_legal` và `data/legal_chunks.jsonl` từ 3 văn bản PDF của nhóm, chạy Lượt 1 (`run-4`) và Lượt 2 (`run-5`), chấm cột `pass`. 

2. **AI hỗ trợ mình thế nào:** Mình sử dụng Claude Code như một công cụ hỗ trợ trong quá trình thực hiện dự án, từ viết và chỉnh sửa code, xây dựng 28 câu thử cùng expected, đọc ảnh scan để trích xuất và biên soạn 26 đoạn data, hỗ trợ kiểm tra pass và hoàn thiện báo cáo. Chi tiết quá trình sử dụng AI được ghi lại trong docs/ai-usage.md. 

3. **Một câu thử trượt của nhóm và mình học được gì:** B25 (khuyến mại dưới 100 triệu có phải thông báo Sở Công Thương). Lượt 1 đạt, nhưng sau khi mình sửa `SYSTEM` để model hỏi lại khi thiếu thông tin ở Lượt 2, model hỏi lại cả khi câu hỏi đã đủ thông tin nên câu này trượt. Bài học: sửa một lỗi có thể gây lỗi ngược lại, nên phải chạy lại cả bộ câu thử rồi so từng câu, không chỉ nhìn tổng 79% lên 93%. Mình cũng thấy mình vừa viết prompt vừa chấm Lượt 2, nên cần người thứ hai chấm độc lập.
