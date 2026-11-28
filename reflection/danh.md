# Reflection — Nguyễn Thành Danh

> Làm ở guide bước 5.3. Mỗi người một file: chép file này thành `reflection/<ten-khong-dau>.md` (viết thường, không dấu). Hạn: **23:59 Thứ Bảy 28/11**. Mỗi câu 3–6 dòng.

1. Vai trò + phần mình làm (trỏ tới file / commit):
   - **Vai trò:** Đội trưởng nhóm Police (`TEAMS.md`).
   - **CP1 & CP2:** Điền `TEAMS.md`, giả thuyết `evidence/hypothesis.md`, cập nhật `canvas.md` (chốt lát cắt 1 câu, thay giả thuyết bằng số bằng chứng đầu `3/3` kèm trích dẫn P3, ghi rõ thay đổi so với CP1). Thực hiện 3 phỏng vấn thật (`evidence/interviews/P1.md`, `P2.md`, `P3.md`), điền lịch hẹn và tổng hợp tại `evidence/summary.md`.
   - **CP3 & CP4:** Hoàn thiện `spec.md` (§0–§6, bảng impact ước tính, sơ đồ workflow cố định, 4 lớp chỗ khó, §10 changelog), bổ sung mục "Phần nào thật, phần nào giả" & "Dùng AI vào việc gì" vào cuối `README.md`, rà soát đủ 7 hạng mục bắt buộc (`slides/outline.md`, `demo-slides.pdf`) và tổng hợp số liệu nộp các mốc CP1–CP4.

2. AI hỗ trợ mình thế nào (việc gì, công cụ gì, chỗ nào phải sửa lại output AI):
   - Dùng trợ lý coding AI (Antigravity) để chuẩn hoá cấu trúc `TEAMS.md`, `canvas.md`, soạn bộ câu hỏi phỏng vấn không dẫn dắt (`P1.md`–`P3.md`), tổng hợp `evidence/summary.md` và viết nháp `spec.md` §0–§6.
   - **Chỗ phải kiểm và sửa lại:** AI không có dữ liệu người dùng thật nên mình phải trực tiếp đi phỏng vấn P1–P3 rồi đưa câu trả lời nguyên văn vào để không bị bịa số liệu hay trích dẫn. Khi phối hợp với phần code của Tuấn và Đăng, mình cũng phải kiểm lại thực tế repo vì `README.md` đã được nhóm cập nhật theo kiến trúc GraphRAG mới (`app/`), đồng thời đối chiếu lại `eval/report.md` và `cost/simulate-1-summary.md` để đảm bảo mọi con số báo cáo khớp hoàn toàn với kết quả chạy thật.

3. Một câu thử trượt của nhóm và mình học được gì từ nó:
   - Ở Lượt 1 (`eval/run-4.csv`), câu **B28** (*"Công ty tôi có phải kê khai chủ sở hữu hưởng lợi không?"*) bị trượt vì AI kết luận ngay là *"có nghĩa vụ kê khai"* mà không hỏi lại công ty có niêm yết hay thành lập trước/sau 01/07/2025 (dù `data/` có ngoại lệ này); còn ở Lượt 2 (`eval/run-5.csv`), sau khi thêm quy tắc hỏi lại, câu **B25** lại trượt ngược vì AI hỏi lại thừa dù câu hỏi đã đủ thông tin.
   - **Bài học:** Trong lĩnh vực pháp luật, kết luận thiếu điều kiện ngoại lệ rất dễ khiến người dùng làm sai quy định, nhưng siết quy tắc hỏi lại quá tay lại làm giảm trải nghiệm ở câu đã rõ. Vì vậy không thể chỉnh prompt theo cảm giác mà bắt buộc phải đo bằng `eval` qua từng lượt để thấy rõ câu nào tốt lên và câu nào bị đánh đổi.
