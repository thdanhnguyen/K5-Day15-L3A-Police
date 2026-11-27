# TEAMS

> **Khi chấm và đánh giá, BTC dùng máy quét file này để ghép điểm cho từng người. Phải điền đúng format.**
> Giữ nguyên tên file `TEAMS.md` ở thư mục gốc repo, giữ nguyên các dòng `- Tên nhóm:` … và tiêu đề cột của bảng. Chỉ thay chỗ `____`.
> Kiểm bằng `python run.py check`: phần "Kiểm TEAMS.md" không báo gì là đúng format.

- Tên nhóm: Police
- Lớp: L3A
- Track: F
- Link repo: https://github.com/thdanhnguyen/K5-Day15-L3A-Police.git

| STT | Họ và tên | Mã học viên | Vai trò | Phần việc chính |
|---|---|---|---|---|
| 1 | Nguyễn Thành Danh | 2A202603493 | Đội trưởng | Điều phối chung, viết `canvas.md`, `spec.md`, tổng hợp bằng chứng (`evidence/`) và `slides/` |
| 2 | Lưu Đăng Tuấn | 2A202603454 | Thành viên | Code chính: luồng xử lý AI & kết nối model (`codebase/agent.py`, `codebase/ai.py`), chạy `eval` / `simulate` |
| 3 | Võ Lê Hải Đăng | 2A202603577 | Thành viên | Code chính: công cụ tra cứu & dữ liệu (`codebase/tools.py`, `data/`), tích hợp luồng và tối ưu prompt |
| 4 | Nguyễn Thị Hồng San | 2A202603513 | Thành viên | Xây dựng bộ câu thử & metric (`eval/benchmark.csv`, `eval/metric_spec.yaml`), chấm `pass` và `validation/` |

**Quy tắc điền**
- **Lớp:** `L3A` hoặc `L3B`. **Track:** một chữ `A` (EdTech), `B` (Y tế), `C` (Du lịch), `D` (Thương mại điện tử), `E` (Tài chính) hoặc `F` (Làn khác). **Link repo:** link GitHub công khai của nhóm.
- Mỗi thành viên một dòng, nhóm **3–5 người**. Thiếu thì thêm dòng theo đúng mẫu, thừa thì xoá dòng.
- **Đội trưởng ở dòng 1**, cột Vai trò ghi đúng chữ `Đội trưởng`. Người khác ghi `Thành viên`.
- **Mã học viên** ghi đúng như trên hệ thống của khoá, không có khoảng trắng. Đội trưởng nộp các checkpoint bằng mã ở dòng 1.
- **Họ và tên** ghi đủ, có dấu.
- **Phần việc chính:** 1 dòng ngắn, khớp với phần có tên người đó trong repo.
