# Data card — dữ liệu bản chạy thử dùng

> Bản đầu CP2. Dữ liệu thật do nhóm code (Tuấn, Đăng) đưa vào `data/`; các ô `__` điền khi file data đã có. Không commit nguyên tài liệu, chỉ đoạn trích ngắn có mã điều khoản.

## Dataset 1 · Bộ luật Lao động 2019 — 7 điều trích (`data/legal_chunks.jsonl`)

| | |
|---|---|
| Dùng để làm gì | nguồn cho công cụ `search_legal` trong `codebase/tools.py` · đối chiếu `expected` của bộ câu thử |
| Từ đâu | Bộ luật Lao động 2019 (Luật 45/2019/QH14), đọc từ https://luatvietnam.vn/lao-dong/bo-luat-lao-dong-2019-so-45-2019-qh14-179015-d1.html |
| Xử lý những bước gì | chọn 7 điều khớp bộ câu thử (Điều 14, 24, 25, 35, 105, 107, 113) · **diễn đạt lại ngắn gọn, không phải nguyên văn** · gắn mã `BLLD2019-D<số điều>` · thêm cột từ khoá và tình trạng hiệu lực. Không có dữ liệu cá nhân nên không cần ẩn danh |
| Số dòng / số đoạn | 7 đoạn (1 điều/đoạn) |
| Phiên bản / ngày lấy | lấy 27/11/2026; trang nguồn ghi ngày cập nhật 11/12/2019 |
| Nhãn | thật (nội dung luật) nhưng bản diễn đạt lại bằng AI từ trang đọc được |
| Giới hạn | chỉ 7 điều, không có Nghị định hướng dẫn, luật thuế, giấy phép hộ kinh doanh · **chưa đối chiếu với vbpl.vn / Công báo** (thuvienphapluat.vn trả 403, vbpl.vn tải bằng JavaScript) · trang ghi luật được sửa đổi bởi 113/2025/QH15, 124/2025/QH15, 71/2025/QH15, chưa kiểm các điều đã chọn có bị ảnh hưởng không · nên người kiểm cần đọc lại từng đoạn với bản chính thức trước khi dùng thật · câu hỏi ngoài 7 điều phải được trả lời "chưa đủ căn cứ" |

## Dataset 2 · Bộ câu thử `eval/benchmark.csv`

| | |
|---|---|
| Dùng để làm gì | đánh giá bản chạy thử |
| Từ đâu | 8 câu dựa trên chủ đề người được phỏng vấn P1–P3 (`nguoi_dung`) · 16 câu nhóm tự viết (`tu_viet`) |
| Số dòng | 24 (thuong 7 · kho 12 · tu_choi 5) |
| Nhãn | thật cho phần dựa phỏng vấn; phần `tu_viet` là câu nhóm tự dựng, **không phải bằng chứng pain** |
| Giới hạn | cột `expected` các câu thuong ghi theo nội dung luật mà nhóm phải đối chiếu lại với data trước khi chạy |
