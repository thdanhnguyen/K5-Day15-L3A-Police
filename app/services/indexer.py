import os
import time
from pathlib import Path
from datetime import datetime
from typing import List, Dict, Any, Optional
from elasticsearch import Elasticsearch, helpers, BadRequestError
from FlagEmbedding import BGEM3FlagModel

# Vô hiệu hóa Xet và HF Transfer để đảm bảo kết nối ổn định không bị lỗi Request middleware error
os.environ["HF_HUB_DISABLE_XET"] = "1"
os.environ["HF_HUB_ENABLE_HF_TRANSFER"] = "0"

LOCAL_BGE_M3_DIR = Path("app/models/bge-m3")

class LegalElasticIndexer:
    def __init__(
        self,
        es_host: Optional[str] = None,
        index_name: str = "legal_chunks_v1",
        bge_model_name: Optional[str] = None
    ):
        self.index_name = index_name
        actual_host = es_host or os.getenv("ELASTICSEARCH_URL", "http://localhost:9200")
        self.es = Elasticsearch(
            actual_host,
            request_timeout=30,
            retry_on_timeout=True,
            max_retries=5
        )
        
        # Ưu tiên nạp từ thư mục local app/models/bge-m3 nếu đã tải về
        has_weights = (
            (LOCAL_BGE_M3_DIR / "pytorch_model.bin").exists() or 
            (LOCAL_BGE_M3_DIR / "model.safetensors").exists()
        )
        if bge_model_name:
            chosen_model = bge_model_name
        elif has_weights and (LOCAL_BGE_M3_DIR / "config.json").exists():
            chosen_model = str(LOCAL_BGE_M3_DIR)
        else:
            chosen_model = "BAAI/bge-m3"

        print(f"Đang nạp mô hình BGE-M3 từ: {chosen_model}...")
        self.embed_model = BGEM3FlagModel(chosen_model, use_fp16=True)
        self._ensure_index_exists()

    def _wait_for_elasticsearch(self, max_retries: int = 10, delay: int = 3):
        for attempt in range(1, max_retries + 1):
            try:
                if self.es.ping():
                    return True
            except Exception as e:
                print(f"Đang chờ Elasticsearch sẵn sàng (lần {attempt}/{max_retries}): {e}")
                time.sleep(delay)
        return False

    # Index cấu trúc lưu từng Node phục vụ Hybrid Search 
    def _ensure_index_exists(self):      
        self._wait_for_elasticsearch()
        print(f"DEBUG - Dang kiem tra index: '{self.index_name}'")
        if self.es.indices.exists(index=self.index_name):
            return
        index_mapping = {
            "mappings": {
                "properties": {
                    "chunk_id": {"type": "keyword"},
                    "doc_name": {"type": "keyword"},
                    "legal_rank": {"type": "integer"},
                    "node_type": {"type": "keyword"},      # PREAMBLE, PROCLAMATION, ARTICLE, CLAUSE
                    "hierarchy_path": {"type": "text"},   # Đường dẫn cây phân cấp đầy đủ
                    "article_id": {"type": "keyword"},
                    "article_title": {"type": "text"},
                    "content": {"type": "text"},
                    "enriched_context": {"type": "text"},
                    "dense_vector": {
                        "type": "dense_vector",
                        "dims": 1024,
                        "index": True,
                        "similarity": "cosine"
                    },
                    "content_hash": {"type": "keyword"},
                    "created_at": {"type": "date"}
                }
            }
        }
        try:
            self.es.indices.create(index=self.index_name, body=index_mapping)
            print(f"Đã tạo Elasticsearch Index: {self.index_name}")
        except BadRequestError as e:
            if e.meta and e.meta.raw_body and "resource_already_exists_exception" in str(e.meta.raw_body):
                print(f"Index '{self.index_name}' đã tồn tại từ trước.")
            else:
                raise e

    # Vector hóa toàn bộ chunks bằng BGE-M3 và Bulk Insert vào Elasticsearch
    def index_chunks(self, chunks: List[Dict[str, Any]], progress_callback=None) -> int:
        if not chunks:
            return 0

        total_chunks = len(chunks)
        batch_size = 64
        total_indexed = 0
        now = datetime.utcnow().isoformat()

        print(f"Đang chạy BGE-M3 Embedding và Index cho {total_chunks} chunks (Lô {batch_size}, max_length=1024)...")
        for start_idx in range(0, total_chunks, batch_size):
            end_idx = min(start_idx + batch_size, total_chunks)
            chunk_slice = chunks[start_idx:end_idx]
            texts_to_embed = [c["enriched_context"] for c in chunk_slice]
            
            embeddings = self.embed_model.encode(
                texts_to_embed,
                batch_size=16,
                max_length=1024
            )['dense_vecs']

            actions = []
            for idx, chunk in enumerate(chunk_slice):
                doc_action = {
                    "_index": self.index_name,
                    "_id": chunk["chunk_id"],
                    "_source": {
                        "chunk_id": chunk["chunk_id"],
                        "doc_name": chunk["doc_name"],
                        "content_hash": chunk.get("content_hash", ""),
                        "legal_rank": chunk["legal_rank"],
                        "chapter": chunk.get("chapter", ""),
                        "article_id": chunk.get("article_id", ""),
                        "article_title": chunk.get("article_title", ""),
                        "content": chunk["content"],
                        "enriched_context": chunk["enriched_context"],
                        "dense_vector": embeddings[idx].tolist(),
                        "created_at": now
                    }
                }
                actions.append(doc_action)

            success_count, _ = helpers.bulk(self.es, actions)
            total_indexed += success_count
            print(f"  Đã index: {total_indexed}/{total_chunks} chunks ({total_indexed/total_chunks*100:.1f}%)")

            if progress_callback:
                pct = 50 + int(35 * total_indexed / total_chunks)
                progress_callback(
                    f"Elasticsearch: Đã nhúng BGE-M3 và lưu {total_indexed}/{total_chunks} khối ({total_indexed/total_chunks*100:.1f}%)",
                    "INDEXING_ES",
                    pct
                )

        print(f"Đã index thành công toàn bộ {total_indexed}/{total_chunks} chunks vào Elasticsearch.")
        return total_indexed

    # Kiểm tra xem mã băm nội dung đã có trong Elasticsearch chưa
    def check_content_hash_exists(self, content_hash: str) -> bool:
        query = {
            "query": {
                "term": {
                    "content_hash": content_hash
                }
            }
        }
        res = self.es.count(index=self.index_name, body=query)
        return res.get("count", 0) > 0

    # Truy vấn BGE-M3
    def search_candidates(self, query: str, top_k: int = 10) -> list:      
        # Vector hóa câu hỏi qua BGE-M3
        query_vector = self.embed_model.encode(query, max_length=1024)["dense_vecs"].tolist()

        search_query = {
            "size": top_k,
            "knn": {
                "field": "dense_vector",
                "query_vector": query_vector,
                "k": top_k,
                "num_candidates": max(top_k * 5, 50)
            }
        }
        res = self.es.search(index=self.index_name, body=search_query)
        return res["hits"]["hits"]

        return res["hits"]["hits"]