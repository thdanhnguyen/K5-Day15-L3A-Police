import os
import json
from typing import Dict, Any, List, Optional
from openai import OpenAI
from llama_cpp import Llama
from app.core.llm_engine import LocalLLMEngine

REWRITER_SYSTEM_PROMPT = """Bạn là chuyên gia tinh chỉnh truy vấn và chuẩn hóa thuật ngữ pháp lý cho hệ thống Legal RAG Việt Nam của DMT Team.
Nhiệm vụ của bạn:
1. Phân tích câu hỏi hiện tại và lịch sử hội thoại (nếu có).
2. Phát hiện các vấn đề:
   - "COLLOQUIAL": Dùng khẩu ngữ/từ lóng dân gian (sổ đỏ, giật hụi, thổi cồn, quỵt nợ, đuổi việc...). Cần đổi sang thuật ngữ VBQPPL tương ứng (Giấy chứng nhận quyền sử dụng đất, họ/hụi/biêu/phường, nồng độ cồn, chiếm đoạt tài sản, đơn phương chấm dứt hợp đồng...).
   - "FOLLOW_UP": Câu hỏi nối tiếp phụ thuộc câu trước (VD: "Còn xe tải thì sao?", "Thời hạn bao lâu?"). Cần bổ sung chủ ngữ, vị ngữ từ lịch sử để thành câu hỏi độc lập.
   - "NARRATIVE": Mô tả dài dòng, kể chuyện đời thường. Cần cô đọng lại hành vi và quan hệ pháp luật cốt lõi.
   - "VAGUE": Quá ngắn hoặc thiếu định danh pháp lý (VD: "Có lấy lại cọc được không?").
   - "NONE": Câu hỏi đã chuẩn xác, rõ ràng hoặc đã viện dẫn thẳng số hiệu Điều, Khoản, Văn bản luật (VD: "Điều 5 Nghị định 100/2019/NĐ-CP").
3. Chấm điểm rewrite_score (0.0 đến 1.0):
   - 0.0 - 0.4: Câu hỏi đã rõ ràng, ít hoặc không cần sửa.
   - 0.5 - 1.0: Nhiều khẩu ngữ, câu hỏi nối tiếp hoặc tình huống dài cần viết lại triệt để.
4. Trích xuất danh sách các từ khóa thực thể (search_keywords) quan trọng phục vụ tìm kiếm BM25.

BẮT BUỘC trả lời duy nhất 1 chuỗi JSON hợp lệ theo định dạng:
{
  "rewrite_score": float từ 0.0 đến 1.0,
  "detected_issues": ["COLLOQUIAL" | "FOLLOW_UP" | "NARRATIVE" | "VAGUE" | "NONE"],
  "rewritten_query": "Câu hỏi đã chuẩn hóa độc lập bằng thuật ngữ VBQPPL (giữ nguyên số hiệu luật/điều nếu có)",
  "search_keywords": ["từ_khóa_1", "từ_khóa_2", "từ_khóa_3"]
}"""


