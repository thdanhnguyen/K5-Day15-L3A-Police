from typing import List, Dict
from app.schemas.chat_schema import MessageItem

class ShortMemoryHandler:
    def __init__(self, max_history_turns: int = 3): # 3 là 3 cặp - 6 đoạn chat
        self.max_messages = max_history_turns * 2

    # Lấy danh sách các tin nhắn hợp lệ và cắt theo cửa sổ trượt
    def extract_recent_history(self, history: List[MessageItem]) -> List[Dict[str, str]]:
        if not history:
            return []

        # Chỉ lấy tối đa N tin nhắn mới nhất
        recent = history[-self.max_messages:]
        
        return [
            {"role": msg.role.strip().lower(), "content": msg.content.strip()}
            for msg in recent
            if msg.content.strip()
        ]


    # Biến đổi danh sách tin nhắn thành văn bản ngữ cảnh 
    def format_history_for_rewriter(self, history: List[MessageItem]) -> str:
        trimmed = self.extract_recent_history(history)
        if not trimmed:
            return ""

        formatted_lines = []
        for msg in trimmed:
            role_display = "Người dùng" if msg["role"] == "user" else "Trợ lý AI"
            formatted_lines.append(f"- {role_display}: {msg['content']}")

        return "\n".join(formatted_lines)