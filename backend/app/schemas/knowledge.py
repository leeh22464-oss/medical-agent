"""知识库 Pydantic Schema"""

from datetime import datetime
from typing import Optional, List
from pydantic import BaseModel, Field


class KnowledgeBase(BaseModel):
    """知识基础"""
    title: str = Field(..., max_length=255, description="标题")
    content: str = Field(..., description="内容")
    category: str = Field(..., max_length=100, description="分类")
    subcategory: Optional[str] = Field(None, max_length=100, description="子分类")
    tags: Optional[List[str]] = Field(None, description="标签")
    source: Optional[str] = Field(None, max_length=500, description="来源")
    source_url: Optional[str] = Field(None, max_length=500, description="来源URL")


class KnowledgeCreate(KnowledgeBase):
    """创建知识"""
    pass


class KnowledgeResponse(KnowledgeBase):
    """知识响应"""
    id: int
    is_published: bool
    view_count: int
    created_at: datetime
    updated_at: datetime

    class Config:
        from_attributes = True


class KnowledgeSearch(BaseModel):
    """知识搜索"""
    query: str = Field(..., min_length=1, description="搜索关键词")
    category: Optional[str] = Field(None, description="分类过滤")
    limit: int = Field(default=10, ge=1, le=50, description="返回数量")
    offset: int = Field(default=0, ge=0, description="偏移量")


class KnowledgeSearchResult(BaseModel):
    """知识搜索结果"""
    items: List[KnowledgeResponse]
    total: int
    query: str


class HealthReportBase(BaseModel):
    """体检报告基础"""
    report_title: str = Field(..., max_length=255, description="报告标题")
    report_date: Optional[datetime] = Field(None, description="报告日期")
    report_content: str = Field(..., description="报告内容(JSON)")
    interpretation: Optional[str] = Field(None, description="AI解读")


class HealthReportCreate(HealthReportBase):
    """创建体检报告"""
    pass


class HealthReportResponse(HealthReportBase):
    """体检报告响应"""
    id: int
    user_id: int
    created_at: datetime
    updated_at: datetime

    class Config:
        from_attributes = True


class HealthReportUpload(BaseModel):
    """体检报告上传"""
    report_title: str = Field(..., max_length=255, description="报告标题")
    report_date: Optional[datetime] = Field(None, description="报告日期")
    report_content: str = Field(..., description="报告内容(JSON格式)")
