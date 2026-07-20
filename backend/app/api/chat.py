"""对话 API 路由"""

import json
from typing import List
from fastapi import APIRouter, Depends, HTTPException, status
from sqlalchemy.ext.asyncio import AsyncSession

from app.core.database import get_db
from app.core.security import get_current_user_id
from app.services.chat_service import ChatService
from app.schemas.chat import (
    ConversationResponse,
    ConversationDetailResponse,
    ConversationCreate,
    MessageResponse,
    ChatRequest,
)
from app.agents.orchestrator import AgentOrchestrator


router = APIRouter(prefix="/chat", tags=["对话"])


@router.get("/conversations", response_model=List[ConversationResponse])
async def get_conversations(
    user_id: int = Depends(get_current_user_id),
    db: AsyncSession = Depends(get_db),
    limit: int = 20,
    offset: int = 0,
):
    """获取对话列表"""
    chat_service = ChatService(db)
    conversations = await chat_service.get_conversations(user_id, limit, offset)
    return [ConversationResponse.model_validate(c) for c in conversations]


@router.get("/conversations/{conversation_id}", response_model=ConversationDetailResponse)
async def get_conversation(
    conversation_id: int,
    user_id: int = Depends(get_current_user_id),
    db: AsyncSession = Depends(get_db),
):
    """获取对话详情（含消息）"""
    chat_service = ChatService(db)
    conversation = await chat_service.get_conversation(conversation_id, user_id)
    if not conversation:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="对话不存在",
        )
    return ConversationDetailResponse.model_validate(conversation)


@router.post("/conversations", response_model=ConversationResponse, status_code=status.HTTP_201_CREATED)
async def create_conversation(
    conversation_data: ConversationCreate,
    user_id: int = Depends(get_current_user_id),
    db: AsyncSession = Depends(get_db),
):
    """创建新对话"""
    chat_service = ChatService(db)
    conversation = await chat_service.create_conversation(user_id, conversation_data)
    return ConversationResponse.model_validate(conversation)


@router.delete("/conversations/{conversation_id}", status_code=status.HTTP_204_NO_CONTENT)
async def delete_conversation(
    conversation_id: int,
    user_id: int = Depends(get_current_user_id),
    db: AsyncSession = Depends(get_db),
):
    """删除对话"""
    chat_service = ChatService(db)
    success = await chat_service.delete_conversation(conversation_id, user_id)
    if not success:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="对话不存在",
        )


@router.post("/stream")
async def chat_stream(
    request: ChatRequest,
    user_id: int = Depends(get_current_user_id),
    db: AsyncSession = Depends(get_db),
):
    """
    SSE 流式对话接口
    
    返回 SSE 流，包含以下事件：
    - chunk: 文本块
    - done: 完成
    - error: 错误
    """
    from fastapi.responses import StreamingResponse
    
    chat_service = ChatService(db)
    
    # 获取或创建对话
    if request.conversation_id:
        conversation = await chat_service.get_conversation(request.conversation_id, user_id)
        if not conversation:
            raise HTTPException(
                status_code=status.HTTP_404_NOT_FOUND,
                detail="对话不存在",
            )
    else:
        # 创建新对话，自动识别类型
        from app.agents.intent_parser import IntentParser
        
        intent_parser = IntentParser()
        consultation_type = intent_parser.classify_intent(request.message)
        
        conversation = await chat_service.create_conversation(
            user_id,
            ConversationCreate(
                title=request.message[:50] + "..." if len(request.message) > 50 else request.message,
                consultation_type=consultation_type,
            ),
        )
    
    # 保存用户消息
    await chat_service.create_message(
        conversation_id=conversation.id,
        role="user",
        content=request.message,
        consultation_type=conversation.consultation_type,
    )
    
    # 获取用户健康档案
    from app.services.health_service import HealthService
    health_service = HealthService(db)
    health_profile = await health_service.get_health_profile(user_id)
    
    # 调用 Agent 编排器
    orchestrator = AgentOrchestrator(db)
    
    async def generate():
        try:
            sources = []
            async for chunk in orchestrator.chat(
                user_id=user_id,
                message=request.message,
                conversation_id=conversation.id,
                consultation_type=conversation.consultation_type,
                health_profile=health_profile,
            ):
                if chunk.get("type") == "chunk":
                    content = chunk.get("content", "")
                    yield f"data: {json.dumps({'type': 'chunk', 'content': content})}\n\n"
                elif chunk.get("type") == "sources":
                    sources = chunk.get("sources", [])
                elif chunk.get("type") == "done":
                    # 保存助手消息
                    full_content = chunk.get("content", "")
                    if full_content:
                        await chat_service.create_message(
                            conversation_id=conversation.id,
                            role="assistant",
                            content=full_content,
                            consultation_type=conversation.consultation_type,
                            sources=json.dumps(sources) if sources else None,
                        )
                    yield f"data: {json.dumps({'type': 'done', 'conversation_id': conversation.id})}\n\n"
                elif chunk.get("type") == "error":
                    yield f"data: {json.dumps({'type': 'error', 'error': chunk.get('error')})}\n\n"
        except Exception as e:
            yield f"data: {json.dumps({'type': 'error', 'error': str(e)})}\n\n"
    
    return StreamingResponse(
        generate(),
        media_type="text/event-stream",
        headers={
            "Cache-Control": "no-cache",
            "Connection": "keep-alive",
            "X-Accel-Buffering": "no",
        },
    )
