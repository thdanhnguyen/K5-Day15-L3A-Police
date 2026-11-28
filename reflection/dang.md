# Reflection — Võ Lê Hải Đăng

> Làm ở guide bước 5.3. Mỗi người một file: chép file này thành `reflection/<ten-khong-dau>.md` (viết thường, không dấu). Hạn: **23:59 Thứ Bảy 28/11**. Mỗi câu 3–6 dòng.

1. Vai trò + phần mình làm (trỏ tới file / commit):
   - **Vai trò:** Thành viên nhóm Police (`TEAMS.md`, mã học viên `2A202603577`), phụ trách chính phần kỹ thuật: công cụ tra cứu & dữ liệu (`codebase/tools.py`, `data/`), tích hợp luồng và tối ưu prompt.
   - **Phần đã thực hiện trong repo:** Ở commit `5d6da89` (*"xong code"*, 46 file), mình xây dựng và đẩy lên toàn bộ hệ thống DMT Legal GraphRAG trong `app/` (FastAPI `app/main.py`, luồng nạp `app/ingestion_pipeline.py`, luồng truy vấn `app/retrieval_pipeline.py`, `app/core/`, `app/services/`, `app/workers/`, các prompt ở `app/prompts/`), kèm cấu hình Docker (`docker-compose.yml`, `docker-compose.cpu.yml`, `docker/`), `scripts/` tải model/khởi tạo NebulaGraph và hướng dẫn chạy trong `README.md`, `.env.example`. *(Lưu ý: phần bản thử được chấm điểm của hackathon nằm ở `codebase/` + `run.py` do San và nhóm phối hợp nối model.)*

2. AI hỗ trợ mình thế nào (việc gì, công cụ gì, chỗ nào phải sửa lại output AI):
   - Phần code kiến trúc chính trong `app/` (pipeline nạp tài liệu, truy vấn GraphRAG, workers, Docker) tự làm; dùng trợ lý AI (Antigravity) chủ yếu để hỗ trợ fix bug trong quá trình chạy thử và soạn báo cáo cá nhân (`reflection/dang.md`).
   - **Chỗ phải kiểm và sửa lại:** Khi AI gợi ý sửa bug hoặc viết báo cáo, đối chiếu lại với code thật, commit `5d6da89` và các kết quả `eval` trong repo (`eval/report.md`, `eval/run-4.csv`, `eval/run-5.csv`) để đảm bảo mô tả đúng phần làm và không lẫn với phần `codebase/` của nhóm.

3. Một câu thử trượt của nhóm và mình học được gì từ nó:
   - Ở Lượt 1 (`eval/run-4.csv`), câu **B18** (*"Tôi bán hàng online thì thuế phải đóng thế nào?"*) bị trượt cả ở Lượt 1 lẫn Lượt 2 (`eval/run-5.csv`) vì `search_legal` tra theo từ khoá không tìm được điều khoản thuế phù hợp, còn model chỉ trả lời *"không có thông tin quy định về thuế"* mà không hỏi lại người dùng đang bán theo hình thức hộ kinh doanh hay công ty, doanh thu bao nhiêu.
   - **Bài học:** Tra cứu từ khoá đơn thuần (`search_legal`) dễ kéo nhầm đoạn hoặc bỏ sót ngữ cảnh, và khi thiếu dữ liệu thì model cần biết hỏi làm rõ đúng chỗ thay vì trả lời cụt "không đủ căn cứ". Đây cũng là lý do hướng nâng cấp lâu dài cần kết hợp tìm kiếm ngữ nghĩa + đồ thị quan hệ văn bản (như kiến trúc `app/`) đi kèm bộ `eval` để đo từng thay đổi.
