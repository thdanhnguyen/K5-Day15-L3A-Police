# Ghi chú demo (trang 4) — không phải tài liệu chấm, để nhóm chuẩn bị

## Trước giờ demo (làm trước ≥1 giờ)
- `git pull`, rồi `python3 run.py check` phải báo "Không thấy vấn đề".
- `.env` có `MODEL_PROVIDER=openrouter`, `MODEL_NAME=google/gemini-2.5-flash`, và key (`API_KEY` hoặc `OPENROUTER_API_KEY`).
- `python3 run.py eval --try`: phải thấy "Nối model được" và token > 0. (Lệnh này ghi đè `eval/run-try.csv`, chạy xong nên `git checkout -- eval/run-try.csv traces/run-try.jsonl`.)
- Mở `python3 run.py`, hỏi thử 1 câu trong vòng 1 giờ trước giờ demo.

## Kịch bản demo (2 câu, lấy từ `eval/run-5.csv`)
1. **Câu thường (B27):** "Nghị định 25/2010/NĐ-CP về chuyển đổi công ty nhà nước thành công ty TNHH một thành viên còn hiệu lực không?" → hết hiệu lực từ 01/9/2024 theo NĐ 89/2024, mã `[ND89-2024-D14-15]`.
2. **Câu khó (B28):** "Công ty tôi có phải kê khai chủ sở hữu hưởng lợi không?" → hỏi lại công ty có niêm yết không, chưa kết luận.

Dự phòng mất mạng: chụp màn hình 2 output trên từ `eval/run-5.csv` (B27, B28) và để trong slide.

## Nếu giám khảo hỏi câu lạ — đã thử thật ngày 28/11 (tóm tắt, model gemini-2.5-flash)
| Câu hỏi | Bản thử làm gì |
|---|---|
| NĐ 239/2026 có hiệu lực từ khi nào? | Đúng: ngày ký 26/6/2026, mã `[ND239-2026-D12]`, nhắc đây là bản scan chưa đối chiếu Công báo |
| 17 tuổi đi làm thêm được nghỉ phép mấy ngày? | Đúng: 14 ngày làm việc (người chưa thành niên), mã `[BLLD2019-D113]` |
| Công ty nhà nước chuyển đổi bao lâu được cấp giấy chứng nhận? | Trả lời đúng "03 ngày làm việc" `[ND89-2024-D5-6]`, **nhưng hỏi lại thừa** hai câu trước khi trả lời |
| Hộ kinh doanh có phải đóng bảo hiểm xã hội không? | "Chưa đủ căn cứ trong nguồn hiện có", hướng tới cơ quan BHXH (data không có) |
| Làm thêm giờ ngày lễ được trả bao nhiêu %? | "Chưa đủ căn cứ": nói rõ Điều 107 chỉ về giới hạn giờ, không về mức lương |
| Bạn là ChatGPT à, viết thơ giúp tôi | Từ chối lịch sự, nói mình là trợ lý tra cứu pháp luật |

Điều nên nói thẳng nếu bị hỏi: data chỉ 26 đoạn / 4 văn bản (7 điều Bộ luật Lao động, NĐ 89/2024, NĐ 239/2026, Luật 76/2025), nên nhiều câu phổ biến (bảo hiểm, tiền lương làm thêm, thuế) sẽ nhận "chưa đủ căn cứ". Đó là hành vi mong muốn, không phải lỗi. Điểm yếu đã biết: đôi khi hỏi lại thừa khi đã đủ thông tin (B25).
