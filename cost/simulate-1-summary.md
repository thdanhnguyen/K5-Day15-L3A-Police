# Tóm tắt mô phỏng simulate-1@20261127-235938

Do `python run.py simulate` sinh ra — không sửa tay. Chép bảng sang `cost/cost-estimate.md`.

| Persona | Số phiên mô phỏng | Lượt hỏi / phiên | Token vào / phiên | Token ra / phiên | Gọi model / phiên | Gọi công cụ / phiên |
|---|---:|---:|---:|---:|---:|---:|
| dung_it | 24 | 1 | 1564 | 234 | 1.0 | 1.0 |
| dung_vua | 17 | 2 | 3061 | 407 | 2.0 | 2.0 |
| dung_nhieu | 9 | 3 | 4509 | 583 | 3.0 | 3.0 |

Tỉ lệ đạt dùng để tính: 26/28 (93%) — lượt run-5@20261127-234943

- Tự chọn: lượt run-N mới nhất đã chấm xong, chạy bằng đúng model đang đo (run-5.csv). Muốn dùng lượt khác (vd lượt 2): thêm `--rate-from eval/run-2.csv`.

| Model (giá) | Chi phí / phiên | Chi phí / task thành công | Chi phí / câu hỏi đạt | Chi phí / tháng — thấp (30 người) | Chi phí / tháng — cơ sở (100 người) | Chi phí / tháng — cao (300 người) | Chi phí / người / tháng (cơ sở) |
|---|---:|---:|---:|---:|---:|---:|---:|
| google/gemini-2.5-flash (vào 0.3 · ra 2.5 $/1M) | $0.0017 | $0.0018 | $0.0011 | $0.2029 | $0.6764 | $2.03 | $0.0068 |
| google/gemini-2.5-pro (vào 1.25 · ra 10.0 $/1M) | $0.0068 | $0.0073 | $0.0043 | $0.8278 | $2.76 | $8.28 | $0.0276 |

- Chi phí / task thành công = chi phí / phiên ÷ tỉ lệ đạt. Chi phí / câu hỏi đạt = chi phí / phiên ÷ số lượt hỏi trung bình mỗi phiên (1.7) ÷ tỉ lệ đạt — tỉ lệ đạt đo theo từng câu thử.
- Token đo trên model: google/gemini-2.5-flash. Giá tính theo từng model trong bảng — model khác bộ tách token thì số token thật có thể lệch; ghi rõ "đo trên model X, tính giá model Y" trong cost/cost-estimate.md.
- Phiên lỗi (không tính vào trung bình): 0/50.
