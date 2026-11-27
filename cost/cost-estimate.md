# Chi phí khi dùng thật

> Điền ở guide bước 4.2, nộp ở CP4 14:30 Thứ Bảy 28/11. Ôn lại: ngày 13, ngày 1, ngày 14 · lab ngày 13, lab ngày 14. Chấm ở rubric R6.
> Số **không điền tay**: điền `cost/personas.yaml` → `python run.py simulate` → chép bảng trong `cost/simulate-N-summary.md` vào đây.
> Lúc build dùng gói miễn phí vẫn tính theo **giá gói trả phí** — đây là chi phí cho lúc đưa vào dùng thật.

## 1. Đầu vào

- **Persona** (`cost/personas.yaml`): 3 kiểu. `dung_it` 50% (1 phiên/người/tháng, 1 lượt/phiên), `dung_vua` 30% (3 phiên, 2 lượt), `dung_nhieu` 20% (8 phiên, 3 lượt). Nguồn: chỉ P3 nói tra cứu ≥1 lần trong tháng qua; P1, P2 không nhớ số lần; còn lại **(tự ước tính)**.
- **Số người dùng thật** 3 kịch bản: thấp 30 · cơ sở 100 · cao 300. Nguồn: **(tự ước tính)**, cơ sở 100 người khớp `spec.md` §2, thấp và cao là 0,3 lần và 3 lần. Chưa có khảo sát quy mô.
- **Giá** 2 mức model, USD / 1 triệu token: `google/gemini-2.5-flash` vào 0,30 · ra 2,50; `google/gemini-2.5-pro` vào 1,25 · ra 10,00. Nguồn: trang giá Google (https://ai.google.dev/gemini-api/docs/pricing), **đã đối chiếu ngày 28/11/2026** (repo không có `further-reading/model-prices.md`). Lưu ý: giá là giá gói trả phí tiêu chuẩn; chạy qua OpenRouter có thể có phí nền tảng riêng, chưa tính.
- **Tỉ lệ đạt** dùng để tính: 26/28 (93%) — lượt `run-5` (lượt 2)
- Đo token trên model `google/gemini-2.5-flash` (qua OpenRouter), tính giá model `google/gemini-2.5-flash` và `google/gemini-2.5-pro`. Số token của Pro là suy từ token đo trên Flash, thực tế có thể lệch vì mỗi hãng tách token khác nhau.

## 2. Kết quả mô phỏng

Lượt mô phỏng: `cost/simulate-1.csv` · run ID `simulate-1@20261127-235938` · 50 phiên · seed 42 · 0 phiên lỗi · mỗi lượt hỏi lấy ngẫu nhiên một câu trong `eval/benchmark.csv`.

| Persona | Số phiên | Lượt hỏi / phiên | Token vào / phiên | Token ra / phiên |
|---|---:|---:|---:|---:|
| dung_it | 24 | 1 | 1564 | 234 |
| dung_vua | 17 | 2 | 3061 | 407 |
| dung_nhieu | 9 | 3 | 4509 | 583 |

| Model | Chi phí / phiên | Chi phí / task thành công | / tháng — thấp (30 người) | / tháng — cơ sở (100 người) | / tháng — cao (300 người) | / người / tháng (cơ sở) |
|---|---:|---:|---:|---:|---:|---:|
| google/gemini-2.5-flash | $0.0017 | $0.0018 | $0.20 | $0.68 | $2.03 | $0.0068 |
| google/gemini-2.5-pro | $0.0068 | $0.0073 | $0.83 | $2.76 | $8.28 | $0.0276 |

Chi phí / task thành công = chi phí trung bình mỗi phiên ÷ tỉ lệ đạt (93%) — **không coi như đạt 100%**.

## 3. So với impact

- Impact / người / tháng (`spec.md` §2): 24.000 phút / 100 người = **240 phút (4 giờ) / người / tháng** *(tự ước tính: 100 người × 2 lần × 120 phút)*.
- Chi phí / người / tháng (cơ sở, Flash): **$0,0068** (Pro: $0,0276).
- **Kết luận một dòng — đáng làm không:** Chi phí model dưới 1 USD / tháng cho 100 người (Flash) so với khoảng 4 giờ tra cứu được tiết kiệm, nên tiền model không phải rào cản và **đáng làm tiếp (iterate)**; điều kiện là chất lượng, vì 93% vẫn còn câu sai trong lĩnh vực pháp lý, và impact và quy mô người dùng đều là *(tự ước tính)*.

## 4. Giới hạn và điều chưa tính

- **Chưa tính chi phí ngoài model:** hosting, lưu trữ, nhân công kiểm tra và cập nhật văn bản luật khi bị sửa đổi. Đây có thể lớn hơn tiền model nhiều lần.
- Mô phỏng dùng câu hỏi lấy từ bộ câu thử, tức câu nhóm tự viết, không phải câu hỏi thật của người dùng; người dùng thật có thể hỏi dài hơn hoặc nhiều lượt hơn.
- Độ nhạy: đổi Flash sang Pro tăng chi phí khoảng 4 lần (từ $0,68 lên $2,76 mỗi tháng cho 100 người), vẫn nhỏ. Mình chưa đo nếu Pro đạt tỉ lệ cao hơn thì chi phí / task thành công đổi thế nào, vì chưa chạy `eval` bằng Pro.
- Giá model đã đối chiếu với trang giá Google ngày 28/11/2026; giá có thể thay đổi, và chưa tính phí nền tảng OpenRouter (nếu có).
