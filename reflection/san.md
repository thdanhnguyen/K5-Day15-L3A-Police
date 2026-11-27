# Reflection — Nguyễn Thị Hồng San

> Bản nháp viết từ những gì đã xảy ra trong repo. San đọc lại, sửa bằng lời của mình, vì phần có tên mình phải tự giải thích được.

1. **Vai trò + phần mình làm:** Bộ câu thử và đánh giá. `eval/benchmark.csv` (28 câu: thuong 10 · kho 13 · tu_choi 5, nguồn người dùng và data thật 12/28), `eval/metric_spec.yaml` (4 metric), chuẩn "đạt" ở `spec.md` §7, `eval/README.md`, `eval/report.md`, `data/DATA_CARD.md`. Ở CP3–CP4 mình cũng nối model thật (`codebase/ai.py`), viết `search_legal` và `data/legal_chunks.jsonl` từ 3 văn bản PDF của nhóm, chạy Lượt 1 (`run-4`) và Lượt 2 (`run-5`), chấm cột `pass`. Phần code và data vốn thuộc Tuấn và Đăng nên cần hai bạn rà lại.

2. **AI hỗ trợ mình thế nào:** Mình dùng Claude Code cho gần như mọi việc ở trên: viết code nối model, tra cứu, `SYSTEM`; soạn câu thử; đọc lại ảnh scan để viết 26 đoạn data; chấm `pass` rồi viết báo cáo. Chỗ phải sửa lại output của AI: lần đầu tra cứu bỏ dấu tiếng Việt nên "nghị" trùng "nghỉ" và kéo sai điều luật (câu "Nghị định 999/2099" ra Điều 35), phải giữ dấu và bắt buộc trúng từ khoá. Data đọc từ bản scan là bản diễn đạt lại, chưa đối chiếu Công báo.

3. **Một câu thử trượt của nhóm và mình học được gì:** B25 (khuyến mại dưới 100 triệu có phải thông báo Sở Công Thương). Lượt 1 đạt, nhưng sau khi mình sửa `SYSTEM` để model hỏi lại khi thiếu thông tin ở Lượt 2, model hỏi lại cả khi câu hỏi đã đủ thông tin nên câu này trượt. Bài học: sửa một lỗi có thể gây lỗi ngược lại, nên phải chạy lại cả bộ câu thử rồi so từng câu, không chỉ nhìn tổng 79% lên 93%. Mình cũng thấy mình vừa viết prompt vừa chấm Lượt 2, nên cần người thứ hai chấm độc lập.
