"""对话服务"""

from typing import List, Optional
from datetime import datetime

from sqlalchemy import select, desc, update
from sqlalchemy.orm import selectinload
from sqlalchemy.ext.asyncio import AsyncSession

from app.models import Conversation, Message
from app.schemas.chat import ConversationCreate, ChatRequest


class ChatService:
    """对话服务"""

    def __init__(self, db: AsyncSession):
        self.db = db

    async def get_conversation(self, conversation_id: int, user_id: int) -> Optional[Conversation]:
        """获取对话"""
        result = await self.db.execute(
            select(Conversation)
            .options(selectinload(Conversation.messages))
            .where(Conversation.id == conversation_id, Conversation.user_id == user_id)
        )
        return result.scalar_one_or_none()

    async def get_conversations(
        self, user_id: int, limit: int = 20, offset: int = 0
    ) -> List[Conversation]:
        """获取对话列表"""
        result = await self.db.execute(
            select(Conversation)
            .where(Conversation.user_id == user_id)
            .order_by(desc(Conversation.updated_at))
            .offset(offset)
            .limit(limit)
        )
        return list(result.scalars().all())

    async def create_conversation(
        self, user_id: int, conversation_data: ConversationCreate
    ) -> Conversation:
        """创建对话"""
        conversation = Conversation(
            user_id=user_id,
            title=conversation_data.title,
            consultation_type=conversation_data.consultation_type,
        )
        self.db.add(conversation)
        await self.db.commit()
        await self.db.refresh(conversation)
        return conversation

    async def update_conversation(
        self, conversation_id: int, user_id: int, title: str
    ) -> Optional[Conversation]:
        """更新对话"""
        result = await self.db.execute(
            select(Conversation).where(
                Conversation.id == conversation_id, Conversation.user_id == user_id
            )
        )
        conversation = result.scalar_one_or_none()
        if not conversation:
            return None
        
        conversation.title = title
        conversation.updated_at = datetime.utcnow()
        await self.db.commit()
        await self.db.refresh(conversation)
        return conversation

    async def delete_conversation(self, conversation_id: int, user_id: int) -> bool:
        """删除对话"""
        result = await self.db.execute(
            select(Conversation).where(
                Conversation.id == conversation_id, Conversation.user_id == user_id
            )
        )
        conversation = result.scalar_one_or_none()
        if not conversation:
            return False
        await self.db.delete(conversation)
        await self.db.commit()
        return True

    async def get_messages(
        self, conversation_id: int, user_id: int, limit: int = 50
    ) -> List[Message]:
        """获取消息列表"""
        result = await self.db.execute(
            select(Message)
            .where(Message.conversation_id == conversation_id)
            .order_by(Message.created_at)
            .limit(limit)
        )
        return list(result.scalars().all())

    async def create_message(
        self,
        conversation_id: int,
        role: str,
        content: str,
        consultation_type: Optional[str] = None,
        sources: Optional[str] = None,
        token_count: Optional[int] = None,
    ) -> Message:
        """创建消息"""
        message = Message(
            conversation_id=conversation_id,
            role=role,
            content=content,
            consultation_type=consultation_type,
            sources=sources,
            token_count=token_count,
        )
        self.db.add(message)
        
        # 更新对话时间
        await self.db.execute(
            update(Conversation)
            .where(Conversation.id == conversation_id)
            .values(updated_at=datetime.utcnow())
        )
        
        await self.db.commit()
        await self.db.refresh(message)
        return message
