"""对话相关 Pydantic Schema"""

from datetime import datetime
from typing import Optional, List, Dict, Any
from pydantic import BaseModel, Field


class MessageBase(BaseModel):
    """消息基础"""
    role: str = Field(..., description="角色: user/assistant/system")
    content: str = Field(..., description="消息内容")
    consultation_type: Optional[str] = Field(None, description="咨询类型")


class MessageCreate(MessageBase):
    """创建消息"""
    pass


class MessageResponse(MessageBase):
    """消息响应"""
    id: int
    conversation_id: int
    sources: Optional[str] = None
    token_count: Optional[int] = None
    created_at: datetime

    class Config:
        from_attributes = True


class ConversationBase(BaseModel):
    """对话基础"""
    title: Optional[str] = Field(None, max_length=255, description="对话标题")
    consultation_type: str = Field(default="knowledge", description="咨询类型")


class ConversationCreate(ConversationBase):
    """创建对话"""
    pass


class ConversationResponse(ConversationBase):
    """对话响应"""
    id: int
    user_id: int
    is_active: bool
    created_at: datetime
    updated_at: datetime

    class Config:
        from_attributes = True


class ConversationDetailResponse(ConversationResponse):
    """对话详情（含消息）"""
    messages: List[MessageResponse] = []


class ChatRequest(BaseModel):
    """聊天请求"""
    message: str = Field(..., min_length=1, max_length=5000, description="用户消息")
    conversation_id: Optional[int] = Field(None, description="对话ID，新对话传null")
    consultation_type: Optional[str] = Field(None, description="咨询类型")


class ChatResponse(BaseModel):
    """聊天响应（非流式）"""
    message: str
    consultation_type: str
    sources: List[Dict[str, Any]] = []
    conversation_id: int


class ChatStreamChunk(BaseModel):
    """流式聊天块"""
    type: str = Field(..., description="chunk/error/done")
    content: Optional[str] = Field(None, description="内容")
    sources: Optional[List[Dict[str, Any]]] = Field(None, description="来源")
    conversation_id: Optional[int] = Field(None, description="对话ID")
    error: Optional[str] = Field(None, description="错误信息")
