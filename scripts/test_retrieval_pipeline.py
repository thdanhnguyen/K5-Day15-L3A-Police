from app.schemas.chat_schema import MessageItem
from app.retrieval_pipeline import LegalRetrievalPipeline
import torch
torch.cuda.is_available = lambda: False

if __name__ == "__main__":
    pipeline = LegalRetrievalPipeline()

    # Giả lập lịch sử chat người dùng gửi từ Backend sang
    mock_history = [
        MessageItem(role="user", content="Mức xử phạt vượt đèn đỏ đối với xe máy là bao nhiêu?"),
        MessageItem(role="assistant", content="Theo Nghị định 100/2019/NĐ-CP, mức xử phạt xe máy vượt đèn đỏ từ 800.000 đến 1.000.000 đồng.")
    ]

    # Câu hỏi nối tiếp phụ thuộc ngữ cảnh
    test_query = "Thế còn đối với ô tô thì phạt bao nhiêu tiền vậy bạn?"

    print(f"TRUY VẤN: {test_query}")

    result = pipeline.run(user_query=test_query, history=mock_history)

    print(f"1. Ý định        : {result['intent']} | Độ phức tạp: {result['complexity']}")
    print(f"2. Query gốc     : {result['rewrite_metadata']['original_query']}")
    print(f"3. Query sau sửa : {result['final_search_query']}")
    print(f"4. Số chunk ES   : {result['total_candidates']} chunks")
    print(f"5. Top {len(result['retrieved_chunks'])} Chunks sau Rerank:")

    for idx, chunk in enumerate(result["retrieved_chunks"], 1):
        print(f"   [{idx}] Điểm Rerank: {chunk['rerank_score']} | {chunk['doc_name']} ({chunk['article_id']})")
        print(f"       Nội dung: {chunk['enriched_context']}...")