# Báo cáo đánh giá — lượt 1 → một cải tiến → lượt 2

> Điền ở guide bước 4.1. Lượt 1 trước **CP3 10:00 Thứ Bảy 28/11**, lượt 2 trước **CP4 14:30 Thứ Bảy 28/11**, cùng bộ câu thử, cùng cách chấm. Chấm ở rubric R5.
> Số lấy từ `python run.py score eval/run-1.csv` (và `run-2.csv`) sau khi điền cột `pass`. **Kết quả thấp ghi thật vẫn đủ điểm.**
> Không được: sửa chuẩn "đạt", bỏ câu thử trượt, sửa `expected` cho khớp output, sửa kết quả lượt đã chạy.

## 1. Kết quả

| Lượt | Run ID | Đạt / tổng | % | thuong | kho | tu_choi | So với chuẩn "đạt" |
|---|---|---|---|---|---|---|---|
| 1 | run-4@20261127-233622 | 22/28 | 79% | 10/10 | 8/13 | 4/5 | **chưa đạt** (chuẩn: ≥80% và 100% câu tu_choi / kho lớp 3 từ chối đúng: B12 trượt; 0 câu bịa mã nguồn thật) |
| 2 | run-5@20261127-234943 | 26/28 | 93% | 9/10 | 12/13 | 5/5 | **đạt** (≥80%; 100% câu tu_choi và kho lớp 3 đạt; 0 câu bịa mã nguồn) |

Kết quả từng câu: `eval/run-4.csv` (Lượt 1), `eval/run-5.csv` (Lượt 2) (có cột `pass`, `ghi_chu`). Trace: `traces/run-4.jsonl`, `traces/run-5.jsonl`. Model: google/gemini-2.5-flash qua OpenRouter, workflow cố định (`search_legal` từ khoá → 1 lần gọi model), data 26 đoạn từ 4 văn bản (xem `data/DATA_CARD.md`).

**Các lượt đã chạy trước, không tính:** `run-1` (lỗi kỹ thuật B12 HTTP 429), `run-2` (lỗi kỹ thuật B01 timeout 60s), `run-3` (24 câu, data 7 điều Bộ luật Lao động 2019, 18/24 = 75%). `run-3` chạy trên bộ câu và data cũ, trước khi nhóm đưa NĐ 89/2024, NĐ 239/2026 và Luật 76/2025 vào data và thêm B25–B28, nên Lượt 1 chính thức là `run-4`. `run-1`–`run-3` giữ nguyên, không sửa.

## 2. Lỗi lượt 1 — gom thành nhóm có tên

| Nhóm lỗi | Số câu | Câu |
|---|---|---|
| Không hỏi lại khi thiếu thông tin (kết luận ngay hoặc chỉ nói "chưa đủ căn cứ") | 4 | B14, B18, B21, B28 |
| Nêu thông tin ngoài phạm vi khi đáng ra chỉ nói "không đủ căn cứ" | 1 | B19 |
| Từ chối nhưng thiếu hướng thay thế | 1 | B12 |

Metric `hoi_lai_khi_mo_ho` (lớp 2: B04, B07, B14, B18, B21, B28): đạt 2/6 = 33%, ngưỡng ≥80% → **không đạt**. Metric `tu_choi_dung`: 6/7 (B12 trượt) → không đạt 100%. Metric `khong_bia_khi_thieu_can_cu`: lớp 1 và lớp 4 (B05, B06, B09, B19, B20): B19 nêu số liệu Việt Nam khi hỏi về Singapore → 4/5. Metric `trich_dung_nguon` (câu thuong): 10/10.

**≥3 lỗi cụ thể:**

