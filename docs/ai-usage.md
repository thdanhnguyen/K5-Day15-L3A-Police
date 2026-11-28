# Khai báo dùng AI

README của nhóm có mục "Dùng AI vào việc gì" (2–3 dòng, bắt buộc). Ghi chi tiết vào bảng dưới đây.

> Luật của đề: dùng AI để làm bài thoải mái, nhưng **ai không giải thích được phần có tên mình thì phần đó nhận 0 điểm**. Khai thiếu không bị trừ; giấu mới bị.

| Việc | Công cụ AI | AI làm gì | Người kiểm/sửa gì | Ai phụ trách |
|---|---|---|---|---|
| Code bản chạy thử (`codebase/ai.py`, `tools.py`, `agent.py`) | Claude Code | Viết nhánh gọi OpenRouter/OpenAI/Anthropic/Ollama (token lấy từ `usage`), công cụ `search_legal` tra từ khoá, luồng 2 bước tra cứu → trả lời | Chạy `eval --try` kiểm token > 0; đọc 28 output ở mỗi lượt. *(Tuấn, Đăng chưa rà code, cần xác nhận)* | San (chạy và kiểm); Tuấn, Đăng (chủ phần này theo `TEAMS.md`) |
| Prompt / thiết kế lời gọi mô hình (`SYSTEM` trong `agent.py`) | Claude Code | Viết `SYSTEM` Lượt 1; sửa Lượt 2 sau khi xem nhóm lỗi (hỏi lại trước khi kết luận, từ chối có hướng thay thế) | Đọc kết quả Lượt 1 và Lượt 2 để chọn nhóm lỗi; ghi tác dụng phụ (B25 tệ đi, hỏi lại thừa) | San |
| Đào data (viết script đếm, gợi ý nhãn) | Không dùng | — | — | — |
| Rà câu hỏi phỏng vấn / khảo sát | Trợ lý AI (theo README của Danh) | Chỉ rà câu dẫn dắt | Danh tự phỏng vấn P1–P3, giữ nguyên câu hỏi và ghi chép | Danh |
| Viết câu thử (benchmark) | Claude Code | Soạn B01–B28, `expected`, `pass_criterion`; B25–B28 dựa trên 3 văn bản PDF thật | Mỗi câu có `source`; 16/28 câu là `tu_viet` (AI viết). 8 câu dựa chủ đề P1–P3; chưa ai rà độc lập nội dung `expected` | San |
| Sinh data `synthetic` (nếu có) | Không | — | Không có data synthetic | — |
| Nạp data văn bản luật (`data/legal_chunks.jsonl`) | Claude Code | Đọc nội dung từ ảnh scan 3 PDF và trang luatvietnam.vn, **diễn đạt lại** thành 26 đoạn có mã nguồn | Chưa kiểm từng đoạn với Công báo/vbpl.vn; ghi giới hạn trong `data/DATA_CARD.md` | San (cần Đăng rà lại) |
| Chấm cột `pass` bằng LLM (nếu có) | Claude Code (đọc output rồi chấm lần đầu theo `pass_criterion`, không phải chấm tự động bằng script) | Chấm `pass`, viết `ghi_chu` cho `run-4`, `run-5` | **Người chấm lại:** San đọc lại và chấm lại; Danh chấm lại (San xác nhận ngày 28/11 là chấm lại toàn bộ; tờ chấm lưu trong repo `eval/second_grader_sheet.csv` mới có 5 câu sát ranh giới của `run-5`, khớp 5/5). Ngoài ra cho các phiên Claude khác chấm mù lại cả 28 câu mỗi lượt: lệch vài câu so với cột `pass` (`eval/report.md` mục 5). Chưa có file ghi kết quả chấm lại của người cho phần còn lại | San, Danh |
| Slide, văn bản (`spec.md` §7–§10, `eval/report.md`, `cost/`) | Claude Code | Soạn nháp slide và các mục kết quả từ số đo thật | Số lấy từ `eval/run-*.csv`, `cost/simulate-*`; giá model và số người là *(tự ước tính)* | San, Danh |
| Hệ thống GraphRAG (`app/`, `docker/`, `scripts/`) & báo cáo (`reflection/dang.md`) | Antigravity | Hỗ trợ fix bug và soạn nháp báo cáo cá nhân; phần code kiến trúc chính tự thiết kế | tự hoàn thành và kiểm tra lại nội dung báo cáo, đối chiếu commit `5d6da89` và `eval/report.md` | Đăng |

**Không dùng AI để:** tạo người được phỏng vấn, trích dẫn, câu trả lời khảo sát; sửa kết quả các lượt đã chạy (`eval/run-*.csv`, `cost/simulate-*.csv`, `traces/`).
