from typing import List, Optional
from uuid import UUID
from fastapi import APIRouter, Depends, HTTPException, Query
from sqlalchemy.ext.asyncio import AsyncSession

from app.core.database import get_db
from app.core.deps import require_admin, get_current_user
from app.schemas.equipment import EquipmentCreate, EquipmentRead, EquipmentUpdate
from app.models.equipment import EquipmentCategory, EquipmentType
from app.models.user import User
from app.services.equipment_service import EquipmentService

router = APIRouter()


@router.post("/", response_model=EquipmentRead, status_code=201)
async def create_equipment(
    equipment_data: EquipmentCreate,
    current_user: User = Depends(require_admin),
    db: AsyncSession = Depends(get_db)
):
    """创建装备目录条目（仅管理员）"""
    try:
        equipment = await EquipmentService.create_equipment(db, equipment_data)
        return equipment
    except Exception as e:
        raise HTTPException(status_code=400, detail=str(e))


@router.get("/", response_model=List[EquipmentRead])
async def list_equipment(
    skip: int = Query(0, ge=0),
    limit: int = Query(100, ge=1, le=1000),
    category: Optional[EquipmentCategory] = None,
    equipment_type: Optional[EquipmentType] = None,
    is_active: Optional[bool] = None,
    current_user: User = Depends(get_current_user),
    db: AsyncSession = Depends(get_db)
):
    """获取装备目录列表（支持过滤）"""
    equipment_list = await EquipmentService.list_equipment(
        db, skip, limit, category, equipment_type, is_active
    )
    return equipment_list


@router.get("/{equipment_id}", response_model=EquipmentRead)
async def get_equipment(
    equipment_id: UUID,
    current_user: User = Depends(get_current_user),
    db: AsyncSession = Depends(get_db)
):
    """获取装备详情"""
    equipment = await EquipmentService.get_equipment(db, equipment_id)
    if not equipment:
        raise HTTPException(status_code=404, detail="装备不存在")
    return equipment


@router.patch("/{equipment_id}", response_model=EquipmentRead)
async def update_equipment(
    equipment_id: UUID,
    equipment_update: EquipmentUpdate,
    current_user: User = Depends(require_admin),
    db: AsyncSession = Depends(get_db)
):
    """更新装备信息（仅管理员）"""
    equipment = await EquipmentService.update_equipment(db, equipment_id, equipment_update)
    if not equipment:
        raise HTTPException(status_code=404, detail="装备不存在")
    return equipment


@router.delete("/{equipment_id}", status_code=204)
async def delete_equipment(
    equipment_id: UUID,
    current_user: User = Depends(require_admin),
    db: AsyncSession = Depends(get_db)
):
    """软删除装备（仅管理员）"""
    success = await EquipmentService.delete_equipment(db, equipment_id)
    if not success:
        raise HTTPException(status_code=404, detail="装备不存在")
    return None
