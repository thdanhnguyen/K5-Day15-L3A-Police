import urllib.request
import urllib.parse
import json
import os
from typing import List

class GoogleTranslator:
    """Dịch vụ dịch thuật tự động qua Google Translate API hỗ trợ phân đoạn văn bản dài"""

    CHUNK_SIZE = 1200  # Giới hạn ký tự tối ưu cho mỗi đoạn gọi API

    @classmethod
    def _translate_single_chunk(cls, text: str, source_lang: str, target_lang: str) -> str:
        if not text or not text.strip():
            return text
        
        # 1. Thử qua Google Translate Client Endpoint (Chrome Extension)
        encoded_query = urllib.parse.quote(text)
        url = (
            f"https://clients5.google.com/translate_a/t"
            f"?client=dict-chrome-ex&sl={source_lang}&tl={target_lang}&q={encoded_query}"
        )
        headers = {
            "User-Agent": "Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/120.0.0.0 Safari/537.36"
        }
        
        try:
            req = urllib.request.Request(url, headers=headers)
            with urllib.request.urlopen(req, timeout=10) as response:
                payload = json.loads(response.read().decode("utf-8"))
                if isinstance(payload, list) and len(payload) > 0:
                    if isinstance(payload[0], str):
                        return "".join(payload)
                    elif isinstance(payload[0], list):
                        return "".join([p[0] for p in payload[0] if p and p[0]])
                elif isinstance(payload, str):
                    return payload
        except Exception as e:
            # 2. Thử qua Endpoint dự phòng
            try:
                alt_url = (
                    f"https://translate.googleapis.com/translate_a/single"
                    f"?client=gtx&sl={source_lang}&tl={target_lang}&dt=t&q={encoded_query}"
                )
                alt_req = urllib.request.Request(alt_url, headers=headers)
                with urllib.request.urlopen(alt_req, timeout=10) as alt_resp:
                    alt_data = json.loads(alt_resp.read().decode("utf-8"))
                    return "".join([piece[0] for piece in alt_data[0] if piece and piece[0]])
            except Exception as alt_err:
                print(f"[TRANSLATOR WARNING] Lỗi dịch Google Translate ({alt_err}), giữ nguyên bản gốc")

        return text

    @classmethod
    def _split_into_chunks(cls, text: str) -> List[str]:
        """Tách văn bản dài theo đoạn văn bản hoặc câu để không vượt quá giới hạn URL"""
        if len(text) <= cls.CHUNK_SIZE:
            return [text]

        paragraphs = text.split("\n")
        chunks = []
        current_chunk = ""

        for p in paragraphs:
            if len(current_chunk) + len(p) + 1 > cls.CHUNK_SIZE:
                if current_chunk:
                    chunks.append(current_chunk)
                    current_chunk = ""
                
                if len(p) > cls.CHUNK_SIZE:
                    sentences = p.split(". ")
                    sub_chunk = ""
                    for s in sentences:
                        if len(sub_chunk) + len(s) + 2 > cls.CHUNK_SIZE:
                            if sub_chunk:
                                chunks.append(sub_chunk)
                                sub_chunk = ""
                            sub_chunk = s
                        else:
                            sub_chunk = f"{sub_chunk}. {s}" if sub_chunk else s
                    if sub_chunk:
                        current_chunk = sub_chunk
                else:
                    current_chunk = p
            else:
                current_chunk = f"{current_chunk}\n{p}" if current_chunk else p

        if current_chunk:
            chunks.append(current_chunk)

        return chunks

    @classmethod
    def translate(cls, text: str, source_lang: str = "vi", target_lang: str = "en") -> str:
        """Dịch văn bản hai chiều giữa tiếng Việt và tiếng Anh, tự động phân đoạn nếu dài"""
        if not text or not text.strip():
            return ""

        if source_lang == target_lang:
            return text

        chunks = cls._split_into_chunks(text)
        translated_chunks = []
        for chunk in chunks:
            translated_part = cls._translate_single_chunk(chunk, source_lang, target_lang)
            translated_chunks.append(translated_part)

        return "\n".join(translated_chunks)
