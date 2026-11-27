# Data card — dữ liệu bản chạy thử dùng

> Bản đầu CP2. Dữ liệu thật do nhóm code (Tuấn, Đăng) đưa vào `data/`; các ô `__` điền khi file data đã có. Không commit nguyên tài liệu, chỉ đoạn trích ngắn có mã điều khoản.

## Dataset 1 · Văn bản quy phạm pháp luật (lao động, hộ kinh doanh)

| | |
|---|---|
| Dùng để làm gì | nguồn cho công cụ tra cứu điều khoản trong `codebase/tools.py` · đối chiếu `expected` của bộ câu thử |
| Từ đâu | văn bản chính thức công bố công khai (Cổng thông tin điện tử Chính phủ, Thư viện Pháp luật), nhóm trích đoạn ngắn, giữ nguyên văn |
| Xử lý những bước gì | chọn các điều khoản liên quan tình huống trong bộ câu thử · tách theo điều/khoản · gắn mã (vd tên văn bản + số điều) · ghi tình trạng hiệu lực và văn bản sửa đổi · không có dữ liệu cá nhân nên không cần ẩn danh |
| Số dòng / số đoạn | __ (điền khi có file data) |
| Phiên bản / ngày lấy | __ (ghi ngày lấy từng văn bản; luật thay đổi theo thời gian) |
| Nhãn | thật (văn bản chính thức) |
| Giới hạn | chỉ phủ một số văn bản và điều khoản · không bao gồm án lệ, công văn hướng dẫn, quy định địa phương · có thể lỗi thời nếu văn bản bị sửa sau ngày lấy · câu hỏi ngoài phạm vi này phải được trả lời "không đủ căn cứ" |

## Dataset 2 · Bộ câu thử `eval/benchmark.csv`

| | |
|---|---|
| Dùng để làm gì | đánh giá bản chạy thử |
| Từ đâu | 5 câu dựa trên lời người được phỏng vấn P1–P3 (`nguoi_dung`) · 9 câu nhóm tự viết (`tu_viet`) |
| Số dòng | 14 (thuong 4 · kho 7 · tu_choi 3) |
| Nhãn | thật cho phần dựa phỏng vấn; phần `tu_viet` là câu nhóm tự dựng, **không phải bằng chứng pain** |
| Giới hạn | chưa đủ 20–30 câu cho CP3; cột `expected` các câu thuong ghi theo nội dung luật mà nhóm phải đối chiếu lại với data trước khi chạy |
