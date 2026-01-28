from typing import List, Optional
from uuid import UUID
from decimal import Decimal
from datetime import datetime
from sqlalchemy import select, and_
from sqlalchemy.ext.asyncio import AsyncSession

from app.models.transfer import (
    TransferRequest, TransferItem, TransferType,
    TransferStatus, TransferItemStatus
)
from app.models.equipment import EquipmentType
from app.schemas.transfer import TransferRequestCreate
from app.services.organization_service import OrganizationService
from app.services.inventory_service import InventoryService


class TransferService:
    """装备流转服务 - 核心状态机逻辑"""
    
    @staticmethod
    async def create_pull_request(
        db: AsyncSession,
        request_data: TransferRequestCreate
    ) -> TransferRequest:
        """创建下级申请（拉模式）"""
        # 验证：to_org 必须是 from_org 的直接下级
        is_child = await OrganizationService.is_direct_child(
            db, request_data.from_org_id, request_data.to_org_id
        )
        if not is_child:
            raise ValueError("只能向直接上级编制申请装备")
        
        # 验证：上级是否有足够库存
        has_stock = await InventoryService.check_availability(
            db,
            request_data.equipment_id,
            request_data.from_org_id,
            request_data.quantity,
            request_data.equipment_type
        )
        if not has_stock:
            raise ValueError("上级编制库存不足")
        
        # 创建申请，状态=PENDING
        transfer = TransferRequest(
            request_type=TransferType.PULL_REQUEST,
            status=TransferStatus.PENDING,
            from_org_id=request_data.from_org_id,
            to_org_id=request_data.to_org_id,
            equipment_id=request_data.equipment_id,
            equipment_type=request_data.equipment_type,
            quantity=request_data.quantity,
            reason=request_data.reason,
            requested_by=request_data.requested_by
        )
        
        db.add(transfer)
        await db.commit()
        await db.refresh(transfer)
        return transfer
    
    @staticmethod
    async def approve_request(
        db: AsyncSession,
        request_id: UUID,
        approver_id: UUID
    ) -> TransferRequest:
        """批准申请（状态机：PENDING -> APPROVED）"""
        # 加锁查询
        result = await db.execute(
            select(TransferRequest)
            .where(TransferRequest.id == request_id)
            .with_for_update()
        )
        transfer = result.scalar_one_or_none()
        
        if not transfer:
            raise ValueError("流转请求不存在")
        
        if transfer.status != TransferStatus.PENDING:
            raise ValueError(f"当前状态 {transfer.status} 不允许批准操作")
        
        # 再次检查库存（防止并发问题）
        has_stock = await InventoryService.check_availability(
            db,
            transfer.equipment_id,
            transfer.from_org_id,
            transfer.quantity,
            transfer.equipment_type
        )
        if not has_stock:
            raise ValueError("库存不足，无法批准")
        
        # 更新状态
        transfer.status = TransferStatus.APPROVED
        transfer.approved_by = approver_id
        
        await db.commit()
        await db.refresh(transfer)
        return transfer
    
    @staticmethod
    async def dispatch_equipment(
        db: AsyncSession,
        request_id: UUID
    ) -> TransferRequest:
        """装备出库（状态机：APPROVED -> IN_TRANSIT）"""
        result = await db.execute(
            select(TransferRequest)
            .where(TransferRequest.id == request_id)
            .with_for_update()
        )
        transfer = result.scalar_one_or_none()
        
        if not transfer:
            raise ValueError("流转请求不存在")
        
        if transfer.status != TransferStatus.APPROVED:
            raise ValueError(f"当前状态 {transfer.status} 不允许出库操作")
        
        # 根据装备类型处理库存
        if transfer.equipment_type == EquipmentType.SERIALIZED:
            # 单件装备：获取足够数量的 NORMAL 装备并标记为在途（organization_id = NULL）
            items = await InventoryService.list_org_items(
                db,
                transfer.from_org_id,
                transfer.equipment_id,
                None  # 不过滤状态，获取所有
            )
            normal_items = [item for item in items if item.status.value == 'NORMAL']
            
            required_count = int(transfer.quantity)
            if len(normal_items) < required_count:
                raise ValueError("可用单件装备数量不足")
            
            # 创建 TransferItem 并将装备标记为在途
            for item in normal_items[:required_count]:
                transfer_item = TransferItem(
                    transfer_id=transfer.id,
                    inventory_item_id=item.id,
                    status=TransferItemStatus.IN_TRANSIT
                )
                db.add(transfer_item)
                
                # 标记装备为在途（organization_id = NULL）
                item.organization_id = None
        
        else:  # QUANTIFIED
            # 数量型装备：扣减 quantity，增加 reserved_quantity
            await InventoryService.adjust_quantity(
                db,
                transfer.equipment_id,
                transfer.from_org_id,
                -transfer.quantity,
                reserve=False
            )
            
            # 在目标编制增加 reserved（如果不存在会自动创建）
            await InventoryService.adjust_quantity(
                db,
                transfer.equipment_id,
                transfer.to_org_id,
                transfer.quantity,
                reserve=True
            )
        
        # 更新状态
        transfer.status = TransferStatus.IN_TRANSIT
        
        await db.commit()
        await db.refresh(transfer)
        return transfer
    
    @staticmethod
    async def confirm_receipt(
        db: AsyncSession,
        request_id: UUID,
        receiver_id: UUID
    ) -> TransferRequest:
        """确认接收（状态机：IN_TRANSIT -> RECEIVED）"""
        result = await db.execute(
            select(TransferRequest)
            .where(TransferRequest.id == request_id)
            .with_for_update()
        )
        transfer = result.scalar_one_or_none()
        
        if not transfer:
            raise ValueError("流转请求不存在")
        
        if transfer.status != TransferStatus.IN_TRANSIT:
            raise ValueError(f"当前状态 {transfer.status} 不允许接收操作")
        
        # 根据装备类型完成转移
        if transfer.equipment_type == EquipmentType.SERIALIZED:
            # 单件装备：更新 organization_id 为目标编制
            result = await db.execute(
                select(TransferItem).where(TransferItem.transfer_id == transfer.id)
            )
            transfer_items = list(result.scalars().all())
            
            for t_item in transfer_items:
                item = await InventoryService.get_inventory_item(db, t_item.inventory_item_id)
                if item:
                    item.organization_id = transfer.to_org_id
                t_item.status = TransferItemStatus.RECEIVED
        
        else:  # QUANTIFIED
            # 数量型装备：将 reserved 转为正式库存
            await InventoryService.adjust_quantity(
                db,
                transfer.equipment_id,
                transfer.to_org_id,
                -transfer.quantity,
                reserve=True  # 减少 reserved
            )
            await InventoryService.adjust_quantity(
                db,
                transfer.equipment_id,
                transfer.to_org_id,
                transfer.quantity,
                reserve=False  # 增加实际库存
            )
        
        # 更新状态
        transfer.status = TransferStatus.RECEIVED
        transfer.completed_at = datetime.utcnow()
        
        await db.commit()
        await db.refresh(transfer)
        return transfer
    
    @staticmethod
    async def reject_request(
        db: AsyncSession,
        request_id: UUID,
        approver_id: UUID,
        reason: Optional[str] = None
    ) -> TransferRequest:
        """拒绝申请（状态机：PENDING -> REJECTED）"""
        result = await db.execute(
            select(TransferRequest).where(TransferRequest.id == request_id)
        )
        transfer = result.scalar_one_or_none()
        
        if not transfer:
            raise ValueError("流转请求不存在")
        
        if transfer.status != TransferStatus.PENDING:
            raise ValueError(f"当前状态 {transfer.status} 不允许拒绝操作")
        
        transfer.status = TransferStatus.REJECTED
        transfer.approved_by = approver_id
        if reason:
            transfer.reason = f"{transfer.reason or ''}\n拒绝原因: {reason}"
        
        await db.commit()
        await db.refresh(transfer)
        return transfer
    
    @staticmethod
    async def get_transfer(
        db: AsyncSession,
        request_id: UUID
    ) -> Optional[TransferRequest]:
        """获取流转请求详情"""
        result = await db.execute(
            select(TransferRequest).where(TransferRequest.id == request_id)
        )
        return result.scalar_one_or_none()
    
    @staticmethod
    async def list_transfers(
        db: AsyncSession,
        org_id: Optional[UUID] = None,
        status: Optional[TransferStatus] = None,
        skip: int = 0,
        limit: int = 100
    ) -> List[TransferRequest]:
        """查询流转记录"""
        query = select(TransferRequest)
        
        if org_id:
            query = query.where(
                (TransferRequest.from_org_id == org_id) |
                (TransferRequest.to_org_id == org_id)
            )
        if status:
            query = query.where(TransferRequest.status == status)
        
        query = query.offset(skip).limit(limit).order_by(TransferRequest.created_at.desc())
        
        result = await db.execute(query)
        return list(result.scalars().all())
    
    @staticmethod
    async def create_push_allocation(
        db: AsyncSession,
        from_org_id: UUID,
        to_org_id: UUID,
        equipment_id: UUID,
        equipment_type: EquipmentType,
        quantity: Decimal,
        allocator_id: UUID,
        reason: str
    ) -> TransferRequest:
        """创建推模式下发（上级主动分配装备给下级）"""
        # 验证：to_org 必须是 from_org 的直接下级
        is_child = await OrganizationService.is_direct_child(
            db, from_org_id, to_org_id
        )
        if not is_child:
            raise ValueError("只能向直接下级编制下发装备")
        
        # 验证：上级是否有足够库存
        has_stock = await InventoryService.check_availability(
            db, equipment_id, from_org_id, quantity, equipment_type
        )
        if not has_stock:
            raise ValueError("库存不足，无法下发")
        
        # 创建流转请求，状态直接为 APPROVED（不需要审批）
        transfer = TransferRequest(
            request_type=TransferType.PUSH_ALLOCATION,
            status=TransferStatus.APPROVED,
            from_org_id=from_org_id,
            to_org_id=to_org_id,
            equipment_id=equipment_id,
            equipment_type=equipment_type,
            quantity=quantity,
            reason=reason,
            requested_by=allocator_id,
            approved_by=allocator_id  # 下发者即批准者
        )
        
        db.add(transfer)
        await db.commit()
        await db.refresh(transfer)
        
        # 立即执行出库操作
        transfer = await TransferService.dispatch_equipment(db, transfer.id)
        
        return transfer
    
    @staticmethod
    async def create_recall(
        db: AsyncSession,
        from_org_id: UUID,
        to_org_id: UUID,
        equipment_id: UUID,
        equipment_type: EquipmentType,
        quantity: Decimal,
        issuer_id: UUID,
        reason: str
    ) -> TransferRequest:
        """创建召回请求（上级召回下级的装备）"""
        # 验证：from_org 必须是 to_org 的直接下级
        is_child = await OrganizationService.is_direct_child(
            db, to_org_id, from_org_id
        )
        if not is_child:
            raise ValueError("只能从直接下级编制召回装备")
        
        # 验证：下级是否有足够库存
        has_stock = await InventoryService.check_availability(
            db, equipment_id, from_org_id, quantity, equipment_type
        )
        if not has_stock:
            raise ValueError("下级编制库存不足，无法召回")
        
        # 创建召回请求，状态为 APPROVED（召回命令无需审批）
        transfer = TransferRequest(
            request_type=TransferType.RECALL,
            status=TransferStatus.APPROVED,
            from_org_id=from_org_id,
            to_org_id=to_org_id,
            equipment_id=equipment_id,
            equipment_type=equipment_type,
            quantity=quantity,
            reason=reason,
            requested_by=issuer_id,
            approved_by=issuer_id  # 召回发起者即批准者
        )
        
        db.add(transfer)
        await db.commit()
        await db.refresh(transfer)
        
        # 立即执行出库操作
        transfer = await TransferService.dispatch_equipment(db, transfer.id)
        
        return transfer
