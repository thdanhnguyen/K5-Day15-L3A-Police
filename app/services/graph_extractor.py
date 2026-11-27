import os
import re
import json
from pathlib import Path
from typing import Dict, Any, List, Optional
from openai import OpenAI
from app.core.nebula_client import NebulaGraphManager

PROMPT_FILE = Path("app/prompts/graph_extraction_prompt.md")


class LegalGraphExtractor:
    def __init__(self):
        api_key = os.getenv("OPENROUTER_API_KEY") or os.getenv("MOONSHOT_API_KEY")
        base_url = os.getenv("OPENROUTER_BASE_URL", "https://openrouter.ai/api/v1")
        self.model_name = os.getenv("OPENROUTER_MODEL", "google/gemini-2.5-flash")

        if not api_key:
            raise ValueError("Chưa thiết lập OPENROUTER_API_KEY trong môi trường")

        self.client = OpenAI(
            api_key=api_key,
            base_url=base_url,
            default_headers={
                "HTTP-Referer": "http://localhost:8000",
                "X-Title": "DMT Legal GraphRAG"
            }
        )
        self.graph_manager = NebulaGraphManager.get_instance()
        self.system_prompt = self._load_prompt()

    def _load_prompt(self) -> str:
        if not PROMPT_FILE.exists():
            raise FileNotFoundError(f"Không tìm thấy file prompt tại: {PROMPT_FILE}")
        with open(PROMPT_FILE, "r", encoding="utf-8") as f:
            return f.read()

    def _clean_str(self, text: str) -> str:
        if not text:
            return ""
        return str(text).replace('"', '\\"').replace("\n", " ").strip()

    def _sanitize_id(self, raw_id: str) -> str:
        """Chuẩn hóa ID để vừa vặn trong vid_type FIXED_STRING(128) của NebulaGraph"""
        clean = re.sub(r'^[a-f0-9]{32}_', '', str(raw_id), flags=re.IGNORECASE)
        clean = re.sub(r'\.(pdf|docx|txt|json)$', '', clean, flags=re.IGNORECASE)
        clean = re.sub(r'[^a-zA-Z0-9_\-]', '_', clean)
        return clean[:120]

    def build_graph_for_document(
        self,
        file_name: str,
        legal_rank: int,
        raw_text: str,
        chunks: List[Dict[str, Any]]
    ) -> Dict[str, Any]:
        """
        Quy trình nạp Đồ thị Tri thức kết hợp:
        1. Xây dựng cây phân cấp cấu trúc (Document -> Articles -> PART_OF) trực tiếp từ Chunks:
           Chính xác 100%, tức thì và hoàn toàn MIỄN PHÍ (không tốn token LLM).
        2. Trích xuất quan hệ liên văn bản (BASED_ON, REPLACES, AMENDS, REFERENCES):
           Chọn lọc phần Căn cứ mở đầu và Hiệu lực thi hành để gửi vào LLM với max_tokens tối ưu.
        """
        doc_id = self._sanitize_id(file_name)
        doc_name = re.sub(r'^[a-f0-9]{32}_', '', file_name)

        # BƯỚC 1: Xây dựng Nút Document và Articles trực tiếp
        articles_map: Dict[str, Dict[str, str]] = {}
        for c in chunks:
            art_id = c.get("article_id")
            art_title = c.get("article_title", "")
            if art_id and art_id not in articles_map:
                sanitized_art = self._sanitize_id(art_id)
                vid = f"{doc_id}_{sanitized_art}"[:120]
                articles_map[art_id] = {
                    "article_vid": vid,
                    "title": self._clean_str(art_title or art_id)
                }

        # Nạp LegalDocument
        doc_val = f'"{doc_id}":("{self._clean_str(doc_name)}", {legal_rank}, "Quốc hội / Cơ quan ban hành")'
        self.graph_manager.execute_query(f"INSERT VERTEX LegalDocument(doc_name, legal_rank, issuer) VALUES {doc_val};")
        docs_inserted = 1

        # Nạp LegalArticles theo Batch 50
        articles_inserted = 0
        art_items = list(articles_map.values())
        batch_size = 50
        for i in range(0, len(art_items), batch_size):
            batch = art_items[i:i + batch_size]
            vals = [f'"{a["article_vid"]}":("{doc_id}", "{a["title"]}")' for a in batch]
            self.graph_manager.execute_query(f"INSERT VERTEX LegalArticle(doc_id, title) VALUES {', '.join(vals)};")
            articles_inserted += len(batch)

        # Nạp cạnh PART_OF (LegalArticle -> LegalDocument) theo Batch 50
        part_of_inserted = 0
        for i in range(0, len(art_items), batch_size):
            batch = art_items[i:i + batch_size]
            vals = [f'"{a["article_vid"]}" -> "{doc_id}":("Điều thuộc văn bản")' for a in batch]
            self.graph_manager.execute_query(f"INSERT EDGE PART_OF(detail) VALUES {', '.join(vals)};")
            part_of_inserted += len(batch)

        total_edges = part_of_inserted

        # BƯỚC 2: Trích xuất các liên kết liên văn bản (BASED_ON, REPLACES, AMENDS...) bằng LLM
        # Chỉ lấy phần mở đầu (Căn cứ) và phần cuối (Hiệu lực thi hành), tránh gửi cả cuốn sách 65k tokens
        cross_edges_count = 0
        llm_text_excerpt = self._extract_key_relational_text(raw_text, chunks)
        
        try:
            cross_edges = self._extract_relations_with_llm(doc_id, doc_name, legal_rank, llm_text_excerpt)
            if cross_edges:
                inserted = self._insert_custom_edges(cross_edges)
                cross_edges_count += inserted
                total_edges += inserted
        except Exception as e:
            print(f"[GRAPH WARNING] Không thể gọi LLM trích xuất liên kết chéo (sử dụng cấu trúc cơ bản): {e}")

        return {
            "documents_inserted": docs_inserted,
            "articles_inserted": articles_inserted,
            "edges_inserted": total_edges,
            "part_of_edges": part_of_inserted,
            "cross_edges": cross_edges_count
        }

    def _extract_key_relational_text(self, raw_text: str, chunks: List[Dict[str, Any]]) -> str:
        """Trích lọc những đoạn chứa quan hệ pháp lý quan trọng nhất để gửi vào LLM"""
        snippets = []
        # 1. Phần mở đầu (Căn cứ pháp lý, thường chứa BASED_ON)
        head_text = raw_text[:2500].strip()
        if head_text:
            snippets.append(f"--- PHẦN CĂN CỨ VÀ MỞ ĐẦU ---\n{head_text}")

        # 2. Phần kết thúc (Hiệu lực thi hành, thường chứa REPLACES, REPEALS, AMENDS)
        tail_text = raw_text[-2500:].strip()
        if tail_text and tail_text != head_text:
            snippets.append(f"--- PHẦN HIỆU LỰC VÀ ĐIỀU KHOẢN CHUYỂN TIẾP ---\n{tail_text}")

        # 3. Một số đoạn có từ khóa viện dẫn rõ nét
        ref_keywords = re.compile(r'(hướng dẫn thi hành|quy định chi tiết|thay thế cho|bãi bỏ|sửa đổi, bổ sung)', re.IGNORECASE)
        sampled_refs = []
        for c in chunks:
            content = c.get("content", "")
            if ref_keywords.search(content) and len(content) < 500:
                sampled_refs.append(content)
                if len(sampled_refs) >= 4:
                    break
        if sampled_refs:
            snippets.append("--- CÁC ĐIỀU KHOẢN CÓ VIỆN DẪN QUAN TRỌNG ---\n" + "\n\n".join(sampled_refs))

        return "\n\n".join(snippets)

    def _safe_parse_json(self, raw_str: str) -> Dict[str, Any]:
        """Giải mã JSON an toàn, hỗ trợ loại bỏ markdown fences và sửa lỗi cắt cụt token"""
        if not raw_str:
            return {"edges": []}

        # 1. Loại bỏ markdown code block nếu có
        cleaned = re.sub(r"^```(?:json)?\s*", "", raw_str.strip(), flags=re.IGNORECASE)
        cleaned = re.sub(r"\s*```$", "", cleaned.strip())

        # 2. Thử giải mã trực tiếp
        try:
            parsed = json.loads(cleaned)
            if isinstance(parsed, dict):
                return parsed
        except json.JSONDecodeError:
            pass

        # 3. Khôi phục JSON bị cắt cụt do chạm giới hạn token (tìm dấu '}' hợp lệ cuối cùng)
        last_brace_idx = cleaned.rfind("}")
        if last_brace_idx != -1:
            candidate = cleaned[:last_brace_idx + 1].strip()
            if "[" in candidate and not candidate.endswith("]"):
                candidate += "\n  ]"
            if not candidate.endswith("}"):
                candidate += "\n}"
            try:
                parsed = json.loads(candidate)
                if isinstance(parsed, dict):
                    return parsed
            except Exception:
                pass

        # 4. Trích xuất từng quan hệ hợp lệ bằng Biểu thức chính quy (Regex) dự phòng
        edge_pattern = re.compile(
            r'\{\s*"edge_type"\s*:\s*"([^"]+)"\s*,\s*"from_id"\s*:\s*"([^"]+)"\s*,\s*"to_id"\s*:\s*"([^"]+)"(?:\s*,\s*"properties"\s*:\s*\{([^}]*)\})?\s*\}',
            re.DOTALL
        )
        extracted = []
        for m in edge_pattern.finditer(cleaned):
            etype, fid, tid, props = m.groups()
            detail = ""
            if props:
                dmatch = re.search(r'"detail"\s*:\s*"([^"]*)"', props)
                if dmatch:
                    detail = dmatch.group(1)
            extracted.append({
                "edge_type": etype,
                "from_id": fid,
                "to_id": tid,
                "properties": {"detail": detail}
            })

        return {"edges": extracted}

    def _extract_relations_with_llm(
        self,
        doc_id: str,
        doc_name: str,
        legal_rank: int,
        excerpt: str
    ) -> List[Dict[str, Any]]:
        """Gọi LLM với giới hạn max_tokens để trích xuất cạnh quan hệ liên văn bản"""
        user_message = (
            f"Văn bản chính: ID='{doc_id}', Tên='{doc_name}', Cấp={legal_rank}\n\n"
            f"YÊU CẦU QUAN TRỌNG: Chỉ trích xuất tối đa 15 liên kết quan hệ quan trọng nhất giữa văn bản này với các văn bản pháp luật khác "
            f"(BASED_ON, REPLACES, AMENDS, REPEALS, GUIDES). Không lặp lại các quan hệ nội bộ.\n\n"
            f"Các trích đoạn pháp lý trọng yếu:\n{excerpt}"
        )

        response = self.client.chat.completions.create(
            model=self.model_name,
            messages=[
                {"role": "system", "content": self.system_prompt},
                {"role": "user", "content": user_message}
            ],
            response_format={"type": "json_object"},
            temperature=0.1,
            max_tokens=4096
        )

        content = response.choices[0].message.content.strip()
        data = self._safe_parse_json(content)
        return data.get("edges", [])

    def _insert_custom_edges(self, edges: List[Dict[str, Any]]) -> int:
        """Ghi các cạnh liên văn bản do LLM trích xuất vào NebulaGraph"""
        edges_by_type: Dict[str, List[str]] = {}
        total = 0
        valid_types = {"BASED_ON", "GUIDES", "AMENDS", "REPLACES", "REPEALS", "REFERENCES"}

        for e in edges:
            edge_type = e.get("edge_type", "").strip().upper()
            from_id = self._sanitize_id(e.get("from_id", ""))
            to_id = self._sanitize_id(e.get("to_id", ""))
            detail = self._clean_str(e.get("properties", {}).get("detail", ""))

            if edge_type in valid_types and from_id and to_id:
                if edge_type not in edges_by_type:
                    edges_by_type[edge_type] = []
                edges_by_type[edge_type].append(f'"{from_id}" -> "{to_id}":("{detail}")')
                total += 1

        batch_size = 50
        for edge_type, edge_values in edges_by_type.items():
            for i in range(0, len(edge_values), batch_size):
                chunk = edge_values[i:i + batch_size]
                query = f'INSERT EDGE {edge_type}(detail) VALUES {", ".join(chunk)};'
                self.graph_manager.execute_query(query)

        return total

    def extract_and_insert(self, document_text: str) -> Dict[str, Any]:
        """Tương thích ngược: trích xuất từ đoạn văn bản thô với giới hạn độ dài an toàn"""
        safe_text = document_text[:5000]
        response = self.client.chat.completions.create(
            model=self.model_name,
            messages=[
                {"role": "system", "content": self.system_prompt},
                {"role": "user", "content": f"Văn bản pháp luật cần phân tích trích xuất:\n\n{safe_text}"}
            ],
            response_format={"type": "json_object"},
            temperature=0.1,
            max_tokens=2048
        )
        graph_data = json.loads(response.choices[0].message.content.strip())
        inserted = self._insert_custom_edges(graph_data.get("edges", []))
        return {
            "status": "success",
            "extracted_data": graph_data,
            "inserted_counts": {"edges_inserted": inserted}
        }
