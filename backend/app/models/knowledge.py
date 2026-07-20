"""知识库模型"""

from datetime import datetime
from typing import Optional

from sqlalchemy import String, Integer, DateTime, Text, Boolean

from app.core.database import Base


class MedicalKnowledge(Base):
    """医学知识模型"""
    __tablename__ = "medical_knowledge"

    id: Mapped[int] = mapped_column(Integer, primary_key=True, index=True)
    title: Mapped[str] = mapped_column(String(255), nullable=False)
    content: Mapped[str] = mapped_column(Text, nullable=False)
    category: Mapped[str] = mapped_column(String(100), index=True, nullable=False)
    subcategory: Mapped[Optional[str]] = mapped_column(String(100), nullable=True)
    tags: Mapped[Optional[str]] = mapped_column(Text, nullable=True)  # JSON 格式
    source: Mapped[Optional[str]] = mapped_column(String(500), nullable=True)
    source_url: Mapped[Optional[str]] = mapped_column(String(500), nullable=True)
    is_published: Mapped[bool] = mapped_column(Boolean, default=True)
    view_count: Mapped[int] = mapped_column(Integer, default=0)
    created_at: Mapped[datetime] = mapped_column(DateTime, default=datetime.utcnow)
    updated_at: Mapped[datetime] = mapped_column(DateTime, default=datetime.utcnow, onupdate=datetime.utcnow)

    def __repr__(self):
        return f"<MedicalKnowledge(id={self.id}, title={self.title})>"


class HealthReport(Base):
    """体检报告模板模型"""
    __tablename__ = "health_reports"

    id: Mapped[int] = mapped_column(Integer, primary_key=True, index=True)
    user_id: Mapped[int] = mapped_column(Integer, index=True, nullable=False)
    report_title: Mapped[str] = mapped_column(String(255), nullable=False)
    report_date: Mapped[Optional[datetime]] = mapped_column(DateTime, nullable=True)
    report_content: Mapped[str] = mapped_column(Text, nullable=False)  # JSON 格式存储报告内容
    interpretation: Mapped[Optional[str]] = mapped_column(Text, nullable=True)  # AI 解读
    created_at: Mapped[datetime] = mapped_column(DateTime, default=datetime.utcnow)
    updated_at: Mapped[datetime] = mapped_column(DateTime, default=datetime.utcnow, onupdate=datetime.utcnow)

    def __repr__(self):
        return f"<HealthReport(id={self.id}, report_title={self.report_title})>"
