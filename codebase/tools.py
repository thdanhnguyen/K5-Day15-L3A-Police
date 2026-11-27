"""Công cụ của bài toán — tra cứu điều khoản trong data/legal_chunks.jsonl.

search_legal: tên · input: câu hỏi (str) · output: danh sách đoạn {"code","title","text","doc","source","status"}
              xếp theo độ khớp, rỗng nếu không có căn cứ · KHÔNG tác động ra ngoài (chỉ đọc file).
"""
import json
import os
import re
import unicodedata

from tracing import tool, TOOLS  # noqa: F401

DATA = os.path.join(os.path.dirname(os.path.dirname(os.path.abspath(__file__))), "data", "legal_chunks.jsonl")
MIN_SCORE = 3          # dưới ngưỡng này coi là không có căn cứ (G10: thu hẹp khi không chắc)
STOP = {"tôi", "là", "và", "có", "không", "bao", "nhiêu", "thế", "nào", "này", "cho", "giúp", "được",
        "bị", "thì", "ở", "của", "một", "các", "những", "phải", "cần", "hãy", "mình", "muốn", "biết", "với", "khi"}


def _norm(s: str) -> str:
    """Chữ thường, giữ dấu (bỏ dấu làm "nghị" trùng "nghỉ")."""
    return unicodedata.normalize("NFC", s.lower())


def _tokens(s: str) -> set:
    return {t for t in re.findall(r"\w+", _norm(s)) if t not in STOP and len(t) > 1}


def _load() -> list:
    if not os.path.exists(DATA):
        return []
    with open(DATA, encoding="utf-8") as f:
        return [json.loads(line) for line in f if line.strip()]


@tool
def search_legal(query: str) -> list:
    """search_legal · input: câu hỏi pháp luật (str) · output: tối đa 3 đoạn điều khoản
    {"code","title","text","doc","source","status"}, rỗng nếu không khớp · không tác động ra ngoài."""
    q = _tokens(query)
    scored = []
    for c in _load():
        kw = _tokens(c.get("keywords", ""))
        body = _tokens(c["title"] + " " + c["text"])
        score = 2 * len(q & kw) + len(q & body)
        if q & kw and score >= MIN_SCORE:   # phải trúng ít nhất 1 từ khoá của điều khoản
            scored.append((score, c))
    scored.sort(key=lambda x: -x[0])
    return [{k: c[k] for k in ("code", "title", "text", "doc", "source", "status")} for _, c in scored[:3]]
