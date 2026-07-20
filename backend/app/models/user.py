"""用户模型"""

from datetime import datetime
from typing import List, Optional

from sqlalchemy import String, Integer, DateTime, Boolean, Text, Float
from sqlalchemy.orm import Mapped, mapped_column, relationship

from app.core.database import Base


class User(Base):
    """用户模型"""
    __tablename__ = "users"

    id: Mapped[int] = mapped_column(Integer, primary_key=True, index=True)
    username: Mapped[str] = mapped_column(String(50), unique=True, index=True, nullable=False)
    email: Mapped[str] = mapped_column(String(100), unique=True, index=True, nullable=False)
    hashed_password: Mapped[str] = mapped_column(String(255), nullable=False)
    full_name: Mapped[Optional[str]] = mapped_column(String(100), nullable=True)
    is_active: Mapped[bool] = mapped_column(Boolean, default=True)
    is_verified: Mapped[bool] = mapped_column(Boolean, default=False)
    created_at: Mapped[datetime] = mapped_column(DateTime, default=datetime.utcnow)
    updated_at: Mapped[datetime] = mapped_column(DateTime, default=datetime.utcnow, onupdate=datetime.utcnow)

    # 关系
    health_profile: Mapped[Optional["HealthProfile"]] = relationship(
        "HealthProfile", back_populates="user", uselist=False, cascade="all, delete-orphan"
    )
    allergies: Mapped[List["Allergy"]] = relationship(
        "Allergy", back_populates="user", cascade="all, delete-orphan"
    )
    chronic_diseases: Mapped[List["ChronicDisease"]] = relationship(
        "ChronicDisease", back_populates="user", cascade="all, delete-orphan"
    )
    medications: Mapped[List["Medication"]] = relationship(
        "Medication", back_populates="user", cascade="all, delete-orphan"
    )
    conversations: Mapped[List["Conversation"]] = relationship(
        "Conversation", back_populates="user", cascade="all, delete-orphan"
    )

    def __repr__(self):
        return f"<User(id={self.id}, username={self.username})>"


class HealthProfile(Base):
    """健康档案模型"""
    __tablename__ = "health_profiles"

    id: Mapped[int] = mapped_column(Integer, primary_key=True, index=True)
    user_id: Mapped[int] = mapped_column(Integer, unique=True, index=True, nullable=False)
    
    # 基本信息
    age: Mapped[Optional[int]] = mapped_column(Integer, nullable=True)
    gender: Mapped[Optional[str]] = mapped_column(String(20), nullable=True)  # male, female, other
    blood_type: Mapped[Optional[str]] = mapped_column(String(10), nullable=True)
    height: Mapped[Optional[Float]] = mapped_column(Float, nullable=True)  # cm
    weight: Mapped[Optional[Float]] = mapped_column(Float, nullable=True)  # kg
    
    # 健康状况
    smoking_status: Mapped[Optional[str]] = mapped_column(String(50), nullable=True)
    drinking_status: Mapped[Optional[str]] = mapped_column(String(50), nullable=True)
    exercise_frequency: Mapped[Optional[str]] = mapped_column(String(50), nullable=True)
    
    # 家族史
    family_history: Mapped[Optional[str]] = mapped_column(Text, nullable=True)
    
    # 其他信息
    notes: Mapped[Optional[str]] = mapped_column(Text, nullable=True)
    
    created_at: Mapped[datetime] = mapped_column(DateTime, default=datetime.utcnow)
    updated_at: Mapped[datetime] = mapped_column(DateTime, default=datetime.utcnow, onupdate=datetime.utcnow)

    # 关系
    user: Mapped["User"] = relationship("User", back_populates="health_profile")

    def __repr__(self):
        return f"<HealthProfile(id={self.id}, user_id={self.user_id})>"


class Allergy(Base):
    """过敏史模型"""
    __tablename__ = "allergies"

    id: Mapped[int] = mapped_column(Integer, primary_key=True, index=True)
    user_id: Mapped[int] = mapped_column(Integer, index=True, nullable=False)
    allergen: Mapped[str] = mapped_column(String(200), nullable=False)  # 过敏原名称
    severity: Mapped[Optional[str]] = mapped_column(String(50), nullable=True)  # mild, moderate, severe
    reaction: Mapped[Optional[str]] = mapped_column(Text, nullable=True)  # 反应症状
    notes: Mapped[Optional[str]] = mapped_column(Text, nullable=True)
    created_at: Mapped[datetime] = mapped_column(DateTime, default=datetime.utcnow)

    # 关系
    user: Mapped["User"] = relationship("User", back_populates="allergies")

    def __repr__(self):
        return f"<Allergy(id={self.id}, allergen={self.allergen})>"


class ChronicDisease(Base):
    """慢性病模型"""
    __tablename__ = "chronic_diseases"

    id: Mapped[int] = mapped_column(Integer, primary_key=True, index=True)
    user_id: Mapped[int] = mapped_column(Integer, index=True, nullable=False)
    disease_name: Mapped[str] = mapped_column(String(200), nullable=False)
    diagnosis_date: Mapped[Optional[datetime]] = mapped_column(DateTime, nullable=True)
    status: Mapped[Optional[str]] = mapped_column(String(50), nullable=True)  # active, managed, resolved
    notes: Mapped[Optional[str]] = mapped_column(Text, nullable=True)
    created_at: Mapped[datetime] = mapped_column(DateTime, default=datetime.utcnow)

    # 关系
    user: Mapped["User"] = relationship("User", back_populates="chronic_diseases")

    def __repr__(self):
        return f"<ChronicDisease(id={self.id}, disease_name={self.disease_name})>"


class Medication(Base):
    """用药记录模型"""
    __tablename__ = "medications"

    id: Mapped[int] = mapped_column(Integer, primary_key=True, index=True)
    user_id: Mapped[int] = mapped_column(Integer, index=True, nullable=False)
    medication_name: Mapped[str] = mapped_column(String(200), nullable=False)
    dosage: Mapped[Optional[str]] = mapped_column(String(100), nullable=True)
    frequency: Mapped[Optional[str]] = mapped_column(String(100), nullable=True)
    start_date: Mapped[Optional[datetime]] = mapped_column(DateTime, nullable=True)
    end_date: Mapped[Optional[datetime]] = mapped_column(DateTime, nullable=True)
    is_active: Mapped[bool] = mapped_column(Boolean, default=True)
    notes: Mapped[Optional[str]] = mapped_column(Text, nullable=True)
    created_at: Mapped[datetime] = mapped_column(DateTime, default=datetime.utcnow)

    # 关系
    user: Mapped["User"] = relationship("User", back_populates="medications")

    def __repr__(self):
        return f"<Medication(id={self.id}, medication_name={self.medication_name})>"
