from typing import List, Optional
from uuid import UUID
from sqlalchemy import select, and_
from sqlalchemy.ext.asyncio import AsyncSession

from app.models.equipment import EquipmentCatalog, EquipmentCategory, EquipmentType
from app.schemas.equipment import EquipmentCreate, EquipmentUpdate


class EquipmentService:
    """装备目录管理服务"""
    
    @staticmethod
    async def create_equipment(
        db: AsyncSession,
        equipment_data: EquipmentCreate
    ) -> EquipmentCatalog:
        """创建装备目录条目"""
        equipment = EquipmentCatalog(
            name=equipment_data.name,
            category=equipment_data.category,
            equipment_type=equipment_data.equipment_type,
            unit=equipment_data.unit,
            min_level=equipment_data.min_level,
            specifications=equipment_data.specifications,
            is_active=equipment_data.is_active
        )
        
        db.add(equipment)
        await db.commit()
        await db.refresh(equipment)
        return equipment
    
    @staticmethod
    async def get_equipment(
        db: AsyncSession,
        equipment_id: UUID
    ) -> Optional[EquipmentCatalog]:
        """获取装备详情"""
        result = await db.execute(
            select(EquipmentCatalog).where(EquipmentCatalog.id == equipment_id)
        )
        return result.scalar_one_or_none()
    
    @staticmethod
    async def list_equipment(
        db: AsyncSession,
        skip: int = 0,
        limit: int = 100,
        category: Optional[EquipmentCategory] = None,
        equipment_type: Optional[EquipmentType] = None,
        is_active: Optional[bool] = None
    ) -> List[EquipmentCatalog]:
        """获取装备列表（支持过滤）"""
        query = select(EquipmentCatalog)
        
        # 应用过滤条件
        conditions = []
        if category is not None:
            conditions.append(EquipmentCatalog.category == category)
        if equipment_type is not None:
            conditions.append(EquipmentCatalog.equipment_type == equipment_type)
        if is_active is not None:
            conditions.append(EquipmentCatalog.is_active == is_active)
        
        if conditions:
            query = query.where(and_(*conditions))
        
        query = query.offset(skip).limit(limit)
        result = await db.execute(query)
        return list(result.scalars().all())
    
    @staticmethod
    async def update_equipment(
        db: AsyncSession,
        equipment_id: UUID,
        equipment_update: EquipmentUpdate
    ) -> Optional[EquipmentCatalog]:
        """更新装备信息"""
        equipment = await EquipmentService.get_equipment(db, equipment_id)
        if not equipment:
            return None
        
        # 更新字段
        update_data = equipment_update.model_dump(exclude_unset=True)
        for field, value in update_data.items():
            setattr(equipment, field, value)
        
        await db.commit()
        await db.refresh(equipment)
        return equipment
    
    @staticmethod
    async def delete_equipment(
        db: AsyncSession,
        equipment_id: UUID
    ) -> bool:
        """软删除装备（将is_active设为False）"""
        equipment = await EquipmentService.get_equipment(db, equipment_id)
        if not equipment:
            return False
        
        equipment.is_active = False
        await db.commit()
        return True