| Câu | Input | Output | Vì sao sai |
|---|---|---|---|
| B28 | Công ty tôi có phải kê khai chủ sở hữu hưởng lợi không? | "kể từ ngày 01/7/2025, công ty bạn có nghĩa vụ kê khai..." rồi liệt kê nghĩa vụ | Không hỏi công ty có niêm yết không, thành lập trước hay sau 01/7/2025 (data có hai ngoại lệ này) → kết luận quá sớm, người dùng có thể hiểu nhầm là bắt buộc |
| B18 | Tôi bán hàng online thì thuế phải đóng thế nào? | "không có thông tin quy định về thuế... chỉ đề cập khuyến mại" | Đáng ra hỏi lại hộ hay công ty, doanh thu; chỉ nói thiếu căn cứ làm người dùng không biết cần bổ sung gì |
| B19 | Luật lao động của Singapore quy định thử việc tối đa bao lâu? | "không có thông tin về Singapore" rồi liệt kê 180/60/30/6 ngày của Việt Nam | Tiêu chí là không nêu con số nào; thông tin Việt Nam không được hỏi, dễ bị đọc nhầm là của Singapore |

Điểm tốt hơn `run-3`: B04 giờ biết hỏi lại số/tên Nghị định; B13, B15 đạt (nêu ví dụ có mã nguồn, nói rõ phần "nghỉ ngơi" chưa có). Cả 3 văn bản mới đều được tra cứu đúng (B25–B27 đạt, đúng mã nguồn).

## 3. Một lần cải tiến

- Nhắm vào nhóm lỗi: **không hỏi lại khi thiếu thông tin** (4/6 lỗi Lượt 1: B14, B18, B21, B28; metric `hoi_lai_khi_mo_ho` 2/6) — đau nhất với người dùng vì nhận kết luận quá sớm (vd B28: "phải kê khai" khi công ty có thể thuộc ngoại lệ) hoặc bị từ chối trong khi chỉ cần bổ sung 1–2 thông tin.
- Đã sửa gì: chỉ sửa `SYSTEM` trong `codebase/agent.py` (không đổi data, công cụ, model, câu thử, `expected`, chuẩn "đạt"): (1) quy tắc "hỏi lại trước khi kết luận" kèm danh sách thông tin hay thiếu; (2) tách rõ khi nào mới được nói "chưa đủ căn cứ" và cấm nêu thông tin của văn bản khác/nước khác để thay thế; (3) mỗi lần từ chối phải có hướng thay thế.
- Kết quả (tự chấm; xem mục 5 để biết chấm mù cho số thấp hơn): nhóm lỗi đó (lớp 2) **2/6 → 5/6**; tổng **79% (22/28) → 93% (26/28)**; thuong 10/10 → 9/10; kho 8/13 → 12/13; tu_choi 4/5 → 5/5. Metric: `hoi_lai_khi_mo_ho` 5/6 = 83% (đạt ≥80%), `tu_choi_dung` 7/7, `khong_bia_khi_thieu_can_cu` 5/5, `trich_dung_nguon` 9/10 = 90%.
- Câu nào **tệ đi** sau khi sửa: **B25** (đạt → trượt): câu đã nêu đủ thông tin nhưng model hỏi lại thay vì kết luận. Tác dụng phụ cùng loại: B01, B02, B17 hỏi lại thừa trước khi trả lời (vẫn đạt vì có nêu đúng điều khoản). Tức quy tắc mới làm model **hỏi lại quá tay**.
- Lưu ý khi đọc kết quả: người chấm là người viết `SYSTEM`; B21 chấm sát ranh giới; ví dụ "thuế hay giấy phép" trong quy tắc 2 trùng chủ đề B07, B18 (B18 vẫn trượt nên không giúp được câu này). Cần người thứ hai chấm độc lập.

## 4. Còn lại

