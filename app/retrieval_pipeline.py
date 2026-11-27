from typing import List, Dict, Any, Optional
from app.schemas.chat_schema import MessageItem
from app.services.short_memory_handler import ShortMemoryHandler
from app.services.query_analyzer import LegalQueryAnalyzer
from app.services.query_rewriter import LegalQueryRewriter
from app.services.indexer import LegalElasticIndexer
from app.services.reranker import LegalReranker
from app.services.graph_retriever import LegalGraphRetriever


class LegalRetrievalPipeline:
    def __init__(
        self,
        retrieve_top_k: int = 10,
        rerank_top_k: int = 5
    ):
        self.retrieve_top_k = retrieve_top_k
        self.rerank_top_k = rerank_top_k

        print("Đang khởi động Legal Retrieval Pipeline...")
        self.memory_handler = ShortMemoryHandler(max_history_turns=3)
        self.analyzer = LegalQueryAnalyzer()       # Dùng chung Qwen qua llm_engine
        self.rewriter = LegalQueryRewriter()       # Dùng chung Qwen qua llm_engine
        self.es_indexer = LegalElasticIndexer()     # Truy vấn BGE-M3 + Elasticsearch
        self.reranker = LegalReranker()
        self.graph_retriever = LegalGraphRetriever()
        print("Legal Retrieval Pipeline đã sẵn sàng vận hành!")

    def run(self, user_query: str, history: Optional[List[MessageItem]] = None) -> Dict[str, Any]:
        """
        Thực thi chuỗi xử lý câu hỏi:
        1. Phân loại ý định & độ phức tạp
        2. Lọc nhanh các câu chào hỏi / ngoài phạm vi / lỗi
        3. Chuẩn hóa context lịch sử và viết lại câu hỏi nếu cần
        4. Truy xuất Elasticsearch BGE-M3
        5. Chấm điểm liên quan sâu bằng Reranker (Cross-Encoder)
        """
        clean_query = user_query.strip()

        # Phân tích ý định câu hỏi (Intent & Complexity)
        analysis = self.analyzer.analyze(clean_query)

        # Kiểm tra điều kiện cần truy xuất cơ sở dữ liệu
        if not analysis["needs_retrieval"]:
            return {
                "step": "ANALYZER_EARLY_EXIT",
                "is_legal": False,
                "intent": analysis["intent"],
                "complexity": analysis["complexity"],
                "direct_response": analysis["direct_response"],
                "reason": analysis["reason"],
                "final_search_query": None,
                "retrieved_chunks": []
            }

        # Trích xuất lịch sử hội thoại và viết lại câu hỏi
        history_context = self.memory_handler.format_history_for_rewriter(history or [])
        rewrite_result = self.rewriter.rewrite(
            query=clean_query,
            history_context=history_context
        )
        final_query = rewrite_result["final_search_query"]

        # Tìm kiếm tập ứng viên ban đầu trong Elasticsearch
        candidates = self.es_indexer.search_candidates(
            query=final_query,
            top_k=self.retrieve_top_k 
        )

        if not candidates:
            return {
                "step": "NO_CANDIDATES_FOUND",
                "is_legal": True,
                "intent": analysis["intent"],
                "complexity": analysis["complexity"],
                "analysis_reason": analysis["reason"],
                "rewrite_metadata": rewrite_result,
                "final_search_query": final_query,
                "retrieved_chunks": []
            }

        # Chấm điểm và xếp hạng lại bằng BGE-Reranker-v2-m3
        reranked_results = self.reranker.rerank(
            query=final_query,
            candidates=candidates,
            top_k=self.rerank_top_k if analysis["complexity"]=="COMPLEX" else 3
        )

        # Định dạng danh sách chunks kết quả
        final_chunks = []
        for hit in reranked_results:
            source = hit.get("_source", {})
            final_chunks.append({
                "chunk_id": source.get("chunk_id"),
                "doc_name": source.get("doc_name"),
                "article_id": source.get("article_id"),
                "article_title": source.get("article_title", ""),
                "legal_rank": source.get("legal_rank"),
                "rerank_score": round(hit.get("rerank_score", 0.0), 4),
                "content": source.get("content", ""),
                "enriched_context": source.get("enriched_context")
            })

        graph_data = self.graph_retriever.retrieve_subgraph(final_chunks)

        return {
            "step": "RERANK_COMPLETED",
            "is_legal": True,
            "intent": analysis["intent"],
            "complexity": analysis["complexity"],
            "analysis_reason": analysis["reason"],
            "rewrite_metadata": rewrite_result,
            "final_search_query": final_query,
            "total_candidates": len(candidates),
            "retrieved_chunks": final_chunks,
            "graph_warnings": graph_data["validity_warnings"],
            "graph_relations": graph_data["legal_relations"],
            "graph_context": graph_data["formatted_context"]
        }