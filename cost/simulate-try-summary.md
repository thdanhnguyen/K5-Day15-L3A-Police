# Tóm tắt mô phỏng simulate-try@20261127-234010

Do `python run.py simulate` sinh ra — không sửa tay. Chép bảng sang `cost/cost-estimate.md`.

| Persona | Số phiên mô phỏng | Lượt hỏi / phiên | Token vào / phiên | Token ra / phiên | Gọi model / phiên | Gọi công cụ / phiên |
|---|---:|---:|---:|---:|---:|---:|
| dung_it | 5 | 1 | 1340 | 220 | 1.0 | 1.0 |
| dung_vua | 5 | 2 | 2460 | 583 | 2.0 | 2.0 |
| dung_nhieu | 0 | 3 | — | — | — | — |

Tỉ lệ đạt dùng để tính: 22/28 (79%) — lượt run-4@20261127-233622

- Tự chọn: lượt run-N mới nhất đã chấm xong, chạy bằng đúng model đang đo (run-4.csv). Muốn dùng lượt khác (vd lượt 2): thêm `--rate-from eval/run-2.csv`.

| Model (giá) | Chi phí / phiên | Chi phí / task thành công | Chi phí / câu hỏi đạt | Chi phí / tháng — thấp (30 người) | Chi phí / tháng — cơ sở (100 người) | Chi phí / tháng — cao (300 người) | Chi phí / người / tháng (cơ sở) |
|---|---:|---:|---:|---:|---:|---:|---:|
| google/gemini-2.5-flash (vào 0.3 · ra 2.5 $/1M) | $0.0016 | $0.0020 | $0.0013 | $0.1491 | $0.4970 | $1.49 | $0.0050 |
| google/gemini-2.5-pro (vào 1.25 · ra 10.0 $/1M) | $0.0064 | $0.0081 | $0.0054 | $0.6053 | $2.02 | $6.05 | $0.0202 |

- Chi phí / task thành công = chi phí / phiên ÷ tỉ lệ đạt. Chi phí / câu hỏi đạt = chi phí / phiên ÷ số lượt hỏi trung bình mỗi phiên (1.5) ÷ tỉ lệ đạt — tỉ lệ đạt đo theo từng câu thử.
- Token đo trên model: google/gemini-2.5-flash. Giá tính theo từng model trong bảng — model khác bộ tách token thì số token thật có thể lệch; ghi rõ "đo trên model X, tính giá model Y" trong cost/cost-estimate.md.
- Phiên lỗi (không tính vào trung bình): 0/10.
