import os
import re
import json
from pathlib import Path
from typing import Dict, Any, Optional
from llama_cpp import Llama
from app.core.llm_engine import LocalLLMEngine

MODEL_GGUF_PATH = "app/models/Qwen2.5-14B-Instruct-Q5_K_M.gguf"
JEV_PROMPT_PATH = Path("app/prompts/jev_router_prompt.md")

SYSTEM_PROMPT = """Bạn là trợ lý AI chuyên gia phân tích và điều phối truy vấn cho Hệ thống Pháp luật Việt Nam của DMT Team.
Nhiệm vụ của bạn là đọc câu hỏi của người dùng và trả về phân tích dạng JSON với các trường:

1. "intent":
   - "LEGAL_QUERY": Câu hỏi cần tra cứu quy định, thủ tục, tranh chấp, xử phạt, mức án, điều khoản luật Việt Nam.
   - "GREETING": Lời chào, hỏi thăm, giới thiệu, cảm ơn, tạm biệt.
   - "OUT_OF_SCOPE": Câu hỏi ngoài phạm vi pháp luật (VD: code, thời tiết, giải toán, đời sống...).

2. "complexity":
   - "SIMPLE": Tra cứu trực diện (mức phạt, định nghĩa, số ngày, thẩm quyền 1 cơ quan, nội dung 1 điều luật cụ thể).
   - "COMPLEX": Tranh chấp thực tế, chia thừa kế, tình huống đan xen nhiều quan hệ pháp luật, cần suy luận logic nhiều bước.
   - "NONE": Nếu intent là GREETING hoặc OUT_OF_SCOPE.

3. "direct_response": Chuỗi trả lời trực tiếp ngắn gọn nếu là GREETING hoặc OUT_OF_SCOPE (nếu là LEGAL_QUERY thì để "").
4. "reason": Giải thích ngắn gọn lý do phân loại.

BẮT BUỘC trả lời đúng chuẩn JSON:
{
  "intent": "LEGAL_QUERY" | "GREETING" | "OUT_OF_SCOPE",
  "complexity": "SIMPLE" | "COMPLEX" | "NONE",
  "direct_response": "chuỗi hoặc rỗng",
  "reason": "lý do"
}"""


def _load_jev_prompt_config(md_path: Path) -> Dict[str, Dict[str, Any]]:
    """Phân tích file markdown cấu hình prompt cho Jev để dễ dàng chỉnh sửa tiêu chí"""
    if not md_path.exists():
        # Fallback tiêu chí mặc định nếu không tìm thấy file
        return {
            "intent": {
                "instructions": "Phân loại ý định của người dùng.",
                "criteria": {
                    "LEGAL_QUERY": "Hỏi hoặc tra cứu về luật, thủ tục hành chính, mức xử phạt, quy định, quyền và nghĩa vụ pháp lý tại Việt Nam.",
                    "GREETING": "Lời chào hỏi, cảm ơn, giới thiệu, tạm biệt.",
                    "OUT_OF_SCOPE": "Hỏi về các chủ đề ngoài pháp luật như lập trình, thời tiết, giải toán, nấu ăn, đời sống thông thường."
                }
            },
            "complexity": {
                "instructions": "Đánh giá mức độ phức tạp của câu hỏi pháp lý.",
                "criteria": {
                    "SIMPLE": "Câu hỏi tra cứu trực diện một quy định, mức phạt, thời hạn, định nghĩa hoặc thẩm quyền của một cơ quan cụ thể.",
                    "COMPLEX": "Tình huống tranh chấp thực tế, chia di sản thừa kế, các vụ việc đan xen nhiều quan hệ pháp lý cần suy luận nhiều bước.",
                    "NONE": "Áp dụng nếu câu hỏi là chào hỏi hoặc ngoài phạm vi pháp luật."
                }
            }
        }

    try:
        content = md_path.read_text(encoding="utf-8")
        config = {}
        sections = re.split(r'\n##\s+', '\n' + content)
        for sec in sections[1:]:
            lines = sec.strip().split('\n')
            sec_name = lines[0].strip().lower()
            sec_text = '\n'.join(lines[1:])

            inst_match = re.search(r'###\s+INSTRUCTIONS\s*\n(.*?)(?=\n###|\Z)', sec_text, re.DOTALL)
            instructions = inst_match.group(1).strip() if inst_match else ''

            crit_match = re.search(r'###\s+CRITERIA\s*\n(.*?)(?=\n###|\Z)', sec_text, re.DOTALL)
            criteria = {}
            if crit_match:
                for line in crit_match.group(1).strip().split('\n'):
                    line = line.strip()
                    if line.startswith('-'):
                        line = line[1:].strip()
                        if ':' in line:
                            k, v = line.split(':', 1)
                            criteria[k.strip()] = v.strip()
            config[sec_name] = {"instructions": instructions, "criteria": criteria}
        return config
    except Exception as parse_err:
        print(f"[JEV] Lỗi đọc file markdown {md_path} ({parse_err}), dùng cấu hình dự phòng...")
        return _load_jev_prompt_config(Path("__non_existent__"))


