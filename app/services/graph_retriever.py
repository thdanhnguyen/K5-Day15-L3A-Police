from typing import List, Dict, Any, Set
from app.core.nebula_client import NebulaGraphManager


class LegalGraphRetriever:
    def __init__(self):
        self.graph_manager = NebulaGraphManager.get_instance()
        print("LightRAG  đã sẵn sàng!")

    def _clean_vid(self, vid: str) -> str:
        if not vid:
            return ""
        return str(vid).replace('"', '').strip()

    # Nhận top chunks từ reranker, bóc tách seeds và thực hiện duyệt đồ thị 2 tầng
    def retrieve_subgraph(self, top_chunks: List[Dict[str, Any]]) -> Dict[str, Any]:
        if not top_chunks:
            return {"validity_warnings": [], "legal_relations": [], "formatted_context": ""}

        article_ids: Set[str] = set()
        doc_ids: Set[str] = set()

        # Thu thập Seed VIDs từ kết quả Reranker
        for chunk in top_chunks:
            doc_name = chunk.get("doc_name")
            article_id = chunk.get("article_id")

            if doc_name:
                # Chuẩn hóa mã văn bản 
                clean_doc = doc_name.rsplit(".", 1)[0].replace(" ", "_")
                doc_ids.add(clean_doc)

                if article_id:
                    # Mã định danh Điều luật [Doc]_[Dieu_X]
                    clean_art = f"{clean_doc}_{article_id}".replace(" ", "_")
                    article_ids.add(clean_art)

        validity_warnings = []
        relations = []

        # LOW-LEVEL RETRIEVAL Quét hiệu lực & hướng dẫn trực tiếp ở cấp Điều
        if article_ids:
            art_vids_str = ", ".join([f'"{vid}"' for vid in article_ids])
            # Quét cả 2 chiều (BIDIRECT) để biết điều này sửa đổi cái khác hay bị cái khác sửa đổi
            low_level_query = f"""
            GO FROM {art_vids_str} 
            OVER AMENDS, REPLACES, REPEALS, GUIDES 
            BIDIRECT 
            YIELD 
                type(edge) AS edge_type, 
                src(edge) AS from_node, 
                dst(edge) AS to_node, 
                properties(edge).detail AS detail;
            """
            res = self.graph_manager.execute_query(low_level_query)
            if res.is_succeeded():
                for row_idx in range(res.row_size()):
                    edge_type = res.row_values(row_idx)[0].as_string()
                    src = self._clean_vid(res.row_values(row_idx)[1].as_string())
                    dst = self._clean_vid(res.row_values(row_idx)[2].as_string())
                    detail = res.row_values(row_idx)[3].as_string()

                    item = {
                        "level": "ARTICLE",
                        "edge_type": edge_type,
                        "from": src,
                        "to": dst,
                        "detail": detail
                    }
                    relations.append(item)

                    # Bắt cảnh báo nếu điều luật bị bãi bỏ hoặc sửa đổi
                    if edge_type in ["REPLACES", "REPEALS", "AMENDS"]:
                        validity_warnings.append(
                            f"[CẢNH BÁO HIỆU LỰC] '{dst}' có quan hệ {edge_type} bởi '{src}' (Chi tiết: {detail})"
                        )

        # HIGH-LEVEL RETRIEVAL Quét khung pháp lý gốc ở cấp Văn bản 
        if doc_ids:
            doc_vids_str = ", ".join([f'"{vid}"' for vid in doc_ids])
            high_level_query = f"""
            GO FROM {doc_vids_str} 
            OVER BASED_ON, GUIDES 
            YIELD 
                type(edge) AS edge_type, 
                src(edge) AS from_node, 
                dst(edge) AS to_node, 
                properties(edge).detail AS detail;
            """
            res = self.graph_manager.execute_query(high_level_query)
            if res.is_succeeded():
                for row_idx in range(res.row_size()):
                    edge_type = res.row_values(row_idx)[0].as_string()
                    src = self._clean_vid(res.row_values(row_idx)[1].as_string())
                    dst = self._clean_vid(res.row_values(row_idx)[2].as_string())
                    detail = res.row_values(row_idx)[3].as_string()

                    relations.append({
                        "level": "DOCUMENT",
                        "edge_type": edge_type,
                        "from": src,
                        "to": dst,
                        "detail": detail
                    })

        # Biên dịch đồ thị thành Text Context cho Prompt LLM
        formatted_context = self._format_graph_context(validity_warnings, relations)

        return {
            "validity_warnings": validity_warnings,
            "legal_relations": relations,
            "formatted_context": formatted_context
        }

    # Tổng hợp quan hệ đồ thị thành đoạn văn súc tích phục vụ LLM sinh câu trả lời
    def _format_graph_context(self, warnings: List[str], relations: List[Dict[str, Any]]) -> str:
        if not warnings and not relations:
            return "Không tìm thấy quan hệ viện dẫn mở rộng trong Đồ thị Tri thức."

        lines = ["### TRI THỨC ĐỒ THỊ BỔ TRỢ (LEGAL GRAPH CONTEXT):"]

        if warnings:
            lines.append("- CẢNH BÁO PHÁP LÝ QUAN TRỌNG:")
            for w in set(warnings):
                lines.append(f"  * {w}")

        if relations:
            lines.append("- MỐI LIÊN KẾT PHÁP LÝ LIÊN QUAN:")
            for r in relations:
                lines.append(f"  * [{r['level']}] {r['from']} --({r['edge_type']})--> {r['to']} (Ghi chú: {r['detail']})")

        return "\n".join(lines)