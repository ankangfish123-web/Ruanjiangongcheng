from typing import List, Optional
from uuid import UUID
from decimal import Decimal
from fastapi import APIRouter, Depends, HTTPException, Query
from sqlalchemy.ext.asyncio import AsyncSession

from app.core.database import get_db
from app.core.deps import get_current_user, require_leader
from app.core.permissions import require_permission
from app.schemas.inventory import (
    InventoryItemCreate,
    InventoryItemRead,
    InventoryItemUpdate,
    InventoryQuantityCreate,
    InventoryQuantityRead,
    InventoryQuantityUpdate
)
from app.models.inventory import ItemStatus
from app.models.user import User
from app.services.inventory_service import InventoryService

router = APIRouter()


# ============ 单件装备 API ============

@router.post("/serialized", response_model=InventoryItemRead, status_code=201)
async def create_inventory_item(
    item_data: InventoryItemCreate,
    current_user: User = Depends(require_leader),
    db: AsyncSession = Depends(get_db)
):
    """添加单件装备到库存（仅负责人或管理员）"""
    try:
        # 检查序列号是否已存在
        existing = await InventoryService.get_item_by_serial(db, item_data.serial_number)
        if existing:
            raise HTTPException(status_code=400, detail=f"序列号 {item_data.serial_number} 已存在")
        
        item = await InventoryService.create_inventory_item(db, item_data)
        return item
    except HTTPException:
        raise
    except Exception as e:
        raise HTTPException(status_code=400, detail=str(e))


@router.get("/serialized", response_model=List[InventoryItemRead])
async def list_serialized_items(
    organization_id: Optional[UUID] = None,
    equipment_id: Optional[UUID] = None,
    status: Optional[ItemStatus] = None,
    skip: int = Query(0, ge=0),
    limit: int = Query(100, ge=1, le=1000),
    current_user: User = Depends(get_current_user),
    db: AsyncSession = Depends(get_db)
):
    """获取单件装备列表（支持过滤）"""
    if organization_id:
        # 检查权限
        require_permission(current_user, "view_inventory", org_id=organization_id)
        
        items = await InventoryService.list_org_items(db, organization_id, equipment_id, status)
        # Apply pagination
        return items[skip:skip + limit]
    else:
        # If no org filter, we need a different query - for now return empty
        # In production, implement a global list method
        return []


@router.get("/serialized/{item_id}", response_model=InventoryItemRead)
async def get_inventory_item(
    item_id: UUID,
    current_user: User = Depends(get_current_user),
    db: AsyncSession = Depends(get_db)
):
    """获取单件装备详情"""
    item = await InventoryService.get_inventory_item(db, item_id)
    if not item:
        raise HTTPException(status_code=404, detail="装备不存在")
    
    # 检查权限
    if item.organization_id:
        require_permission(current_user, "view_inventory", org_id=item.organization_id)
    
    return item


@router.patch("/serialized/{item_id}/status", response_model=InventoryItemRead)
async def update_item_status(
    item_id: UUID,
    status: ItemStatus,
    current_user: User = Depends(require_leader),
    db: AsyncSession = Depends(get_db)
):
    """更新单件装备状态（正常/损坏/维修/报废）- 仅负责人"""
    item = await InventoryService.update_item_status(db, item_id, status)
    if not item:
        raise HTTPException(status_code=404, detail="装备不存在")
    return item


# ============ 数量型装备 API ============

@router.post("/quantified", response_model=InventoryQuantityRead, status_code=201)
async def create_or_adjust_quantified_inventory(
    qty_data: InventoryQuantityCreate,
    current_user: User = Depends(require_leader),
    db: AsyncSession = Depends(get_db)
):
    """添加或调整数量型装备库存（仅负责人或管理员）"""
    try:
        # Check if already exists
        existing = await InventoryService.get_inventory_quantity(
            db, qty_data.equipment_id, qty_data.organization_id
        )
        
        if existing:
            # Adjust existing quantity
            updated = await InventoryService.adjust_quantity(
                db, qty_data.equipment_id, qty_data.organization_id, qty_data.quantity
            )
            return updated
        else:
            # Create new
            qty = await InventoryService.create_inventory_quantity(db, qty_data)
            return qty
    except ValueError as e:
        raise HTTPException(status_code=400, detail=str(e))
    except Exception as e:
        raise HTTPException(status_code=400, detail=str(e))


@router.get("/quantified", response_model=List[InventoryQuantityRead])
async def list_quantified_inventory(
    organization_id: Optional[UUID] = None,
    equipment_id: Optional[UUID] = None,
    skip: int = Query(0, ge=0),
    limit: int = Query(100, ge=1, le=1000),
    current_user: User = Depends(get_current_user),
    db: AsyncSession = Depends(get_db)
):
    """获取数量型装备库存列表"""
    if organization_id:
        # 检查权限
        require_permission(current_user, "view_inventory", org_id=organization_id)
    
    # For now, return empty list - should implement list_all method in service
    # This is a simplified version
    if organization_id and equipment_id:
        qty = await InventoryService.get_inventory_quantity(db, equipment_id, organization_id)
        return [qty] if qty else []
    return []


@router.get("/organization/{org_id}", response_model=dict)
async def get_organization_inventory(
    org_id: UUID,
    current_user: User = Depends(get_current_user),
    db: AsyncSession = Depends(get_db)
):
    """获取编制的完整库存（单件 + 数量型）"""
    # 检查权限
    require_permission(current_user, "view_inventory", org_id=org_id)
    
    # Get all serialized items for this org
    serialized_items = await InventoryService.list_org_items(db, org_id)
    
    # For quantified items, we'd need a new service method to list all
    # For now, return serialized items only
    return {
        "organization_id": str(org_id),
        "serialized_items": serialized_items,
        "quantified_items": []  # Would need implementation
    }


@router.patch("/quantified/adjust", response_model=InventoryQuantityRead)
async def adjust_quantity(
    equipment_id: UUID,
    organization_id: UUID,
    delta: Decimal,
    reserve: bool = False,
    current_user: User = Depends(require_leader),
    db: AsyncSession = Depends(get_db)
):
    """调整数量型装备库存（增加或减少）- 仅负责人"""
    try:
        qty = await InventoryService.adjust_quantity(
            db, equipment_id, organization_id, delta, reserve
        )
        if not qty:
            raise HTTPException(status_code=404, detail="库存不存在")
        return qty
    except ValueError as e:
        raise HTTPException(status_code=400, detail=str(e))
    except Exception as e:
        raise HTTPException(status_code=400, detail=str(e))
