from typing import List, Optional
from uuid import UUID
from decimal import Decimal
from sqlalchemy import select, and_
from sqlalchemy.ext.asyncio import AsyncSession

from app.models.inventory import InventoryItem, InventoryQuantity, ItemStatus
from app.models.equipment import EquipmentType
from app.schemas.inventory import (
    InventoryItemCreate,
    InventoryItemUpdate,
    InventoryQuantityCreate,
    InventoryQuantityUpdate
)


class InventoryService:
    """库存管理服务"""
    
    # ============ 单件装备 ============
    
    @staticmethod
    async def create_inventory_item(
        db: AsyncSession,
        item_data: InventoryItemCreate
    ) -> InventoryItem:
        """添加单件装备"""
        item = InventoryItem(
            equipment_id=item_data.equipment_id,
            organization_id=item_data.organization_id,
            serial_number=item_data.serial_number,
            status=item_data.status,
            metadata_info=item_data.metadata_info
        )
        
        db.add(item)
        await db.commit()
        await db.refresh(item)
        return item
    
    @staticmethod
    async def get_inventory_item(
        db: AsyncSession,
        item_id: UUID
    ) -> Optional[InventoryItem]:
        """获取单件装备详情"""
        result = await db.execute(
            select(InventoryItem).where(InventoryItem.id == item_id)
        )
        return result.scalar_one_or_none()
    
    @staticmethod
    async def get_item_by_serial(
        db: AsyncSession,
        serial_number: str
    ) -> Optional[InventoryItem]:
        """通过序列号获取装备"""
        result = await db.execute(
            select(InventoryItem).where(InventoryItem.serial_number == serial_number)
        )
        return result.scalar_one_or_none()
    
    @staticmethod
    async def list_org_items(
        db: AsyncSession,
        org_id: UUID,
        equipment_id: Optional[UUID] = None,
        status: Optional[ItemStatus] = None
    ) -> List[InventoryItem]:
        """获取编制的单件装备列表"""
        query = select(InventoryItem).where(InventoryItem.organization_id == org_id)
        
        if equipment_id:
            query = query.where(InventoryItem.equipment_id == equipment_id)
        if status:
            query = query.where(InventoryItem.status == status)
        
        result = await db.execute(query)
        return list(result.scalars().all())
    
    @staticmethod
    async def update_item_status(
        db: AsyncSession,
        item_id: UUID,
        new_status: ItemStatus
    ) -> Optional[InventoryItem]:
        """更新单件装备状态（如标记损坏）"""
        item = await InventoryService.get_inventory_item(db, item_id)
        if not item:
            return None
        
        item.status = new_status
        await db.commit()
        await db.refresh(item)
        return item
    
    @staticmethod
    async def move_item(
        db: AsyncSession,
        item_id: UUID,
        to_org_id: Optional[UUID]
    ) -> Optional[InventoryItem]:
        """转移单件装备归属（NULL 表示在途）"""
        item = await InventoryService.get_inventory_item(db, item_id)
        if not item:
            return None
        
        item.organization_id = to_org_id
        await db.commit()
        await db.refresh(item)
        return item
    
    # ============ 数量型装备 ============
    
    @staticmethod
    async def create_inventory_quantity(
        db: AsyncSession,
        qty_data: InventoryQuantityCreate
    ) -> InventoryQuantity:
        """初始化数量型库存"""
        qty = InventoryQuantity(
            equipment_id=qty_data.equipment_id,
            organization_id=qty_data.organization_id,
            quantity=qty_data.quantity,
            reserved_quantity=Decimal(0)
        )
        
        db.add(qty)
        await db.commit()
        await db.refresh(qty)
        return qty
    
    @staticmethod
    async def get_inventory_quantity(
        db: AsyncSession,
        equipment_id: UUID,
        org_id: UUID
    ) -> Optional[InventoryQuantity]:
        """获取数量型库存"""
        result = await db.execute(
            select(InventoryQuantity).where(
                and_(
                    InventoryQuantity.equipment_id == equipment_id,
                    InventoryQuantity.organization_id == org_id
                )
            )
        )
        return result.scalar_one_or_none()
    
    @staticmethod
    async def adjust_quantity(
        db: AsyncSession,
        equipment_id: UUID,
        org_id: UUID,
        delta: Decimal,
        reserve: bool = False
    ) -> Optional[InventoryQuantity]:
        """调整数量（增加或减少）
        
        Args:
            delta: 调整量（正数增加，负数减少）
            reserve: 是否调整 reserved_quantity
        """
        qty = await InventoryService.get_inventory_quantity(db, equipment_id, org_id)
        
        if not qty:
            # 如果不存在且是增加操作，自动创建
            if delta > 0:
                return await InventoryService.create_inventory_quantity(
                    db,
                    InventoryQuantityCreate(
                        equipment_id=equipment_id,
                        organization_id=org_id,
                        quantity=delta
                    )
                )
            return None
        
        if reserve:
            qty.reserved_quantity += delta
            if qty.reserved_quantity < 0:
                raise ValueError("预留数量不能为负")
        else:
            qty.quantity += delta
            if qty.quantity < 0:
                raise ValueError("库存数量不能为负")
            if qty.quantity < qty.reserved_quantity:
                raise ValueError("可用数量不能小于预留数量")
        
        await db.commit()
        await db.refresh(qty)
        return qty
    
    @staticmethod
    async def check_availability(
        db: AsyncSession,
        equipment_id: UUID,
        org_id: UUID,
        required: Decimal,
        equipment_type: EquipmentType
    ) -> bool:
        """检查库存是否充足"""
        if equipment_type == EquipmentType.SERIALIZED:
            # 单件装备：检查是否有足够的 NORMAL 状态装备
            items = await InventoryService.list_org_items(
                db, org_id, equipment_id, ItemStatus.NORMAL
            )
            return len(items) >= int(required)
        else:
            # 数量型装备：检查可用数量
            qty = await InventoryService.get_inventory_quantity(db, equipment_id, org_id)
            if not qty:
                return False
            available = qty.quantity - qty.reserved_quantity
            return available >= required
