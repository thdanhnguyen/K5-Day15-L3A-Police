import os
from pathlib import Path
from typing import List, Dict, Any, Optional
from openai import OpenAI
from app.core.llm_engine import LocalLLMEngine
from app.schemas.chat_schema import MessageItem

PROMPTS_DIR = Path("app/prompts")
LLM_PROMPT_PATH = PROMPTS_DIR / "api_llm_complex_generator_prompt.md"
QWEN_PROMPT_PATH = PROMPTS_DIR / "qwen_local_generator_prompt.md"
CASUAL_PROMPT_PATH = PROMPTS_DIR / "casual_chat_prompt.md"


class LegalAnswerGenerator:
    def __init__(self):
        # Nạp các template prompt
        self.complex_prompt_template = self._read_prompt_file(LLM_PROMPT_PATH)
        self.qwen_prompt_template = self._read_prompt_file(QWEN_PROMPT_PATH)
        self.casual_prompt_template = self._read_prompt_file(CASUAL_PROMPT_PATH)

        # Local Engine (Lazy load)
        self._local_llm = None

        # OpenRouter Client (dùng chung cho mọi Cloud LLMs)
        openrouter_key = os.getenv("OPENROUTER_API_KEY")
        self.openrouter_model = os.getenv("OPENROUTER_MODEL", "google/gemini-2.5-flash")
        self.openrouter_base_url = os.getenv("OPENROUTER_BASE_URL", "https://openrouter.ai/api/v1")

        if openrouter_key:
            self.openrouter_client = OpenAI(
                api_key=openrouter_key,
                base_url=self.openrouter_base_url,
                default_headers={
                    "HTTP-Referer": "http://localhost:8000",
                    "X-Title": "DMT Legal GraphRAG"
                }
            )
            print(f"Generator sẵn sàng với OpenRouter (Model: {self.openrouter_model})")
        else:
            self.openrouter_client = None
            print("Chưa cấu hình OPENROUTER_API_KEY, hệ thống sẽ sử dụng Qwen Local làm mặc định.")

    def _read_prompt_file(self, path: Path) -> str:
        if not path.exists():
            raise FileNotFoundError(f"Không tìm thấy template: {path}")
        with open(path, "r", encoding="utf-8") as f:
            return f.read()

    def _format_history(self, history: Optional[List[MessageItem]]) -> str:
        if not history:
            return "Không có lịch sử trước đó."
        recent = history[-6:]
        lines = []
        for msg in recent:
            role = "Người dùng" if msg.role.lower() == "user" else "Trợ lý AI"
            lines.append(f"- {role}: {msg.content.strip()}")
        return "\n".join(lines)

    def _format_chunks(self, chunks: List[Dict[str, Any]]) -> str:
        if not chunks:
            return "Không có trích đoạn văn bản nào."
        formatted = []
        for i, c in enumerate(chunks, 1):
            doc = c.get("doc_name", "Không rõ")
            art = c.get("article_id", "")
            title = c.get("article_title", "")
            content = c.get("enriched_context") or c.get("content", "")
            header = f"[{i}] {doc} ({art}{' - ' + title if title else ''}):"
            formatted.append(f"{header}\n{content}")
        return "\n\n".join(formatted)

    # Thực thi gọi Cloud LLM qua OpenRouter với max_tokens kiểm soát chặt chẽ
    def _call_cloud_llm(self, system_content: str, user_content: str, max_tokens: int = 2048) -> str:
        if not self.openrouter_client:
            raise RuntimeError("Chưa cấu hình OPENROUTER_API_KEY trong file .env!")

        print(f"[ROUTER] Đang gọi OpenRouter ({self.openrouter_model}) với max_tokens={max_tokens}...")
        try:
            res = self.openrouter_client.chat.completions.create(
                model=self.openrouter_model,
                messages=[
                    {"role": "system", "content": system_content},
                    {"role": "user", "content": user_content}
                ],
                temperature=0.1,
                max_tokens=max_tokens
            )
            return res.choices[0].message.content.strip()
        except Exception as e:
            # Fallback sang model deepseek/deepseek-chat nếu model chính quá tải hoặc gặp sự cố
            fallback_model = os.getenv("QUERY_REWRITER_MODEL", "deepseek/deepseek-chat")
            if fallback_model != self.openrouter_model:
                print(f"[ROUTER WARNING] Lỗi gọi {self.openrouter_model} ({e}), đang thử lại với {fallback_model}...")
                res = self.openrouter_client.chat.completions.create(
                    model=fallback_model,
                    messages=[
                        {"role": "system", "content": system_content},
                        {"role": "user", "content": user_content}
                    ],
                    temperature=0.1,
                    max_tokens=max_tokens
                )
                return res.choices[0].message.content.strip()
            raise e

    def _get_local_llm(self):
        """Lazy load Local LLM khi cần fallback (tiết kiệm VRAM khi chạy API)"""
        if self._local_llm is None:
            self._local_llm = LocalLLMEngine.get_llm()
        return self._local_llm

    # Phản hồi chào hỏi / từ chối ngoài phạm vi
    def generate_casual(self, query: str, history: Optional[List[MessageItem]] = None) -> str:
        history_str = self._format_history(history)
        system_content = self.casual_prompt_template.format(chat_history=history_str)

        # 1. Chế độ API: Dùng OpenRouter
        if self.openrouter_client:
            try:
                model = os.getenv("QUERY_REWRITER_MODEL", "deepseek/deepseek-chat")
                print(f"[CASUAL] Đang tạo phản hồi nhanh qua OpenRouter ({model})...")
                res = self.openrouter_client.chat.completions.create(
                    model=model,
                    messages=[
                        {"role": "system", "content": system_content},
                        {"role": "user", "content": query}
                    ],
                    temperature=0.3,
                    max_tokens=256
                )
                return res.choices[0].message.content.strip()
            except Exception as e:
                print(f"[CASUAL LỖI] Gọi OpenRouter thất bại ({e}), chuyển sang dùng Qwen Local...")

        # 2. Chế độ Local: Dùng Qwen Local
        local_llm = self._get_local_llm()
        response = local_llm.create_chat_completion(
            messages=[
                {"role": "system", "content": system_content},
                {"role": "user", "content": query}
            ],
            temperature=0.3,
            max_tokens=256
        )
        return response["choices"][0]["message"]["content"].strip()

    # Sinh câu trả lời tư vấn pháp luật
    def generate(
        self,
        query: str,
        complexity: str,
        retrieved_chunks: List[Dict[str, Any]],
        graph_context: str,
        history: Optional[List[MessageItem]] = None
    ) -> str:
        chunks_str = self._format_chunks(retrieved_chunks)
        history_str = self._format_history(history)

        # Ưu tiên OpenRouter 
        if self.openrouter_client:
            try:
                template = self.complex_prompt_template if complexity == "COMPLEX" else self.qwen_prompt_template
                system_content = template.format(
                    chat_history=history_str,
                    retrieved_chunks=chunks_str,
                    graph_context=graph_context
                )
                max_toks = 2048 if complexity == "COMPLEX" else 1024
                return self._call_cloud_llm(
                    system_content=system_content,
                    user_content=f"Tình huống pháp lý: {query}",
                    max_tokens=max_toks
                )
            except Exception as cloud_err:
                print(f"[FALLBACK] Gọi OpenRouter thất bại ({cloud_err}), chuyển sang dùng Qwen Local...")

        # Nhánh Fallback: Qwen Local 
        print("[ROUTER] Kích hoạt Qwen Local...")
        system_content = self.qwen_prompt_template.format(
            chat_history=history_str,
            retrieved_chunks=chunks_str,
            graph_context=graph_context
        )
        local_llm = self._get_local_llm()
        response = local_llm.create_chat_completion(
            messages=[
                {"role": "system", "content": system_content},
                {"role": "user", "content": f"Câu hỏi: {query}"}
            ],
            temperature=0.2,
            max_tokens=1024
        )
        return response["choices"][0]["message"]["content"].strip()
