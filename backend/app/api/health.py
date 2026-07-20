"""健康档案 API 路由"""

from typing import List
from fastapi import APIRouter, Depends, HTTPException, status
from sqlalchemy.ext.asyncio import AsyncSession

from app.core.database import get_db
from app.core.security import get_current_user_id
from app.services.health_service import HealthService
from app.schemas.health import (
    HealthProfileResponse,
    HealthProfileCreate,
    HealthProfileUpdate,
    HealthProfileWithDetails,
    AllergyCreate,
    AllergyResponse,
    ChronicDiseaseCreate,
    ChronicDiseaseResponse,
    MedicationCreate,
    MedicationResponse,
)


router = APIRouter(prefix="/health", tags=["健康档案"])


# 健康档案
@router.get("/profile", response_model=HealthProfileWithDetails)
async def get_health_profile(
    user_id: int = Depends(get_current_user_id),
    db: AsyncSession = Depends(get_db),
):
    """获取健康档案（含详细信息）"""
    health_service = HealthService(db)
    profile = await health_service.get_health_profile(user_id)
    if not profile:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="健康档案不存在",
        )
    return HealthProfileWithDetails.model_validate(profile)


@router.post("/profile", response_model=HealthProfileResponse, status_code=status.HTTP_201_CREATED)
async def create_health_profile(
    profile_data: HealthProfileCreate,
    user_id: int = Depends(get_current_user_id),
    db: AsyncSession = Depends(get_db),
):
    """创建健康档案"""
    health_service = HealthService(db)
    
    # 检查是否已存在
    existing_profile = await health_service.get_health_profile(user_id)
    if existing_profile:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="健康档案已存在",
        )
    
    profile = await health_service.create_health_profile(user_id, profile_data)
    return HealthProfileResponse.model_validate(profile)


@router.put("/profile", response_model=HealthProfileResponse)
async def update_health_profile(
    profile_data: HealthProfileUpdate,
    user_id: int = Depends(get_current_user_id),
    db: AsyncSession = Depends(get_db),
):
    """更新健康档案"""
    health_service = HealthService(db)
    profile = await health_service.update_health_profile(user_id, profile_data)
    if not profile:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="健康档案不存在",
        )
    return HealthProfileResponse.model_validate(profile)


# 过敏史
@router.get("/allergies", response_model=List[AllergyResponse])
async def get_allergies(
    user_id: int = Depends(get_current_user_id),
    db: AsyncSession = Depends(get_db),
):
    """获取过敏史列表"""
    health_service = HealthService(db)
    return [AllergyResponse.model_validate(a) for a in await health_service.get_allergies(user_id)]


@router.post("/allergies", response_model=AllergyResponse, status_code=status.HTTP_201_CREATED)
async def create_allergy(
    allergy_data: AllergyCreate,
    user_id: int = Depends(get_current_user_id),
    db: AsyncSession = Depends(get_db),
):
    """添加过敏记录"""
    health_service = HealthService(db)
    allergy = await health_service.create_allergy(user_id, allergy_data)
    return AllergyResponse.model_validate(allergy)


@router.delete("/allergies/{allergy_id}", status_code=status.HTTP_204_NO_CONTENT)
async def delete_allergy(
    allergy_id: int,
    user_id: int = Depends(get_current_user_id),
    db: AsyncSession = Depends(get_db),
):
    """删除过敏记录"""
    health_service = HealthService(db)
    success = await health_service.delete_allergy(allergy_id, user_id)
    if not success:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="过敏记录不存在",
        )


# 慢性病
@router.get("/diseases", response_model=List[ChronicDiseaseResponse])
async def get_chronic_diseases(
    user_id: int = Depends(get_current_user_id),
    db: AsyncSession = Depends(get_db),
):
    """获取慢性病列表"""
    health_service = HealthService(db)
    return [ChronicDiseaseResponse.model_validate(d) for d in await health_service.get_chronic_diseases(user_id)]


@router.post("/diseases", response_model=ChronicDiseaseResponse, status_code=status.HTTP_201_CREATED)
async def create_chronic_disease(
    disease_data: ChronicDiseaseCreate,
    user_id: int = Depends(get_current_user_id),
    db: AsyncSession = Depends(get_db),
):
    """添加慢性病记录"""
    health_service = HealthService(db)
    disease = await health_service.create_chronic_disease(user_id, disease_data)
    return ChronicDiseaseResponse.model_validate(disease)


@router.delete("/diseases/{disease_id}", status_code=status.HTTP_204_NO_CONTENT)
async def delete_chronic_disease(
    disease_id: int,
    user_id: int = Depends(get_current_user_id),
    db: AsyncSession = Depends(get_db),
):
    """删除慢性病记录"""
    health_service = HealthService(db)
    success = await health_service.delete_chronic_disease(disease_id, user_id)
    if not success:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="慢性病记录不存在",
        )


# 用药记录
@router.get("/medications", response_model=List[MedicationResponse])
async def get_medications(
    user_id: int = Depends(get_current_user_id),
    db: AsyncSession = Depends(get_db),
):
    """获取用药记录列表"""
    health_service = HealthService(db)
    return [MedicationResponse.model_validate(m) for m in await health_service.get_medications(user_id)]


@router.post("/medications", response_model=MedicationResponse, status_code=status.HTTP_201_CREATED)
async def create_medication(
    medication_data: MedicationCreate,
    user_id: int = Depends(get_current_user_id),
    db: AsyncSession = Depends(get_db),
):
    """添加用药记录"""
    health_service = HealthService(db)
    medication = await health_service.create_medication(user_id, medication_data)
    return MedicationResponse.model_validate(medication)


@router.delete("/medications/{medication_id}", status_code=status.HTTP_204_NO_CONTENT)
async def delete_medication(
    medication_id: int,
    user_id: int = Depends(get_current_user_id),
    db: AsyncSession = Depends(get_db),
):
    """删除用药记录"""
    health_service = HealthService(db)
    success = await health_service.delete_medication(medication_id, user_id)
    if not success:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="用药记录不存在",
        )
