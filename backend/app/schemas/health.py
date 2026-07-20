"""健康档案 Pydantic Schema"""

from datetime import datetime
from typing import Optional, List
from pydantic import BaseModel, Field


class HealthProfileBase(BaseModel):
    """健康档案基础"""
    age: Optional[int] = Field(None, ge=0, le=150, description="年龄")
    gender: Optional[str] = Field(None, description="性别")
    blood_type: Optional[str] = Field(None, description="血型")
    height: Optional[float] = Field(None, ge=0, le=300, description="身高(cm)")
    weight: Optional[float] = Field(None, ge=0, le=500, description="体重(kg)")
    smoking_status: Optional[str] = Field(None, description="吸烟状况")
    drinking_status: Optional[str] = Field(None, description="饮酒状况")
    exercise_frequency: Optional[str] = Field(None, description="运动频率")
    family_history: Optional[str] = Field(None, description="家族病史")
    notes: Optional[str] = Field(None, description="备注")


class HealthProfileCreate(HealthProfileBase):
    """创建健康档案"""
    pass


class HealthProfileUpdate(BaseModel):
    """更新健康档案"""
    age: Optional[int] = Field(None, ge=0, le=150)
    gender: Optional[str] = None
    blood_type: Optional[str] = None
    height: Optional[float] = Field(None, ge=0, le=300)
    weight: Optional[float] = Field(None, ge=0, le=500)
    smoking_status: Optional[str] = None
    drinking_status: Optional[str] = None
    exercise_frequency: Optional[str] = None
    family_history: Optional[str] = None
    notes: Optional[str] = None


class HealthProfileResponse(HealthProfileBase):
    """健康档案响应"""
    id: int
    user_id: int
    created_at: datetime
    updated_at: datetime

    class Config:
        from_attributes = True


class AllergyBase(BaseModel):
    """过敏史基础"""
    allergen: str = Field(..., max_length=200, description="过敏原")
    severity: Optional[str] = Field(None, description="严重程度")
    reaction: Optional[str] = Field(None, description="反应症状")
    notes: Optional[str] = Field(None, description="备注")


class AllergyCreate(AllergyBase):
    """创建过敏记录"""
    pass


class AllergyResponse(AllergyBase):
    """过敏记录响应"""
    id: int
    user_id: int
    created_at: datetime

    class Config:
        from_attributes = True


class ChronicDiseaseBase(BaseModel):
    """慢性病基础"""
    disease_name: str = Field(..., max_length=200, description="疾病名称")
    diagnosis_date: Optional[datetime] = Field(None, description="诊断日期")
    status: Optional[str] = Field(None, description="状态")
    notes: Optional[str] = Field(None, description="备注")


class ChronicDiseaseCreate(ChronicDiseaseBase):
    """创建慢性病记录"""
    pass


class ChronicDiseaseResponse(ChronicDiseaseBase):
    """慢性病记录响应"""
    id: int
    user_id: int
    created_at: datetime

    class Config:
        from_attributes = True


class MedicationBase(BaseModel):
    """用药记录基础"""
    medication_name: str = Field(..., max_length=200, description="药物名称")
    dosage: Optional[str] = Field(None, description="剂量")
    frequency: Optional[str] = Field(None, description="频率")
    start_date: Optional[datetime] = Field(None, description="开始日期")
    end_date: Optional[datetime] = Field(None, description="结束日期")
    is_active: bool = True
    notes: Optional[str] = Field(None, description="备注")


class MedicationCreate(MedicationBase):
    """创建用药记录"""
    pass


class MedicationResponse(MedicationBase):
    """用药记录响应"""
    id: int
    user_id: int
    created_at: datetime

    class Config:
        from_attributes = True


class HealthProfileWithDetails(HealthProfileResponse):
    """完整健康档案（含详细信息）"""
    allergies: List[AllergyResponse] = []
    chronic_diseases: List[ChronicDiseaseResponse] = []
    medications: List[MedicationResponse] = []
