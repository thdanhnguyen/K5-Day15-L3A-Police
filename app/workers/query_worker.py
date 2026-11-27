import os
import sys
from pathlib import Path
from dotenv import load_dotenv

# Thêm thư mục gốc của dự án vào sys.path
ROOT_DIR = Path(__file__).resolve().parent.parent.parent
if str(ROOT_DIR) not in sys.path:
    sys.path.insert(0, str(ROOT_DIR))

# Nạp file .env cho Query Worker
load_dotenv(ROOT_DIR / ".env")

# Vô hiệu hóa Xet và HF Transfer để đảm bảo kết nối ổn định
os.environ["HF_HUB_DISABLE_XET"] = "1"
os.environ["HF_HUB_ENABLE_HF_TRANSFER"] = "0"

import requests
from celery import Celery
from celery.utils.log import get_task_logger
from app.schemas.chat_schema import MessageItem

REDIS_URL = os.getenv("REDIS_URL", "redis://localhost:6379/0")

celery_query_app = Celery("legal_query_tasks", broker=REDIS_URL, backend=REDIS_URL)

celery_query_app.conf.update(
    task_serializer="json",
    result_serializer="json",
    accept_content=["json"],
    task_acks_late=True,
    worker_prefetch_multiplier=1,
    # queue cho chat
    task_default_queue="chat_queries"
)

logger = get_task_logger(__name__)
_retrieval_pipeline = None
_graph_retriever = None
_answer_generator = None

def get_graph_retriever():
    global _graph_retriever
    if _graph_retriever is None:
        from app.services.graph_retriever import LegalGraphRetriever
        _graph_retriever = LegalGraphRetriever()
    return _graph_retriever

def get_answer_generator():
    global _answer_generator
    if _answer_generator is None:
        from app.services.generator import LegalAnswerGenerator
        _answer_generator = LegalAnswerGenerator()
    return _answer_generator

def get_retrieval_pipeline():
    global _retrieval_pipeline
    if _retrieval_pipeline is None:
        logger.info("[CHAT QUEUE] Khởi tạo LegalRetrievalPipeline trong Query Worker...")
        from app.retrieval_pipeline import LegalRetrievalPipeline
        _retrieval_pipeline = LegalRetrievalPipeline()
    return _retrieval_pipeline

def send_webhook_notification(webhook_url: str, payload: dict):
    try:
        requests.post(webhook_url, json=payload, headers={"Content-Type": "application/json"}, timeout=10)
    except Exception as e:
        logger.error(f"[CHAT QUEUE] Gửi Webhook tới {webhook_url} thất bại: {str(e)}")


