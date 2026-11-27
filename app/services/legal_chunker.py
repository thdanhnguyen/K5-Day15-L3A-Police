import re
from typing import List, Dict, Any
from langchain_text_splitters import RecursiveCharacterTextSplitter

class VietnameseAdaptiveLegalChunker:
    def __init__(self, max_chunk_size: int = 1200, chunk_overlap: int = 150):
        self.sub_splitter = RecursiveCharacterTextSplitter(
            chunk_size=max_chunk_size,
            chunk_overlap=chunk_overlap,
            separators=["\n(?=\d+\.\s)", "\n\n", "\n", ";", " "]
        )
        
        # Regex định vị các thành phần cấu trúc
        self.re_part = re.compile(r'(?:^|\n)\s*(PHẦN\s+[IVXLCDM\d]+[^\n]*)', re.IGNORECASE)
        self.re_chapter = re.compile(r'(?:^|\n)\s*(CHƯƠNG\s+[IVXLCDM\d]+[^\n]*)', re.IGNORECASE)
        self.re_section = re.compile(r'(?:^|\n)\s*(MỤC\s+\d+[^\n]*)', re.IGNORECASE)
        self.re_article = re.compile(r'(?=(?:^|\n)\s*(Điều\s+\d+[\.:\s][^\n]*))', re.MULTILINE)
        self.re_preamble = re.compile(r'(?:^|\n)\s*(LỜI NÓI ĐẦU)', re.IGNORECASE)
        self.re_proclaim = re.compile(r'(?:^|\n)\s*(NAY CÔNG BỐ\s*:?)', re.IGNORECASE)

    def chunk_document(self, raw_text: str, doc_metadata: Dict[str, Any]) -> List[Dict[str, Any]]:
        """Điều hướng chiến lược chunking dựa trên LegalRank do PhoBERT phân loại"""
        legal_rank = doc_metadata.get("legal_rank", 99)
        doc_name = doc_metadata.get("file_name", "document")

        if legal_rank == 4 and self.re_proclaim.search(raw_text):
            return self._chunk_lenh_ctn(raw_text, doc_name, legal_rank)
        elif legal_rank == 1:
            return self._chunk_hien_phap(raw_text, doc_name, legal_rank)
        elif legal_rank in [2, 3, 5, 8, 9] and self.re_chapter.search(raw_text):
            return self._chunk_deep_hierarchy(raw_text, doc_name, legal_rank)
        else:
            return self._chunk_flat_articles(raw_text, doc_name, legal_rank)

    # chunk rank 4 
    def _chunk_lenh_ctn(self, text: str, doc_name: str, rank: int) -> List[Dict[str, Any]]:
        chunks = []
        parts = self.re_proclaim.split(text)
        
        preamble = parts[0].strip()
        proclaim_body = parts[-1].strip() if len(parts) > 1 else ""

        chunks.append({
            "chunk_id": f"{doc_name}_can_cu",
            "doc_name": doc_name,
            "legal_rank": rank,
            "node_type": "LEGAL_PREAMBLE",
            "hierarchy_path": "Tiêu ngữ > Căn cứ ban hành",
            "content": preamble,
            "enriched_context": f"Văn bản: {doc_name} | Phần: Căn cứ thẩm quyền ban hành\n{preamble}"
        })

        if proclaim_body:
            chunks.append({
                "chunk_id": f"{doc_name}_cong_bo",
                "doc_name": doc_name,
                "legal_rank": rank,
                "node_type": "PROCLAMATION",
                "hierarchy_path": "Lệnh > Nội dung công bố",
                "content": f"NAY CÔNG BỐ:\n{proclaim_body}",
                "enriched_context": f"Văn bản: {doc_name} | Nội dung Lệnh công bố:\n{proclaim_body}"
            })
        return chunks

    # chunk rank 1
    def _chunk_hien_phap(self, text: str, doc_name: str, rank: int) -> List[Dict[str, Any]]:
        chunks = []
        
        # Bóc tách riêng 'LỜI NÓI ĐẦU'
        if self.re_preamble.search(text):
            parts = self.re_preamble.split(text)
            header_meta = parts[0].strip()
            after_preamble = parts[1]
            
            # Tìm vị trí bắt đầu Chương 1
            first_chapter_match = self.re_chapter.search(after_preamble)
            if first_chapter_match:
                preamble_content = after_preamble[:first_chapter_match.start()].strip()
                body_text = after_preamble[first_chapter_match.start():]
            else:
                preamble_content = after_preamble.strip()
                body_text = ""

            chunks.append({
                "chunk_id": f"{doc_name}_loi_noi_dau",
                "doc_name": doc_name,
                "legal_rank": rank,
                "node_type": "PREAMBLE",
                "hierarchy_path": "Hiến pháp > Lời nói đầu",
                "content": preamble_content,
                "enriched_context": f"Văn bản: {doc_name} | LỜI NÓI ĐẦU\n{preamble_content}"
            })
        else:
            body_text = text

        # Xử lý các Chương - Điều tiếp theo của Hiến pháp
        chunks.extend(self._extract_articles_with_hierarchy(body_text, doc_name, rank))
        return chunks

    # chunk rank 3
    def _chunk_deep_hierarchy(self, text: str, doc_name: str, rank: int) -> List[Dict[str, Any]]:
        return self._extract_articles_with_hierarchy(text, doc_name, rank)

    # chunk các rank thấp hơn
    def _chunk_flat_articles(self, text: str, doc_name: str, rank: int) -> List[Dict[str, Any]]:
        chunks = []
        raw_articles = self.re_article.split(text)

        # Phần căn cứ mở đầu
        if raw_articles[0].strip():
            chunks.append({
                "chunk_id": f"{doc_name}_preamble",
                "doc_name": doc_name,
                "legal_rank": rank,
                "node_type": "PREAMBLE",
                "hierarchy_path": "Căn cứ ban hành",
                "content": raw_articles[0].strip(),
                "enriched_context": f"Văn bản: {doc_name} | Căn cứ ban hành:\n{raw_articles[0].strip()}"
            })

        for i in range(1, len(raw_articles), 2):
            art_header = raw_articles[i].strip()
            art_body = raw_articles[i+1].strip() if i+1 < len(raw_articles) else ""
            full_art = f"{art_header}\n{art_body}"

            art_num_m = re.match(r'(Điều\s+\d+)', art_header, re.IGNORECASE)
            art_id = art_num_m.group(1) if art_num_m else f"Dieu_{i//2 + 1}"

            self._create_article_chunks(
                chunks=chunks,
                doc_name=doc_name,
                rank=rank,
                hierarchy_path=art_header,
                art_id=art_id,
                art_header=art_header,
                art_body=art_body,
                full_art=full_art
            )
        return chunks

    # Bóc tách Phần - Chương - Mục - Điều
    def _extract_articles_with_hierarchy(self, text: str, doc_name: str, rank: int) -> List[Dict[str, Any]]:
        chunks = []
        raw_articles = self.re_article.split(text)

        curr_part = ""
        curr_chapter = "QUY ĐỊNH CHUNG"
        curr_section = ""

        # Header trước Điều 1
        if raw_articles[0].strip():
            chunks.append({
                "chunk_id": f"{doc_name}_header",
                "doc_name": doc_name,
                "legal_rank": rank,
                "node_type": "PREAMBLE",
                "hierarchy_path": "Phần mở đầu & Căn cứ",
                "content": raw_articles[0].strip(),
                "enriched_context": f"Văn bản: {doc_name} | Căn cứ & Thẩm quyền ban hành:\n{raw_articles[0].strip()}"
            })

        for i in range(1, len(raw_articles), 2):
            art_header = raw_articles[i].strip()
            art_body = raw_articles[i+1].strip() if i+1 < len(raw_articles) else ""
            full_art = f"{art_header}\n{art_body}"

            # Cập nhật ngữ cảnh cấp bậc
            part_m = self.re_part.findall(art_header + " " + art_body)
            if part_m: curr_part = part_m[-1].strip()
            
            chap_m = self.re_chapter.findall(art_header + " " + art_body)
            if chap_m: curr_chapter = chap_m[-1].strip()
            
            sec_m = self.re_section.findall(art_header + " " + art_body)
            if sec_m: curr_section = sec_m[-1].strip()

            path_elements = [e for e in [curr_part, curr_chapter, curr_section, art_header] if e]
            hierarchy_path = " > ".join(path_elements)

            art_num_m = re.match(r'(Điều\s+\d+)', art_header, re.IGNORECASE)
            art_id = art_num_m.group(1) if art_num_m else f"Dieu_{i//2 + 1}"

            self._create_article_chunks(
                chunks=chunks,
                doc_name=doc_name,
                rank=rank,
                hierarchy_path=hierarchy_path,
                art_id=art_id,
                art_header=art_header,
                art_body=art_body,
                full_art=full_art
            )
        return chunks

    # Bóc tách điều-khoản-điểm
    def _create_article_chunks(
        self, chunks: list, doc_name: str, rank: int, 
        hierarchy_path: str, art_id: str, art_header: str, 
        art_body: str, full_art: str
    ):
        clean_art_id = art_id.replace(' ', '_')
        
        # Regex nhận diện Khoản bắt đầu bằng 1., 2. và Điểm a), b)
        re_clause = re.compile(r'(?=(?:^|\n)\s*(\d+)\.\s+)', re.MULTILINE)
        re_point = re.compile(r'(?=(?:^|\n)\s*([a-zđA-ZĐ])\)\s+)', re.MULTILINE)

        # Trường hợp Điều ngắn và không phân Khoản phức tạp giữ nguyên
        clauses_raw = re_clause.split(art_body)
        if len(clauses_raw) <= 1 and len(full_art) <= 1000:
            chunks.append({
                "chunk_id": f"{doc_name}_{clean_art_id}",
                "doc_name": doc_name,
                "legal_rank": rank,
                "node_type": "ARTICLE",
                "hierarchy_path": hierarchy_path,
                "article_id": art_id,
                "article_title": art_header,
                "clause_id": None,
                "point_id": None,
                "content": full_art,
                "enriched_context": f"Văn bản: {doc_name} | {hierarchy_path}\nNội dung:\n{art_body}"
            })
            return

        # Trường hợp Điều có chia Khoản

        # Đoạn dẫn đầu trước Khoản 1 nếu có
        lead_intro = clauses_raw[0].strip()
        
        for k_idx in range(1, len(clauses_raw), 2):
            clause_num = clauses_raw[k_idx].strip()
            clause_body = clauses_raw[k_idx+1].strip() if k_idx + 1 < len(clauses_raw) else ""
            
            clause_id = f"Khoản {clause_num}"
            clause_full_text = f"{clause_num}. {clause_body}"
            clause_path = f"{hierarchy_path} > {clause_id}"

            # Kiểm tra xem trong Khoản có phân tách các Điểm a, b, c... hay không
            points_raw = re_point.split(clause_body)

            # Nếu Khoản không có Điểm hoặc Khoản ngắn lưu khoản
            if len(points_raw) <= 1:
                chunks.append({
                    "chunk_id": f"{doc_name}_{clean_art_id}_k{clause_num}",
                    "doc_name": doc_name,
                    "legal_rank": rank,
                    "node_type": "CLAUSE",
                    "hierarchy_path": clause_path,
                    "article_id": art_id,
                    "article_title": art_header,
                    "clause_id": clause_id,
                    "point_id": None,
                    "content": f"{art_header}\n{clause_full_text}",
                    "enriched_context": f"Văn bản: {doc_name} | {clause_path}\nNội dung:\n{clause_full_text}"
                })
            else:
                # Nếu Khoản có chia Điểm thì bóc tách điểm
                clause_lead = points_raw[0].strip() # Đoạn mở đầu của khoản trước khi liệt kê điểm a, b...
                
                for p_idx in range(1, len(points_raw), 2):
                    point_char = points_raw[p_idx].strip()
                    point_body = points_raw[p_idx+1].strip() if p_idx + 1 < len(points_raw) else ""
                    
                    point_id = f"Điểm {point_char}"
                    point_full_text = f"{point_char}) {point_body}"
                    point_path = f"{clause_path} > {point_id}"
                    
                    # Nội dung kết hợp để embedding không bị cụt ngữ cảnh
                    combined_point_content = f"{art_header}\n{clause_num}. {clause_lead}\n{point_full_text}".strip()

                    chunks.append({
                        "chunk_id": f"{doc_name}_{clean_art_id}_k{clause_num}_d{point_char}",
                        "doc_name": doc_name,
                        "legal_rank": rank,
                        "node_type": "POINT",
                        "hierarchy_path": point_path,
                        "article_id": art_id,
                        "article_title": art_header,
                        "clause_id": clause_id,
                        "point_id": point_id,
                        "content": combined_point_content,
                        "enriched_context": f"Văn bản: {doc_name} | {point_path}\nNội dung:\n{combined_point_content}"
                    })