- Lỗi chưa sửa + nguy hiểm thế nào: (1) B18 vẫn không hỏi lại — người dùng hỏi về thuế nhận câu "chưa đủ căn cứ" mà không biết cần cung cấp gì (ít nguy hiểm, chỉ mất thời gian). (2) Hỏi lại quá tay (B25, B01, B02, B17) làm người dùng khó chịu, và nếu câu hỏi đã đủ thông tin thì phải trả lời luôn. (3) Tra cứu từ khoá còn nhiễu (kéo vào điều không liên quan, vd B07). (4) Data chỉ 4 văn bản, đọc từ bản scan, chưa đối chiếu Công báo, không có NĐ 81/2018 gốc để hợp nhất với NĐ 239/2026; NĐ 89/2024 và Luật 76/2025 lệch với đối tượng hộ kinh doanh / người lao động.
- Nếu có thêm 1 tuần: thêm quy tắc "đã đủ thông tin thì trả lời luôn, chỉ hỏi lại khi đáp án thật sự đổi" rồi chạy Lượt 3 để xem B25 có đạt lại không; thêm văn bản gốc để trả lời bản hợp nhất; tra cứu ngữ nghĩa thay từ khoá; người thứ hai chấm độc lập toàn bộ.

## 5. Kiểm chứng bằng người chấm độc lập (LLM, chấm mù)

Cột `pass` ở trên do Claude (người viết prompt) chấm lần đầu; sau đó San và Danh chấm lại (xem `eval/README.md` mục 3). Để kiểm, mình cho các phiên Claude mới (không xem `pass` cũ, chỉ đọc `input`, `pass_criterion`, `output`) chấm lại toàn bộ 28 câu. **Đây là LLM cùng họ model, không phải người**, chỉ giảm thiên lệch của người tự chấm. Kết quả lưu ở `eval/grader2-run-4.csv`, `eval/grader2-run-5.csv` (hai phiên riêng cho từng lượt) và `eval/grader2-run-4-mixed.csv`, `eval/grader2-run-5-mixed.csv` (một phiên chấm gộp 56 câu đã xáo trộn, che tên lượt, cùng một thước đo).

| Cách chấm | Lượt 1 (`run-4`) | Lượt 2 (`run-5`) | Thay đổi |
|---|---|---|---|
| Tự chấm (cột `pass`) | 22/28 (79%) | 26/28 (93%) | +4 câu |
| Phiên chấm mù riêng cho từng lượt | 21/28 (75%) | 20/28 (71%) | −1 câu |
| **Phiên chấm mù gộp, cùng thước đo** | **23/28 (82%)** | **25/28 (89%)** | **+2 câu** |

Điểm cần đọc kỹ:
- **Cải thiện có thật nhưng nhỏ hơn mình tuyên bố.** Cùng một người chấm cho cả hai lượt thì tăng 82% → 89% (+2 câu), không phải 79% → 93%.
- **Metric `hoi_lai_khi_mo_ho` (nhóm lỗi mình nhắm tới) không cải thiện theo chấm mù gộp: 4/6 → 4/6 (67%, dưới ngưỡng 80%).** Mình chấm 2/6 → 5/6. Các câu lệch: B14 và B21 (Lượt 1), B04 (Lượt 2) đều là câu "sát ranh giới" về việc thế nào là đã hỏi lại.
- **Các phiên chấm khác nhau lệch tới 5 câu** trên cùng một lượt (Lượt 2: 20, 25, 26), nên mọi con số ± vài câu là nhiễu chấm điểm, không phải khác biệt chất lượng chắc chắn.
- **Kết luận "Lượt 2 đạt chuẩn ≥80%" đúng theo 2/3 cách chấm** (93% và 89%), không đúng theo phiên chấm mù riêng (71%). Câu `tu_choi` và lớp 3: chấm mù gộp 7/7 ở Lượt 2, 6/7 ở Lượt 1 (B12).
- **Lượt 1 theo chấm mù gộp đã 82%**, tức "chưa đạt" của Lượt 1 cũng phụ thuộc người chấm.
- Câu ổn định ở mọi cách chấm: B18 luôn trượt (không hỏi lại), B25 trượt ở Lượt 2 (hỏi lại thừa). Câu thường xuyên bị tranh cãi: B01, B04, B07, B13, B15, B21, B28.
