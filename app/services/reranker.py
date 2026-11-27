import os
import torch
from typing import List, Dict, Any, Optional
from FlagEmbedding import FlagReranker

DEFAULT_RERANKER_MODEL = "app/models/bge-reranker-v2-m3"


class LegalReranker:
    def __init__(
        self,
        model_name_or_path: str = DEFAULT_RERANKER_MODEL,
        use_fp16: bool = True,
        device: Optional[str] = None
    ):
        if device is None:
            self.device = "cuda" if torch.cuda.is_available() else "cpu"
        else:
            self.device = device

        # CPU không hỗ trợ FP16 thuần của PyTorch
        is_fp16 = use_fp16 and (self.device == "cuda")

        print(f"Đang nạp Reranker [{model_name_or_path}] trên thiết bị: {self.device.upper()} (FP16={is_fp16})...")
        self.reranker = FlagReranker(
            model_name_or_path,
            use_fp16=is_fp16,
            device=self.device
        )
        print("Reranker đã sẵn sàng!")

    def rerank(
        self,
        query: str,
        candidates: List[Dict[str, Any]],
        top_k: int = 5,
        score_threshold: Optional[float] = None
    ) -> List[Dict[str, Any]]:
        """
        Chấm điểm lại danh sách ứng viên (candidates) lấy về từ Elasticsearch.
        
        :param query: Câu hỏi đã qua tinh chỉnh (final_search_query từ Rewriter)
        :param candidates: Danh sách hits từ Elasticsearch (_source chứa enriched_context/content)
        :param top_k: Số lượng văn bản phù hợp nhất cần giữ lại
        :param score_threshold: Ngưỡng điểm tối thiểu để giữ lại chunk (ví dụ: > 0.0 hoặc > -2.0)
        :return: Danh sách candidates đã sắp xếp kèm trường 'rerank_score'
        """
        if not candidates:
            return []

        # Chuẩn bị các cặp (Query, Passage)
        # Ưu tiên lấy 'enriched_context' (đã kèm breadcrumb Điều/Khoản), nếu không có thì lấy 'content'
        pairs = []
        for doc in candidates:
            source = doc.get("_source", doc)
            passage = source.get("enriched_context") or source.get("content", "")
            pairs.append([query, passage])

        # Chạy Cross-Encoder tính toán ma trận tương đồng
        # compute_score trả về float (nếu 1 pair) hoặc list[float]
        scores = self.reranker.compute_score(pairs, batch_size=16, max_length=512, normalize=True)
        if isinstance(scores, float):
            scores = [scores]

        # Gắn điểm rerank_score vào từng document
        reranked_docs = []
        for idx, score in enumerate(scores):
            doc_item = candidates[idx].copy()
            doc_item["rerank_score"] = float(score)
            
            # Lọc theo ngưỡng nếu có cấu hình
            if score_threshold is not None and score < score_threshold:
                continue
                
            reranked_docs.append(doc_item)

        # Sắp xếp giảm dần theo điểm Rerank và cắt top_k
        reranked_docs.sort(key=lambda x: x["rerank_score"], reverse=True)
        return reranked_docs[:top_k]


if __name__ == "__main__":
    reranker = LegalReranker(device="cpu")

    test_query = "Thời hạn người lao động phải báo trước khi đơn phương chấm dứt hợp đồng xác định thời hạn"

    # Giả lập 3 kết quả thô trả về từ Elasticsearch
    sample_candidates = [
        {
            "_id": "chunk_doc_01",
            "_source": {
                "doc_name": "BO_LUAT_LAO_DONG_2019.pdf",
                "article_id": "Điều 35",
                "enriched_context": "Văn bản: Bộ luật Lao động 2019 > Điều 35: Quyền đơn phương chấm dứt hợp đồng lao động của người lao động. 1. Người lao động có quyền đơn phương chấm dứt hợp đồng lao động nhưng phải báo trước cho người sử dụng lao động: a) Ít nhất 30 ngày nếu làm việc theo hợp đồng lao động xác định thời hạn có thời hạn từ 12 tháng đến 36 tháng; b) Ít nhất 03 ngày làm việc nếu làm việc theo hợp đồng lao động xác định thời hạn có thời hạn dưới 12 tháng."
            }
        },
        {
            "_id": "chunk_doc_02",
            "_source": {
                "doc_name": "BO_LUAT_LAO_DONG_2019.pdf",
                "article_id": "Điều 112",
                "enriched_context": "Văn bản: Bộ luật Lao động 2019 > Điều 112: Nghỉ lễ, tết. 1. Người lao động được nghỉ làm việc, hưởng nguyên lương trong những ngày lễ, tết sau đây: Tết Dương lịch 01 ngày; Tết Âm lịch 05 ngày; Ngày Chiến thắng 01 ngày."
            }
        },
        {
            "_id": "chunk_doc_03",
            "_source": {
                "doc_name": "LUAT_BAO_HIEM_XA_HOI.pdf",
                "article_id": "Điều 31",
                "enriched_context": "Văn bản: Luật Bảo hiểm xã hội > Điều 31: Điều kiện hưởng chế độ thai sản. Lao động nữ sinh con phải đóng bảo hiểm xã hội từ đủ 06 tháng trở lên trong thời gian 12 tháng trước khi sinh con."
            }
        }
    ]

    print("KIỂM THỬ BGE-RERANKER-V2-M3")

    results = reranker.rerank(
        query=test_query,
        candidates=sample_candidates,
        top_k=2,
        score_threshold=0.1
    )

    for i, res in enumerate(results, 1):
        src = res["_source"]
        print(f"\nTop {i} [Score: {res['rerank_score']:.4f}]:")
        print(f" -> Văn bản: {src['doc_name']} - {src['article_id']}")
        print(f" -> Nội dung: {src['enriched_context'][:120]}...")