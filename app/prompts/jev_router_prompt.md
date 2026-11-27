# Cấu hình Phân loại Truy vấn (Jev System One Router)

## INTENT
### INSTRUCTIONS
Phân loại ý định của người dùng khi gửi câu hỏi vào hệ thống pháp luật Việt Nam.

### CRITERIA
- LEGAL_QUERY: Hỏi hoặc tra cứu về luật, thủ tục hành chính, mức xử phạt, quy định, quyền và nghĩa vụ pháp lý tại Việt Nam.
- GREETING: Lời chào hỏi, cảm ơn, giới thiệu, tạm biệt.
- OUT_OF_SCOPE: Hỏi về các chủ đề ngoài pháp luật như lập trình, thời tiết, giải toán, nấu ăn, đời sống thông thường.

## COMPLEXITY
### INSTRUCTIONS
Đánh giá mức độ phức tạp của câu hỏi pháp lý để điều phối tài nguyên xử lý.

### CRITERIA
- SIMPLE: Câu hỏi tra cứu trực diện một quy định, mức phạt, thời hạn, định nghĩa hoặc thẩm quyền của một cơ quan cụ thể.
- COMPLEX: Tình huống tranh chấp thực tế, chia di sản thừa kế, các vụ việc đan xen nhiều quan hệ pháp lý cần suy luận nhiều bước.
- NONE: Áp dụng nếu câu hỏi là chào hỏi (GREETING) hoặc ngoài phạm vi pháp luật (OUT_OF_SCOPE).