class LegalQueryRewriter:
    def __init__(
        self,
        llm: Optional[Llama] = None,
        sensitivity_threshold: float = 0.5
    ):
        self._llm = llm
        self.threshold = sensitivity_threshold

        # Cấu hình OpenRouter cho tác vụ viết lại câu hỏi
        self.openrouter_api_key = os.getenv("OPENROUTER_API_KEY", "").strip()
        self.openrouter_client = None
        self.model_name = os.getenv("QUERY_REWRITER_MODEL", "deepseek/deepseek-chat")

        if self.openrouter_api_key and self.openrouter_api_key != "your_openrouter_api_key_here":
            try:
                self.openrouter_client = OpenAI(
                    api_key=self.openrouter_api_key,
                    base_url=os.getenv("OPENROUTER_BASE_URL", "https://openrouter.ai/api/v1"),
                    default_headers={
                        "HTTP-Referer": "http://localhost:8000",
                        "X-Title": "DMT Legal GraphRAG"
                    }
                )
                print(f"[REWRITER] Khởi tạo OpenRouter Client (Model: {self.model_name})")
            except Exception as e:
                print(f"[REWRITER CẢNH BÁO] Không thể khởi tạo OpenRouter Client: {e}")

        if not self.openrouter_client:
            print(f"[REWRITER] Sử dụng chế độ Local LLM (Sensitivity Threshold: {self.threshold}).")

    def _get_local_llm(self) -> Llama:
        """Lazy load Local LLM khi cần fallback (tiết kiệm VRAM)"""
        if self._llm is None:
            self._llm = LocalLLMEngine.get_llm()
        return self._llm

    def rewrite(self, query: str, history_context: str = "") -> Dict[str, Any]:
        """Viết lại câu hỏi: Ưu tiên OpenRouter (DeepSeek/Gemini), Fallback sang Qwen Local"""
        clean_query = query.strip()
        user_prompt = ""

        if history_context.strip():
            user_prompt += f"Lịch sử hội thoại gần nhất:\n{history_context.strip()}\n\n"

        user_prompt += f"Câu hỏi hiện tại của người dùng: \"{clean_query}\""

        messages = [
            {"role": "system", "content": REWRITER_SYSTEM_PROMPT},
            {"role": "user", "content": user_prompt}
        ]

        # 1. Thử gọi qua OpenRouter (DeepSeek / Gemini Flash)
        if self.openrouter_client:
            try:
                res = self.openrouter_client.chat.completions.create(
                    model=self.model_name,
                    messages=messages,
                    response_format={"type": "json_object"},
                    temperature=0.1,
                    max_tokens=300
                )
                raw_output = res.choices[0].message.content.strip()
                return self._format_result(raw_output, clean_query)
            except Exception as or_err:
                print(f"[REWRITER LỖI] Gọi OpenRouter thất bại ({or_err}), chuyển sang dùng Local LLM...")

        # 2. Fallback sang Qwen Local
        try:
            local_llm = self._get_local_llm()
            response = local_llm.create_chat_completion(
                messages=messages,
                response_format={"type": "json_object"},
                temperature=0.1,
                max_tokens=300
            )
            raw_output = response["choices"][0]["message"]["content"].strip()
            return self._format_result(raw_output, clean_query)

        except Exception as e:
            return {
                "original_query": clean_query,
                "needs_rewrite": False,
                "rewrite_score": 0.0,
                "threshold_applied": self.threshold,
                "detected_issues": ["SYSTEM_ERROR"],
                "final_search_query": clean_query,
                "search_keywords": [],
                "error": str(e)
            }

    def _format_result(self, raw_json_str: str, original_query: str) -> Dict[str, Any]:
        try:
            parsed = json.loads(raw_json_str)
            rewrite_score = float(parsed.get("rewrite_score", 0.0))
            rewritten_text = parsed.get("rewritten_query", original_query).strip()
            keywords = parsed.get("search_keywords", [])
            issues = parsed.get("detected_issues", ["NONE"])

            # Điều kiện kích hoạt viết lại: Vượt ngưỡng threshold và câu viết lại không rỗng
            is_rewritten = (rewrite_score >= self.threshold) and bool(rewritten_text)

            return {
                "original_query": original_query,
                "needs_rewrite": is_rewritten,
                "rewrite_score": round(rewrite_score, 2),
                "threshold_applied": self.threshold,
                "detected_issues": issues,
                "final_search_query": rewritten_text if is_rewritten else original_query,
                "search_keywords": keywords
            }
        except Exception as parse_err:
            return {
                "original_query": original_query,
                "needs_rewrite": False,
                "rewrite_score": 0.0,
                "threshold_applied": self.threshold,
                "detected_issues": ["PARSE_ERROR"],
                "final_search_query": original_query,
                "search_keywords": [],
                "error": str(parse_err)
            }


if __name__ == "__main__":
    rewriter = LegalQueryRewriter(sensitivity_threshold=0.5)

    test_scenarios = [
        {
            "history": "",
            "query": "Thủ tục làm sổ đỏ cho đất chưa có giấy tờ tốn bao nhiêu tiền?"
        },
        {
            "history": "- Người dùng: Mức phạt vượt đèn đỏ xe máy là bao nhiêu?\n- Trợ lý AI: Phạt tiền từ 800.000 đến 1.000.000 đồng.",
            "query": "Thế còn đối với ô tô thì sao bạn?"
        },
        {
            "history": "",
            "query": "Theo Điều 15 Luật Đất đai 2024 quy định về trách nhiệm của Nhà nước thế nào?"
        },
        {
            "history": "",
            "query": "Hôm qua đi làm bị sếp tự ý đuổi việc không báo trước 30 ngày thì đòi quyền lợi gì?"
        }
    ]

    print("KIỂM THỬ QUERY REWRITER TÍCH HỢP CONTEXT VÀ NGƯỠNG THRESHOLD")

    for case in test_scenarios:
        res = rewriter.rewrite(query=case["query"], history_context=case["history"])
        print(f"\n[GỐC]       : {res['original_query']}")
        print(f" -> Score   : {res['rewrite_score']} (Ngưỡng kích hoạt: {res['threshold_applied']})")
        print(f" -> Cần đổi : {res['needs_rewrite']} | Vấn đề: {res['detected_issues']}")
        print(f" -> SEARCH  : {res['final_search_query']}")
        print(f" -> KEYWORDS: {res['search_keywords']}")
