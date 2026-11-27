import os
from typing import Dict, Any, List
from elasticsearch import Elasticsearch
from app.core.nebula_client import NebulaGraphManager

def get_elasticsearch_inspection() -> Dict[str, Any]:
    es_url = os.getenv("ELASTICSEARCH_URL", "http://localhost:9200")
    index_name = "legal_chunks_v1"
    
    try:
        es = Elasticsearch(es_url, request_timeout=10)
        if not es.ping():
            return {
                "connected": False,
                "error": "Không thể kết nối (ping thất bại)",
                "index_name": index_name,
                "total_chunks": 0,
                "documents": [],
                "sample_chunks": []
            }

        if not es.indices.exists(index=index_name):
            return {
                "connected": True,
                "exists": False,
                "index_name": index_name,
                "total_chunks": 0,
                "documents": [],
                "sample_chunks": []
            }

        count_res = es.count(index=index_name)
        total_chunks = count_res.get("count", 0)

        # Thống kê theo văn bản (Tên tài liệu, số chunks, rank)
        agg_query = {
            "size": 0,
            "aggs": {
                "by_doc": {
                    "terms": {"field": "doc_name", "size": 100},
                    "aggs": {
                        "rank": {"max": {"field": "legal_rank"}},
                        "hash_sample": {"terms": {"field": "content_hash", "size": 1}}
                    }
                }
            }
        }
        agg_res = es.search(index=index_name, body=agg_query)
        buckets = agg_res.get("aggregations", {}).get("by_doc", {}).get("buckets", [])
        
        docs_list = []
        for b in buckets:
            h_buckets = b.get("hash_sample", {}).get("buckets", [])
            c_hash = h_buckets[0].get("key", "") if h_buckets else ""
            docs_list.append({
                "doc_name": b.get("key"),
                "chunk_count": b.get("doc_count"),
                "legal_rank": int(b.get("rank", {}).get("value") or 0),
                "content_hash": c_hash[:16] + "..." if c_hash else ""
            })

        # Lấy 10 chunks mới nhất để xem trước
        sample_res = es.search(index=index_name, body={
            "size": 10,
            "sort": [{"created_at": {"order": "desc", "unmapped_type": "keyword"}}],
            "_source": ["chunk_id", "doc_name", "article_id", "article_title", "content", "legal_rank"]
        })
        
        sample_chunks = []
        for hit in sample_res.get("hits", {}).get("hits", []):
            src = hit.get("_source", {})
            cnt = src.get("content", "").strip()
            sample_chunks.append({
                "chunk_id": src.get("chunk_id", ""),
                "doc_name": src.get("doc_name", ""),
                "article_id": src.get("article_id", ""),
                "article_title": src.get("article_title", ""),
                "legal_rank": src.get("legal_rank", 0),
                "snippet": (cnt[:160] + "...") if len(cnt) > 160 else cnt
            })

        return {
            "connected": True,
            "exists": True,
            "index_name": index_name,
            "total_chunks": total_chunks,
            "documents": docs_list,
            "sample_chunks": sample_chunks
        }
    except Exception as e:
        return {
            "connected": False,
            "error": str(e),
            "index_name": index_name,
            "total_chunks": 0,
            "documents": [],
            "sample_chunks": []
        }

def get_nebulagraph_inspection() -> Dict[str, Any]:
    try:
        manager = NebulaGraphManager.get_instance()
        space = manager.space

        # Số lượng Nút LegalDocument
        doc_count = 0
        try:
            d_res = manager.execute_query("MATCH (v:LegalDocument) RETURN count(v) as total;")
            if d_res.is_succeeded() and not d_res.is_empty():
                doc_count = d_res.row_values(0)[0].cast_primitive()
        except Exception:
            pass

        # Số lượng Nút LegalArticle
        art_count = 0
        try:
            a_res = manager.execute_query("MATCH (v:LegalArticle) RETURN count(v) as total;")
            if a_res.is_succeeded() and not a_res.is_empty():
                art_count = a_res.row_values(0)[0].cast_primitive()
        except Exception:
            pass

        # Thống kê từng loại Cạnh
        edge_types = ["PART_OF", "BASED_ON", "GUIDES", "AMENDS", "REPLACES", "REPEALS", "REFERENCES"]
        edge_counts = {}
        total_edges = 0
        for et in edge_types:
            try:
                res = manager.execute_query(f"MATCH ()-[e:{et}]->() RETURN count(e) as total;")
                if res.is_succeeded() and not res.is_empty():
                    cnt = res.row_values(0)[0].cast_primitive()
                    edge_counts[et] = cnt
                    total_edges += cnt
                else:
                    edge_counts[et] = 0
            except Exception:
                edge_counts[et] = 0

        # Danh sách Nút LegalDocument (tối đa 20 văn bản)
        docs_list = []
        try:
            ld_res = manager.execute_query("MATCH (v:LegalDocument) RETURN id(v) as doc_id, v.LegalDocument.doc_name as doc_name, v.LegalDocument.legal_rank as legal_rank, v.LegalDocument.issuer as issuer LIMIT 20;")
            if ld_res.is_succeeded() and not ld_res.is_empty():
                for i in range(ld_res.row_size()):
                    r = ld_res.row_values(i)
                    docs_list.append({
                        "doc_id": r[0].cast_primitive(),
                        "doc_name": r[1].cast_primitive(),
                        "legal_rank": r[2].cast_primitive(),
                        "issuer": r[3].cast_primitive()
                    })
        except Exception:
            pass

        # Lấy mẫu 20 cạnh quan hệ
        sample_edges = []
        try:
            e_res = manager.execute_query("MATCH (s)-[e]->(t) RETURN id(s) as from_id, type(e) as edge_type, id(t) as to_id, e.detail as detail LIMIT 20;")
            if e_res.is_succeeded() and not e_res.is_empty():
                for i in range(e_res.row_size()):
                    r = e_res.row_values(i)
                    sample_edges.append({
                        "from_id": r[0].cast_primitive(),
                        "edge_type": r[1].cast_primitive(),
                        "to_id": r[2].cast_primitive(),
                        "detail": r[3].cast_primitive()
                    })
        except Exception:
            pass

        return {
            "connected": True,
            "space_name": space,
            "total_documents": doc_count,
            "total_articles": art_count,
            "total_edges": total_edges,
            "edge_counts": edge_counts,
            "documents": docs_list,
            "sample_edges": sample_edges
        }
    except Exception as e:
        return {
            "connected": False,
            "error": str(e),
            "space_name": "legal_graph",
            "total_documents": 0,
            "total_articles": 0,
            "total_edges": 0,
            "edge_counts": {},
            "documents": [],
            "sample_edges": []
        }

def get_full_inspection_data() -> Dict[str, Any]:
    es_data = get_elasticsearch_inspection()
    nebula_data = get_nebulagraph_inspection()

    # Co che tu phuc hoi (Self-healing):
    # Neu Elasticsearch da co chunks ma NebulaGraph chua co nut nao, tu dong dong bo ngay lap tuc
    if es_data.get("total_chunks", 0) > 0 and nebula_data.get("total_documents", 0) == 0:
        try:
            from app.services.graph_sync_service import auto_sync_nebulagraph_from_es
            sync_res = auto_sync_nebulagraph_from_es()
            if sync_res.get("synced"):
                nebula_data = get_nebulagraph_inspection()
        except Exception as e:
            print(f"[Self-healing Lỗi] {e}")

    return {
        "status": "success",
        "elasticsearch": es_data,
        "nebulagraph": nebula_data
    }

