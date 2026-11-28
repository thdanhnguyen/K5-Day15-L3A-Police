# Reflection — Lưu Đăng Tuấn

> Làm ở guide bước 5.3. Mỗi người một file: chép file này thành `reflection/<ten-khong-dau>.md` (viết thường, không dấu). Hạn: **23:59 Thứ Bảy 28/11**. Mỗi câu 3–6 dòng.

1. Vai trò + phần mình làm (trỏ tới file / commit):
   - **Vai trò:** Thành viên nhóm Police; theo `TEAMS.md` phụ trách code chính phần luồng xử lý AI và kết nối model (`codebase/agent.py`, `codebase/ai.py`), chạy `eval` / `simulate`.
   - **Việc được giao theo checkpoint:**
     - **CP2:** dựng luồng `answer(text)` trong `codebase/agent.py` và các hàm `@tool` trong `codebase/tools.py` (cùng Đăng), chạy được bằng chế độ giả, `python run.py check` đạt.
     - **CP3:** nối model thật trong `codebase/ai.py` theo `docs/connect-model.md` (token lấy từ `usage` của API); hoàn thiện `answer(text)` để chạy trọn lát cắt bằng AI thật; chạy `eval --try` (kiểm token > 0), chạy Lượt 1 (`python run.py eval`) và `simulate --try` (10 phiên).
     - **CP4:** cải tiến `agent.py` và `ai.py` dựa trên phân tích lỗi Lượt 1; chạy Lượt 2 trên cùng bộ câu thử; chạy `python run.py simulate` đầy đủ (≥50 phiên) ra `cost/simulate-1.csv` và `cost/simulate-1-summary.md`.
   - Luồng chính trong `codebase/agent.py` là workflow cố định 2 bước: `search_legal` tra điều khoản → model trả lời theo "Căn cứ", mỗi khẳng định kèm mã nguồn. `codebase/ai.py` gọi model qua OpenRouter/OpenAI/Anthropic/Ollama, token lấy từ `usage` của API.

2. AI hỗ trợ mình thế nào (việc gì, công cụ gì, chỗ nào phải sửa lại output AI):
   - Mình dùng Claude Code để viết nháp `codebase/ai.py` (nhánh gọi OpenRouter/OpenAI/Anthropic/Ollama) và luồng 2 bước trong `codebase/agent.py` (tra cứu → trả lời theo căn cứ), đồng thời nhờ nó giải thích lại từng đoạn để mình hiểu trước khi chạy.
   - **Chỗ mình phải kiểm và sửa lại:** (a) token phải lấy từ trường `usage` của API chứ không ước lượng, nên mình chạy `python run.py eval --try` để chắc `tokens_in`/`tokens_out` > 0; (b) key chỉ đọc từ `.env`, không dán vào code, và tên biến phải khớp `.env.example` của nhóm (vd `OPENROUTER_API_KEY`); (c) sau Lượt 1, mình đọc output các câu trượt rồi mới quyết định sửa `SYSTEM`, không sửa theo cảm giác.
  
3. Một câu thử trượt của nhóm và mình học được gì từ nó:
   - Câu **B25** (khuyến mại dưới 100 triệu có phải thông báo Sở Công Thương): Lượt 1 (`eval/run-4.csv`) đạt, nhưng sau khi sửa `SYSTEM` để model hỏi lại khi thiếu thông tin, Lượt 2 (`eval/run-5.csv`) model hỏi lại thừa dù câu hỏi đã đủ thông tin nên trượt.
   - Bài học nhìn từ phía code: sửa prompt để vá một lỗi có thể gây lỗi ngược ở câu khác, nên phải chạy lại cả bộ và so từng câu, không chỉ nhìn tổng.