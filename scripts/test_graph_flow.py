from app.core.nebula_client import NebulaGraphManager
from app.services.graph_retriever import LegalGraphRetriever

# Chèn thử dữ liệu mẫu vào NebulaGraph
db = NebulaGraphManager.get_instance()
setup_ngql = """
INSERT VERTEX LegalArticle(doc_id, title) VALUES 
"ND100_Dieu_5":("ND100", "Xử phạt ô tô"),
"ND123_Dieu_2":("ND123", "Sửa đổi ND100");

INSERT EDGE AMENDS(detail) VALUES "ND123_Dieu_2" -> "ND100_Dieu_5":("Tăng mức phạt tiền đối với hành vi vượt đèn đỏ");
"""
db.execute_query(setup_ngql)

# Giả lập Chunks sau bước Rerank
mock_reranked_chunks = [
    {
        "chunk_id": "c1",
        "doc_name": "ND100.pdf",
        "article_id": "Dieu_5",
        "rerank_score": 0.89
    }
]

# Chạy Retriever
retriever = LegalGraphRetriever()
graph_context = retriever.retrieve_subgraph(mock_reranked_chunks)

print(graph_context["formatted_context"])