class LegalQueryAnalyzer:
    def __init__(self, llm: Optional[Llama] = None):
        self._llm = llm
        self.typesafe_api_key = os.getenv("TYPESAFE_API_KEY", "").strip()
        self.typesafe_client = None
        self.jev_config = _load_jev_prompt_config(JEV_PROMPT_PATH)

        # Kiểm tra và nạp TypeSafe AI (Jev - System One Model)
        if self.typesafe_api_key and self.typesafe_api_key != "your_typesafe_api_key_here":
            try:
                from typesafe_sdk import TypeSafeClient
                self.typesafe_client = TypeSafeClient(api_key=self.typesafe_api_key)
                print("[ROUTER] Khởi tạo thành công TypeSafe AI (Jev System One Model) từ file prompt .md!")
            except ImportError:
                print("[ROUTER] Chưa cài thư viện 'typesafe-sdk'. Vui lòng chạy: pip install typesafe-sdk")
            except Exception as e:
                print(f"[ROUTER] Không thể khởi tạo TypeSafeClient: {e}")

        # Cấu hình OpenRouter làm fallback nhẹ nhàng và tốc độ cao
        self.openrouter_api_key = os.getenv("OPENROUTER_API_KEY", "").strip()
        self.openrouter_client = None
        self.openrouter_model = os.getenv("QUERY_REWRITER_MODEL") or os.getenv("OPENROUTER_MODEL", "deepseek/deepseek-chat")
        if self.openrouter_api_key and self.openrouter_api_key != "your_openrouter_api_key_here":
            try:
                from openai import OpenAI
                self.openrouter_client = OpenAI(
                    api_key=self.openrouter_api_key,
                    base_url=os.getenv("OPENROUTER_BASE_URL", "https://openrouter.ai/api/v1"),
                    default_headers={
                        "HTTP-Referer": "http://localhost:8000",
                        "X-Title": "DMT Legal GraphRAG"
                    }
                )
                print(f"[ROUTER] OpenRouter Fallback đã sẵn sàng (Model: {self.openrouter_model})")
            except Exception as e:
                print(f"[ROUTER] Không thể nạp OpenRouter client: {e}")

        if not self.typesafe_client and not self.openrouter_client:
            print("[ROUTER] Query Analyzer sẽ chạy chế độ Local LLM (Qwen).")

    def _get_local_llm(self) -> Llama:
        """Lazy load Local LLM chỉ khi thực sự cần (tiết kiệm VRAM khi dùng Jev)"""
        if self._llm is None:
            self._llm = LocalLLMEngine.get_llm()
        return self._llm

    def _analyze_with_jev(self, user_query: str) -> Optional[Dict[str, Any]]:
        """Sử dụng mô hình Jev để phân loại"""
        if not self.typesafe_client:
            return None

        try:
            from typesafe_sdk import Choice

            intent_cfg = self.jev_config.get("intent", {})
            complexity_cfg = self.jev_config.get("complexity", {})

            # Chỉ hỏi 2 câu hỏi Choice cốt lõi, không dùng thêm Noul để triệt tiêu mọi mâu thuẫn
            response = self.typesafe_client.system_one(
                state={"query": user_query},
                questions={
                    "intent": Choice(
                        instructions=intent_cfg.get("instructions", "Phân loại ý định của người dùng."),
                        criteria=intent_cfg.get("criteria", {})
                    ),
                    "complexity": Choice(
                        instructions=complexity_cfg.get("instructions", "Đánh giá mức độ phức tạp của câu hỏi."),
                        criteria=complexity_cfg.get("criteria", {})
                    )
                }
            )

            intent_choice = response.choices.get("intent")
            complexity_choice = response.choices.get("complexity")

            intent = getattr(intent_choice, "choice", None) or getattr(intent_choice, "value", None) or str(intent_choice)
            complexity = getattr(complexity_choice, "choice", None) or getattr(complexity_choice, "value", None) or str(complexity_choice)
            confidence = getattr(intent_choice, "confidence", 1.0)
            if confidence is None:
                confidence = 1.0

            # Chỉ LEGAL_QUERY mới cần RAG tra cứu văn bản
            needs_retrieval = (intent == "LEGAL_QUERY")

            direct_response = ""
            if intent == "GREETING":
                direct_response = "Xin chào! Tôi là trợ lý AI tra cứu pháp luật Việt Nam. Tôi có thể hỗ trợ gì cho bạn về các quy định pháp luật hôm nay?"
            elif intent == "OUT_OF_SCOPE":
                direct_response = "Tôi là trợ lý AI chuyên về Pháp luật Việt Nam. Tôi chỉ có thể giải đáp các vấn đề liên quan đến quy định, thủ tục và tranh chấp pháp lý."

            return {
                "raw_query": user_query,
                "intent": intent,
                "is_legal": intent == "LEGAL_QUERY",
                "complexity": complexity if intent == "LEGAL_QUERY" else "NONE",
                "needs_retrieval": needs_retrieval,
                "direct_response": direct_response,
                "reason": f"Jev System One (Confidence: {round(confidence, 3)})"
            }

        except Exception as jev_err:
            print(f"[JEV] Phân loại bằng Jev gặp lỗi ({jev_err}), tự động chuyển về Local LLM...")
            return None

    def analyze(self, user_query: str) -> Dict[str, Any]:
        """Phân tích câu hỏi: Ưu tiên Jev System One, Fallback sang Local LLM"""
        clean_query = user_query.strip()

        # Phân tích qua Jev
        jev_result = self._analyze_with_jev(clean_query)
        if jev_result is not None:
            return jev_result

        # Phân tích qua Cloud API (OpenRouter - DeepSeek) nhẹ, 0MB RAM, 0.3s
        if self.openrouter_client:
            try:
                print(f"[ROUTER] Đang phân tích ý định qua OpenRouter ({self.openrouter_model})...")
                messages = [
                    {"role": "system", "content": SYSTEM_PROMPT},
                    {"role": "user", "content": f"Câu hỏi của người dùng: \"{clean_query}\""}
                ]
                response = self.openrouter_client.chat.completions.create(
                    model=self.openrouter_model,
                    messages=messages,
                    response_format={"type": "json_object"},
                    temperature=0.1,
                    max_tokens=256
                )
                raw_output = response.choices[0].message.content.strip()
                return self._format_result(raw_output, clean_query)
            except Exception as api_err:
                print(f"[ROUTER] Lỗi gọi OpenRouter Analyzer ({api_err}), thử chuyển sang Local Qwen...")

        # Fallback sang Qwen Local LLM (chỉ khi hoàn toàn offline)
        messages = [
            {"role": "system", "content": SYSTEM_PROMPT},
            {"role": "user", "content": f"Câu hỏi của người dùng: \"{clean_query}\""}
        ]

        try:
            local_llm = self._get_local_llm()
            response = local_llm.create_chat_completion(
                messages=messages,
                response_format={"type": "json_object"},
                temperature=0.1,
                max_tokens=256
            )

            raw_output = response["choices"][0]["message"]["content"].strip()
            return self._format_result(raw_output, clean_query)
        except Exception as e:
            return {
                "raw_query": clean_query,
                "intent": "SYSTEM_ERROR",
                "is_legal": False,
                "complexity": "NONE",
                "needs_retrieval": False,
                "direct_response": "Hệ thống đang gặp sự cố khi phân tích câu hỏi của bạn. Vui lòng thử lại hoặc diễn đạt lại câu hỏi rõ ràng hơn.",
                "reason": f"Lỗi giải mã cấu trúc JSON hoặc gián đoạn mô hình: {str(e)}"
            }

    def _format_result(self, raw_json_str: str, original_query: str) -> Dict[str, Any]:
        try:
            parsed = json.loads(raw_json_str)
            intent = parsed.get("intent", "OUT_OF_SCOPE")
            if intent not in ["LEGAL_QUERY", "GREETING", "OUT_OF_SCOPE"]:
                intent = "OUT_OF_SCOPE"

            complexity = parsed.get("complexity", "NONE")
            if intent == "LEGAL_QUERY" and complexity not in ["SIMPLE", "COMPLEX"]:
                complexity = "SIMPLE"

            return {
                "raw_query": original_query,
                "intent": intent,
                "is_legal": intent == "LEGAL_QUERY",
                "complexity": complexity if intent == "LEGAL_QUERY" else "NONE",
                "needs_retrieval": intent == "LEGAL_QUERY",
                "direct_response": parsed.get("direct_response", "").strip(),
                "reason": parsed.get("reason", "").strip()
            }
        except Exception as e:
            return {
                "raw_query": original_query,
                "intent": "SYSTEM_ERROR",
                "is_legal": False,
                "complexity": "NONE",
                "needs_retrieval": False,
                "direct_response": "Hệ thống đang gặp sự cố khi phân tích câu hỏi của bạn. Vui lòng thử lại hoặc diễn đạt lại câu hỏi rõ ràng hơn.",
                "reason": f"Lỗi giải mã cấu trúc JSON: {str(e)}"
            }


if __name__ == "__main__":
    analyzer = LegalQueryAnalyzer()

    sample_queries = [
        "Xin chào, bạn có thể giúp tôi tìm hiểu về luật đất đai không?",
        "Hôm nay trời nắng hay mưa vậy?",
        "Mức phạt vi phạm nồng độ cồn kịch khung đối với ô tô là bao nhiêu tiền?",
        "Bố mẹ tôi mất không để lại di chúc, nhà đất đang có tranh chấp giữa các anh em và một người con riêng của bố thì phân chia thế nào?",
        "Cảm ơn bạn nhiều nhé!"
    ]

    print("KIỂM THỬ MODULE PHÂN TÍCH TRUY VẤN (QUERY ANALYZER)")

    for query in sample_queries:
        result = analyzer.analyze(query)
        print(f"\n Query: {result['raw_query']}")
        print(f" -> Intent: {result['intent']} | Cần RAG: {result['needs_retrieval']}")
        print(f" -> Độ phức tạp: {result['complexity']}")
        print(f" -> Lý do: {result['reason']}")
        if result["direct_response"]:
            print(f" -> Phản hồi trực tiếp: {result['direct_response']}")
