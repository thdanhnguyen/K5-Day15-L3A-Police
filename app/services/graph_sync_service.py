import os
import sys
import re
from elasticsearch import Elasticsearch
from app.core.nebula_client import NebulaGraphManager

def auto_sync_nebulagraph_from_es() -> dict:
    """
    Kiem tra neu NebulaGraph bi trong nhung Elasticsearch da co du lieu,
    he thong se tu dong dong bo tai lieu, dieu khoan va cac canh PART_OF.
    """
    es_url = os.getenv("ELASTICSEARCH_URL", "http://elasticsearch:9200")
    try:
        es = Elasticsearch(es_url, request_timeout=5)
        if not es.ping():
            return {"synced": False, "reason": "Elasticsearch not reachable"}
        
        index_name = "legal_chunks_v1"
        if not es.indices.exists(index=index_name):
            return {"synced": False, "reason": "Index does not exist"}

        count_res = es.count(index=index_name)
        total_chunks = count_res.get("count", 0)
        if total_chunks == 0:
            return {"synced": False, "reason": "No chunks in ES"}

        manager = NebulaGraphManager.get_instance()
        space = manager.space

        # Kiem tra so nut hien tai trong NebulaGraph
        doc_count = 0
        try:
            d_res = manager.execute_query("MATCH (v:LegalDocument) RETURN count(v) as total;")
            if d_res.is_succeeded() and not d_res.is_empty():
                doc_count = d_res.row_values(0)[0].cast_primitive()
        except Exception:
            pass

        # Neu NebulaGraph da co van ban, khong can sync lai
        if doc_count > 0:
            return {"synced": False, "reason": f"NebulaGraph already has {doc_count} documents"}

        print(f"[AUTO SYNC] Phat hien NebulaGraph chua co du lieu ({total_chunks} chunks trong ES). Dang tu dong dong bo...")

        # Dam bao Tag Indexes va Edge Indexes
        try:
            manager.execute_query(f"USE {space}; CREATE TAG INDEX IF NOT EXISTS doc_index ON LegalDocument();")
            manager.execute_query(f"USE {space}; CREATE TAG INDEX IF NOT EXISTS article_index ON LegalArticle();")
            manager.execute_query(f"USE {space}; CREATE EDGE INDEX IF NOT EXISTS part_of_index ON PART_OF();")
        except Exception as e:
            print(f"[AUTO SYNC] Index notice: {e}")

        # Doc toan bo chunks tu ES
        res = es.search(index=index_name, body={
            'size': 10000,
            '_source': ['doc_name', 'legal_rank', 'article_id', 'article_title']
        })
        hits = res.get('hits', {}).get('hits', [])

        docs_map = {}
        for h in hits:
            src = h.get('_source', {})
            raw_doc_name = src.get('doc_name', '')
            if not raw_doc_name:
                continue

            doc_id = re.sub(r'\.pdf$', '', raw_doc_name).lower()
            m = re.match(r'^([a-f0-9]{32})_', raw_doc_name)
            if m:
                doc_id = m.group(1)

            clean_name = re.sub(r'^[a-f0-9]{32}_', '', raw_doc_name)
            rank = src.get('legal_rank', 2)

            if doc_id not in docs_map:
                docs_map[doc_id] = {
                    'doc_name': clean_name,
                    'legal_rank': rank,
                    'articles': {}
                }

            art_id = src.get('article_id', '')
            art_title = src.get('article_title', '')
            if art_id and art_id not in docs_map[doc_id]['articles']:
                sanitized_art = re.sub(r'[^a-zA-Z0-9_]', '_', art_id)
                vid = f"{doc_id}_{sanitized_art}"[:120]
                clean_title = (art_title or art_id).replace('"', "'").replace('\\', '')
                docs_map[doc_id]['articles'][art_id] = {
                    'vid': vid,
                    'title': clean_title
                }

        total_docs = len(docs_map)
        total_arts = 0
        batch_size = 50

        for doc_id, dinfo in docs_map.items():
            doc_name_clean = dinfo['doc_name'].replace('"', "'").replace('\\', '')
            rank = dinfo['legal_rank']
            doc_val = f'"{doc_id}":("{doc_name_clean}", {rank}, "Quoc hoi / Co quan ban hanh")'
            manager.execute_query(f"INSERT VERTEX LegalDocument(doc_name, legal_rank, issuer) VALUES {doc_val};")

            articles = list(dinfo['articles'].values())
            total_arts += len(articles)

            # Nap LegalArticle
            for i in range(0, len(articles), batch_size):
                batch = articles[i:i + batch_size]
                vals = [f'"{a["vid"]}":("{doc_id}", "{a["title"]}")' for a in batch]
                manager.execute_query(f"INSERT VERTEX LegalArticle(doc_id, title) VALUES {', '.join(vals)};")

            # Nap PART_OF
            for i in range(0, len(articles), batch_size):
                batch = articles[i:i + batch_size]
                vals = [f'"{a["vid"]}" -> "{doc_id}":("Dieu thuoc van ban")' for a in batch]
                manager.execute_query(f"INSERT EDGE PART_OF(detail) VALUES {', '.join(vals)};")

        print(f"[AUTO SYNC] Dong bo thanh cong: {total_docs} Documents, {total_arts} Articles/PART_OF vao NebulaGraph.")
        return {"synced": True, "documents": total_docs, "articles": total_arts}

    except Exception as e:
        print(f"[AUTO SYNC Lỗi] {e}")
        return {"synced": False, "error": str(e)}

