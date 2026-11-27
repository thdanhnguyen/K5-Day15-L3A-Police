import os
import hashlib
from finetune.convert_to_jsonl import UniversalFileExtractor, DocumentHeaderParser
from app.services.classifier import DocumentClassifier
from app.services.legal_chunker import VietnameseAdaptiveLegalChunker
from app.services.indexer import LegalElasticIndexer
from app.services.graph_extractor import LegalGraphExtractor

class DocumentIngestionPipeline:
    def __init__(self):
        print("Khởi tạo Ingestion Pipeline...")
        self.classifier = DocumentClassifier()
        self.chunker = VietnameseAdaptiveLegalChunker()
        self.es_indexer = LegalElasticIndexer()
        self.graph_extractor = LegalGraphExtractor()

    def process_uploaded_file(self, file_path: str, progress_callback=None) -> dict:
        file_name = os.path.basename(file_path)
        print(f"TIẾP NHẬN FILE: {file_name}")
        if progress_callback:
            progress_callback(f"Tiếp nhận tệp: {file_name}", "EXTRACTING", 10)

        # Trích xuất văn bản thô
        raw_text = UniversalFileExtractor.extract_text(file_path)
        if not raw_text.strip():
            return {"status": "error", "message": "File rỗng hoặc lỗi bóc tách."}

        # Check trùng lặp
        content_hash = hashlib.sha256(raw_text.strip().encode("utf-8")).hexdigest()
        if progress_callback:
            progress_callback(f"Kiểm tra mã băm nội dung SHA-256 ({content_hash[:8]}...)", "DEDUPLICATING", 20)

        if self.es_indexer.check_content_hash_exists(content_hash):
            print("Nội dung file trùng khớp 100% với tài liệu đã có")
            if progress_callback:
                progress_callback("Văn bản này đã tồn tại trong hệ thống (trùng khớp 100%). Bỏ qua.", "REJECTED", 100)
            return {
                "status": "rejected",
                "file_name": file_name,
                "content_hash": content_hash,
                "message": "Văn bản này đã được tải lên trước đó (trùng khớp nội dung 100%)"
            }

        # Phân loại LegalRank bằng PhoBERT
        header_text = DocumentHeaderParser.get_header_text(raw_text)
        cls_result = self.classifier.classify_header(header_text)
        legal_rank = cls_result["legal_rank"]
        label_name = cls_result["label_name"]
        if progress_callback:
            progress_callback(f"Phân loại PhoBERT: Cấp {legal_rank} ({label_name})", "CLASSIFYING", 35)

        # Lọc từ chối văn bản ngoài hệ thống
        if not cls_result["is_valid_vbqppl"]:
            if progress_callback:
                progress_callback("Tài liệu bị từ chối: Không thuộc 12 cấp VBQPPL Việt Nam.", "REJECTED", 100)
            return {
                "status": "rejected",
                "file_name": file_name,
                "label_name": label_name,
                "message": "Dữ liệu không phù hợp (Không thuộc 12 cấp VBQPPL)."
            }

        # Phân mảnh theo cấu trúc Điều/Khoản
        chunks = self.chunker.chunk_document(
            raw_text=raw_text,
            doc_metadata={
                "file_name": file_name,
                "legal_rank": legal_rank,
                "content_hash": content_hash
            }
        )

        for c in chunks:
            c["content_hash"] = content_hash

        print(f"Đã bóc tách thành công: {len(chunks)} chunks cấu trúc.")
        if progress_callback:
            progress_callback(f"Bóc tách cấu trúc thành công: {len(chunks)} khối Điều/Khoản", "CHUNKING", 45)

        # Track 1: bge-m3 embedding & elasticsearch
        print(f"[TRACK 1] Đang đẩy {len(chunks)} chunks vào Elasticsearch (BGE-M3)...")
        if progress_callback:
            progress_callback(f"Bắt đầu nhúng BGE-M3 và lập chỉ mục {len(chunks)} khối vào Elasticsearch...", "INDEXING_ES", 50)
        es_indexed_count = self.es_indexer.index_chunks(chunks, progress_callback=progress_callback)
        print(f"[TRACK 1 Xong] Đã lưu {es_indexed_count} bản ghi vào Elasticsearch.")
        if progress_callback:
            progress_callback(f"Đã lưu thành công {es_indexed_count} bản ghi vào Elasticsearch.", "INDEXING_ES_DONE", 85)

        # Track 2: graphRag & NebulaGraph
        print("[TRACK 2] Đang trích xuất cấu trúc quan hệ pháp lý bằng LLM...")
        if progress_callback:
            progress_callback("Đang xây dựng cây phân cấp Điều luật và trích xuất quan hệ trên NebulaGraph...", "BUILDING_GRAPH", 90)
        try:
            graph_counts = self.graph_extractor.build_graph_for_document(file_name=file_name, legal_rank=legal_rank, raw_text=raw_text, chunks=chunks)
            print(f"[TRACK 2 Xong] Đã nạp vào NebulaGraph: {graph_counts.get('documents_inserted', 0)} Docs, "
                  f"{graph_counts.get('articles_inserted', 0)} Articles, {graph_counts.get('edges_inserted', 0)} Edges.")
            if progress_callback:
                progress_callback(f"NebulaGraph: Đã nạp {graph_counts.get('documents_inserted', 0)} Docs, {graph_counts.get('articles_inserted', 0)} Articles, {graph_counts.get('edges_inserted', 0)} Edges.", "GRAPH_DONE", 98)
        except Exception as e:
            print(f"[TRACK 2 Cảnh báo] Lỗi nạp đồ thị: {str(e)}")
            graph_counts = {"error": str(e)}
            if progress_callback:
                progress_callback(f"Cảnh báo nạp đồ thị: {str(e)}", "GRAPH_WARNING", 98)

        if progress_callback:
            progress_callback("Hoàn tất toàn bộ quy trình tiếp nhận và lập chỉ mục.", "COMPLETED", 100)

        return {
            "status": "success",
            "file_name": file_name,
            "legal_rank": legal_rank,
            "label_name": label_name,
            "total_chunks": len(chunks),
            "elasticsearch_indexed": es_indexed_count,
            "graph_inserted": graph_counts,
            "message": "Đã phân loại, index Elasticsearch và cập nhật Đồ thị thành công"
        }

if __name__ == "__main__":
    pipeline = DocumentIngestionPipeline()
