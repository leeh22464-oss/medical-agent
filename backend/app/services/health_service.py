"""健康档案服务"""

from typing import List, Optional
from datetime import datetime

from sqlalchemy import select
from sqlalchemy.orm import selectinload
from sqlalchemy.ext.asyncio import AsyncSession

from app.models import HealthProfile, Allergy, ChronicDisease, Medication
from app.schemas.health import (
    HealthProfileCreate,
    HealthProfileUpdate,
    AllergyCreate,
    ChronicDiseaseCreate,
    MedicationCreate,
)


class HealthService:
    """健康档案服务"""

    def __init__(self, db: AsyncSession):
        self.db = db

    async def get_health_profile(self, user_id: int) -> Optional[HealthProfile]:
        """获取健康档案"""
        result = await self.db.execute(
            select(HealthProfile)
            .options(
                selectinload(HealthProfile.allergies),
                selectinload(HealthProfile.chronic_diseases),
                selectinload(HealthProfile.medications),
            )
            .where(HealthProfile.user_id == user_id)
        )
        return result.scalar_one_or_none()

    async def create_health_profile(
        self, user_id: int, profile_data: HealthProfileCreate
    ) -> HealthProfile:
        """创建健康档案"""
        profile = HealthProfile(user_id=user_id, **profile_data.model_dump())
        self.db.add(profile)
        await self.db.commit()
        await self.db.refresh(profile)
        return profile

    async def update_health_profile(
        self, user_id: int, profile_data: HealthProfileUpdate
    ) -> Optional[HealthProfile]:
        """更新健康档案"""
        profile = await self.get_health_profile(user_id)
        if not profile:
            return None
        
        update_data = profile_data.model_dump(exclude_unset=True)
        for key, value in update_data.items():
            setattr(profile, key, value)
        
        profile.updated_at = datetime.utcnow()
        await self.db.commit()
        await self.db.refresh(profile)
        return profile

    # 过敏史
    async def get_allergies(self, user_id: int) -> List[Allergy]:
        """获取过敏史"""
        result = await self.db.execute(
            select(Allergy).where(Allergy.user_id == user_id)
        )
        return list(result.scalars().all())

    async def create_allergy(
        self, user_id: int, allergy_data: AllergyCreate
    ) -> Allergy:
        """创建过敏记录"""
        allergy = Allergy(user_id=user_id, **allergy_data.model_dump())
        self.db.add(allergy)
        await self.db.commit()
        await self.db.refresh(allergy)
        return allergy

    async def delete_allergy(self, allergy_id: int, user_id: int) -> bool:
        """删除过敏记录"""
        result = await self.db.execute(
            select(Allergy).where(Allergy.id == allergy_id, Allergy.user_id == user_id)
        )
        allergy = result.scalar_one_or_none()
        if not allergy:
            return False
        await self.db.delete(allergy)
        await self.db.commit()
        return True

    # 慢性病
    async def get_chronic_diseases(self, user_id: int) -> List[ChronicDisease]:
        """获取慢性病"""
        result = await self.db.execute(
            select(ChronicDisease).where(ChronicDisease.user_id == user_id)
        )
        return list(result.scalars().all())

    async def create_chronic_disease(
        self, user_id: int, disease_data: ChronicDiseaseCreate
    ) -> ChronicDisease:
        """创建慢性病记录"""
        disease = ChronicDisease(user_id=user_id, **disease_data.model_dump())
        self.db.add(disease)
        await self.db.commit()
        await self.db.refresh(disease)
        return disease

    async def delete_chronic_disease(self, disease_id: int, user_id: int) -> bool:
        """删除慢性病记录"""
        result = await self.db.execute(
            select(ChronicDisease).where(
                ChronicDisease.id == disease_id, ChronicDisease.user_id == user_id
            )
        )
        disease = result.scalar_one_or_none()
        if not disease:
            return False
        await self.db.delete(disease)
        await self.db.commit()
        return True

    # 用药记录
    async def get_medications(self, user_id: int) -> List[Medication]:
        """获取用药记录"""
        result = await self.db.execute(
            select(Medication).where(Medication.user_id == user_id)
        )
        return list(result.scalars().all())

    async def create_medication(
        self, user_id: int, medication_data: MedicationCreate
    ) -> Medication:
        """创建用药记录"""
        medication = Medication(user_id=user_id, **medication_data.model_dump())
        self.db.add(medication)
        await self.db.commit()
        await self.db.refresh(medication)
        return medication

    async def delete_medication(self, medication_id: int, user_id: int) -> bool:
        """删除用药记录"""
        result = await self.db.execute(
            select(Medication).where(
                Medication.id == medication_id, Medication.user_id == user_id
            )
        )
        medication = result.scalar_one_or_none()
        if not medication:
            return False
        await self.db.delete(medication)
        await self.db.commit()
        return True