@celery_query_app.task(bind=True, name="process_legal_query_task")
def process_legal_query_task(
    self, 
    user_query: str, 
    history: list = None, 
    session_id: str = None, 
    webhook_url: str = None
) -> dict:
    task_id = self.request.id
    logger.info(f"[CHAT QUEUE] Xử lý câu hỏi (Task ID: {task_id}): {user_query}")
    
    task_logs = []

    def emit_progress(step: str, message: str, percent: int = 0):
        from datetime import datetime
        log_line = f"[{datetime.now().strftime('%H:%M:%S')}] {message}"
        task_logs.append(log_line)
        logger.info(f"[{task_id}][{step}] {message}")
        self.update_state(
            state="PROCESSING",
            meta={
                "step": step,
                "message": message,
                "percent": percent,
                "logs": task_logs
            }
        )
        if webhook_url:
            send_webhook_notification(webhook_url, {
                "event": "query.progress",
                "task_id": task_id,
                "session_id": session_id,
                "step": step,
                "message": message,
                "percent": percent,
                "logs": task_logs
            })

    try:
        pipeline = get_retrieval_pipeline()
        history_items = [MessageItem(**item) for item in (history or [])]
        clean_query = user_query.strip()

        # Phân tích ý định và độ phức tạp
        emit_progress("ANALYZING", "Đang phân tích ý định và đánh giá độ phức tạp với Jev / Router...", 15)
        analysis = pipeline.analyzer.analyze(clean_query)
        emit_progress("ANALYZED", f"Phân loại ý định: {analysis.get('intent', 'UNKNOWN')} | Mức độ phức tạp: {analysis.get('complexity', 'NONE')}", 25)

        # Thoát sớm nếu là chào hỏi hoặc câu hỏi ngoài phạm vi
        if not analysis.get("needs_retrieval"):
            emit_progress("GENERATING", "Câu hỏi thuộc diện chào hỏi hoặc ngoài phạm vi, đang tạo phản hồi trực tiếp...", 75)
            generator = get_answer_generator()
            casual_reply = generator.generate_casual(query=clean_query, history=history_items)
            emit_progress("COMPLETED", "Đã tạo câu trả lời hoàn tất.", 100)
            
            payload = {
                "event": "query.completed",
                "task_id": task_id,
                "session_id": session_id,
                "status": "success",
                "data": {
                    "answer": casual_reply,
                    "intent": analysis.get("intent", "GREETING"),
                    "complexity": "NONE",
                    "search_query": None,
                    "references": [],
                    "graph_warnings": [],
                    "logs": task_logs
                }
            }
            if webhook_url:
                send_webhook_notification(webhook_url, payload)
            return payload

        # Viết lại câu hỏi và chuẩn hóa thuật ngữ
        emit_progress("REWRITING", "Đang chuẩn hóa thuật ngữ và mở rộng từ khóa tìm kiếm...", 35)
        history_context = pipeline.memory_handler.format_history_for_rewriter(history_items)
        rewrite_result = pipeline.rewriter.rewrite(query=clean_query, history_context=history_context)
        final_query = rewrite_result.get("final_search_query", clean_query)
        emit_progress("REWRITTEN", f"Truy vấn chuẩn hóa: \"{final_query}\"", 45)

        # Tìm kiếm ứng viên từ Elasticsearch (BGE-M3)
        emit_progress("RETRIEVING", "Đang tìm kiếm ứng viên điều luật từ Elasticsearch (BGE-M3 1024-dim)...", 55)
        candidates = pipeline.es_indexer.search_candidates(query=final_query, top_k=pipeline.retrieve_top_k)
        emit_progress("RETRIEVED", f"Elasticsearch: Đã tìm thấy {len(candidates)} ứng viên điều luật sơ bộ.", 65)

        # Rerank với Cross-Encoder
        emit_progress("RERANKING", f"Đang chấm điểm và xếp hạng lại (Cross-Encoder) {len(candidates)} ứng viên...", 75)
        reranked_results = pipeline.reranker.rerank(
            query=final_query,
            candidates=candidates,
            top_k=pipeline.rerank_top_k
        )

        final_chunks = [
            {
                "chunk_id": hit["_source"].get("chunk_id"),
                "doc_name": hit["_source"].get("doc_name"),
                "article_id": hit["_source"].get("article_id"),
                "article_title": hit["_source"].get("article_title", ""),
                "rerank_score": round(hit.get("rerank_score", 0.0), 4),
                "enriched_context": hit["_source"].get("enriched_context"),
                "content": hit["_source"].get("content", "")
            }
            for hit in reranked_results
        ]
        emit_progress("RERANKED", f"Reranker: Chọn lọc {len(final_chunks)} điều khoản có điểm phù hợp cao nhất.", 80)

        # Tra cứu Đồ thị tri thức (NebulaGraph)
        emit_progress("GRAPH_RETRIEVING", "Đang truy vấn Đồ thị NebulaGraph để kiểm tra hiệu lực và quan hệ viện dẫn...", 85)
        graph_retriever = get_graph_retriever()
        graph_data = graph_retriever.retrieve_subgraph(final_chunks)
        warning_count = len(graph_data.get("validity_warnings", []))
        emit_progress("GRAPH_RETRIEVED", f"NebulaGraph: Kiểm tra đồ thị hoàn tất ({warning_count} cảnh báo hiệu lực).", 90)

        # Sinh câu trả lời qua LLM
        emit_progress("GENERATING", f"Đang tổng hợp câu trả lời tư vấn pháp lý hoàn chỉnh ({analysis.get('complexity', 'SIMPLE')})...", 95)
        generator = get_answer_generator()
        final_answer = generator.generate(
            query=clean_query,
            complexity=analysis.get("complexity", "SIMPLE"),
            retrieved_chunks=final_chunks,
            graph_context=graph_data.get("formatted_context", ""),
            history=history_items
        )

        # Hoàn tất tác vụ
        emit_progress("COMPLETED", "Hoàn tất truy vấn và tổng hợp phản hồi.", 100)
        payload = {
            "event": "query.completed",
            "task_id": task_id,
            "session_id": session_id,
            "status": "success",
            "data": {
                "answer": final_answer,
                "intent": analysis.get("intent", "LEGAL_QUERY"),
                "complexity": analysis.get("complexity", "SIMPLE"),
                "search_query": final_query,
                "references": final_chunks,
                "graph_warnings": graph_data.get("validity_warnings", []),
                "logs": task_logs
            }
        }
        if webhook_url:
            send_webhook_notification(webhook_url, payload)

        return payload

    except Exception as e:
        logger.error(f"[CHAT QUEUE] Lỗi xử lý Task {task_id}: {str(e)}")
        error_payload = {
            "event": "query.failed",
            "task_id": task_id,
            "session_id": session_id,
            "status": "error",
            "error": str(e),
            "logs": task_logs
        }
        if webhook_url:
            send_webhook_notification(webhook_url, error_payload)
        raise e


@celery_query_app.task(name="evaluate_single_query_task")
def evaluate_single_query_task(question: str, enable_ai_generator: bool = False) -> dict:
    """Chạy 1 câu hỏi benchmark dùng chung Retrieval Pipeline singleton trong Query Worker"""
    pipeline = get_retrieval_pipeline()
    pipe_out = pipeline.run(user_query=question)

    retrieved_chunks = pipe_out.get("retrieved_chunks", [])
    graph_warnings = pipe_out.get("graph_warnings", [])
    graph_relations = pipe_out.get("graph_relations", [])
    graph_context = pipe_out.get("graph_context", "")
    search_query = pipe_out.get("final_search_query", "") or ""

    ai_answer = ""
    if enable_ai_generator:
        generator = get_answer_generator()
        ai_answer = generator.generate(
            query=question,
            complexity=pipe_out.get("complexity", "SIMPLE"),
            retrieved_chunks=retrieved_chunks,
            graph_context=graph_context
        )

    return {
        "retrieved_chunks": retrieved_chunks,
        "graph_warnings": graph_warnings,
        "graph_relations": graph_relations,
        "graph_context": graph_context,
        "search_query": search_query,
        "ai_answer": ai_answer
    }
