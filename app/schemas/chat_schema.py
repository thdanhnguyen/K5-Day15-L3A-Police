from typing import List, Optional
from pydantic import BaseModel, Field

class MessageItem(BaseModel):
    role: str = Field(..., description="'user' hoặc 'assistant'")
    content: str = Field(..., description="Nội dung tin nhắn")

class ChatRequest(BaseModel):
    query: str = Field(..., min_length=1, description="Câu hỏi hiện tại của người dùng")
    # 3 - 5 lượt trao đổi gần nhất
    history: Optional[List[MessageItem]] = Field(default=[], description="Lịch sử chat gần nhất từ BE")
    session_id: Optional[str] = Field(default=None, description="Mã phiên của BE")