"""知识库 API 路由"""

from typing import List, Optional
from fastapi import APIRouter, Depends, HTTPException, status, Query
from sqlalchemy.ext.asyncio import AsyncSession

from app.core.database import get_db
from app.core.security import get_current_user_id


router = APIRouter(prefix="/knowledge", tags=["知识库"])


# 知识分类
@router.get("/categories")
async def get_categories():
    """获取知识分类"""
    return {
        "categories": [
            {"id": "symptom", "name": "症状分析", "icon": "stethoscope"},
            {"id": "drug", "name": "用药咨询", "icon": "pill"},
            {"id": "report", "name": "报告解读", "icon": "document"},
            {"id": "lifestyle", "name": "健康生活", "icon": "heart"},
            {"id": "knowledge", "name": "医学知识", "icon": "book"},
        ]
    }


@router.get("/search")
async def search_knowledge(
    q: str = Query(..., min_length=1, description="搜索关键词"),
    category: Optional[str] = Query(None, description="分类过滤"),
    limit: int = Query(10, ge=1, le=50),
    offset: int = Query(0, ge=0),
):
    """
    搜索医学知识
    
    注意：此接口直接搜索数据库
    实际 RAG 检索在 Agent 对话时通过 /api/chat/stream 使用
    """
    # 返回示例数据，实际应该从 ChromaDB 和 PostgreSQL 检索
    return {
        "items": [],
        "total": 0,
        "query": q,
        "category": category,
    }


@router.get("/articles/{article_id}")
async def get_article(
    article_id: int,
    db: AsyncSession = Depends(get_db),
):
    """获取知识文章详情"""
    # 实际实现应该从数据库检索
    raise HTTPException(
        status_code=status.HTTP_404_NOT_FOUND,
        detail="文章不存在",
    )
