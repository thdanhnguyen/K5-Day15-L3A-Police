# Data card — dữ liệu bản chạy thử dùng

> Bản đầu CP2. Dữ liệu thật do nhóm code (Tuấn, Đăng) đưa vào `data/`; các ô `__` điền khi file data đã có. Không commit nguyên tài liệu, chỉ đoạn trích ngắn có mã điều khoản.

## Dataset 1 · Văn bản pháp luật trích (`data/legal_chunks.jsonl`)

| | |
|---|---|
| Dùng để làm gì | nguồn cho công cụ `search_legal` trong `codebase/tools.py` · đối chiếu `expected` của bộ câu thử |
| Từ đâu | 4 văn bản: (1) Bộ luật Lao động 2019 (45/2019/QH14) — đọc từ https://luatvietnam.vn/lao-dong/bo-luat-lao-dong-2019-so-45-2019-qh14-179015-d1.html, 7 điều (14, 24, 25, 35, 105, 107, 113); (2) NĐ 89/2024/NĐ-CP ngày 16/7/2024 (`ND_CP_DN.pdf`); (3) NĐ 239/2026/NĐ-CP ngày 26/6/2026 sửa đổi NĐ 81/2018/NĐ-CP (`ND_CP_SD_BS_239_LTM.pdf`); (4) Luật 76/2025/QH15 sửa đổi Luật Doanh nghiệp (`LUAT_DOANH_NGHIEP.pdf`). Ba file PDF là bản scan do nhóm cung cấp, **không commit nguyên file PDF** |
| Xử lý những bước gì | chọn các điều liên quan tình huống trong bộ câu thử · đọc nội dung từ ảnh scan (không có lớp chữ nên không OCR tự động) · **diễn đạt lại ngắn gọn, không phải nguyên văn** · gắn mã (vd `BLLD2019-D25`, `ND239-2026-D4`, `ND89-2024-D14-15`, `LDN76-2025-CSHHL`) · thêm từ khoá, tình trạng hiệu lực, nguồn. Không có dữ liệu cá nhân nên không cần ẩn danh |
| Số dòng / số đoạn | 26 đoạn: Bộ luật Lao động 7 · NĐ 239/2026 8 · NĐ 89/2024 5 · Luật 76/2025 6 |
| Phiên bản / ngày lấy | 27/11/2026. Bộ luật Lao động: trang nguồn ghi ngày cập nhật 11/12/2019 |
| Nhãn | thật (nội dung luật), nhưng là bản diễn đạt lại bởi AI từ trang / ảnh đọc được |
| Giới hạn | chỉ 26 đoạn, 4 văn bản · chưa đối chiếu vbpl.vn / Công báo (thuvienphapluat.vn trả 403) · bộ luật Lao động được ghi là sửa đổi bởi 113/2025/QH15, 124/2025/QH15, 71/2025/QH15, chưa kiểm các điều đã chọn có bị ảnh hưởng không · NĐ 239/2026 chỉ có phần sửa đổi, **không có NĐ 81/2018 gốc** nên không trả lời được bản hợp nhất · NĐ 89/2024 về công ty nhà nước và Luật 76/2025 về doanh nghiệp lệch với đối tượng hộ kinh doanh / người lao động; giữ làm data thử về hiệu lực và văn bản sửa đổi, bổ sung · người kiểm cần đọc lại từng đoạn với bản chính thức |

## Dataset 2 · Bộ câu thử `eval/benchmark.csv`

| | |
|---|---|
| Dùng để làm gì | đánh giá bản chạy thử |
| Từ đâu | 8 câu dựa trên chủ đề người được phỏng vấn P1–P3 (`nguoi_dung`) · 4 câu dựa trên văn bản thật (B25–B28, `data_that`) · 16 câu nhóm tự viết (`tu_viet`) |
| Số dòng | 28 (thuong 10 · kho 13 · tu_choi 5) |
| Nhãn | thật cho phần dựa phỏng vấn; phần `tu_viet` là câu nhóm tự dựng, **không phải bằng chứng pain** |
| Giới hạn | cột `expected` các câu thuong ghi theo nội dung luật mà nhóm phải đối chiếu lại với data trước khi chạy |
