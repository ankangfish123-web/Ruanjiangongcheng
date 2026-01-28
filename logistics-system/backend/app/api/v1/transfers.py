from typing import List, Optional
from uuid import UUID
from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy.ext.asyncio import AsyncSession

from app.core.database import get_db
from app.core.deps import get_current_user
from app.core.permissions import require_permission
from app.schemas.transfer import TransferRequestCreate, TransferRequestRead, TransferAction
from app.models.transfer import TransferStatus
from app.models.user import User
from app.services.transfer_service import TransferService

router = APIRouter()

@router.post("/pull-request", response_model=TransferRequestRead, status_code=201)
async def create_pull_request(
    request_data: TransferRequestCreate,
    current_user: User = Depends(get_current_user),
    db: AsyncSession = Depends(get_db)
):
    """创建下级申请（拉模式）"""
    # 检查权限
    require_permission(
        current_user, 
        "create_pull_request",
        from_org_id=request_data.from_org_id,
        to_org_id=request_data.to_org_id
    )
    
    try:
        transfer = await TransferService.create_pull_request(db, request_data)
        return transfer
    except ValueError as e:
        raise HTTPException(status_code=400, detail=str(e))

@router.post("/{request_id}/approve", response_model=TransferRequestRead)
async def approve_request(
    request_id: UUID,
    action: TransferAction,
    current_user: User = Depends(get_current_user),
    db: AsyncSession = Depends(get_db)
):
    """批准申请"""
    # 获取流转请求
    transfer = await TransferService.get_transfer(db, request_id)
    if not transfer:
        raise HTTPException(status_code=404, detail="流转请求不存在")
    
    # 检查权限
    require_permission(current_user, "approve_transfer", resource=transfer)
    
    try:
        transfer = await TransferService.approve_request(db, request_id, action.action_by)
        return transfer
    except ValueError as e:
        raise HTTPException(status_code=400, detail=str(e))

@router.post("/{request_id}/reject", response_model=TransferRequestRead)
async def reject_request(
    request_id: UUID,
    action: TransferAction,
    current_user: User = Depends(get_current_user),
    db: AsyncSession = Depends(get_db)
):
    """拒绝申请"""
    # 获取流转请求
    transfer = await TransferService.get_transfer(db, request_id)
    if not transfer:
        raise HTTPException(status_code=404, detail="流转请求不存在")
    
    # 检查权限（和批准相同）
    require_permission(current_user, "approve_transfer", resource=transfer)
    
    try:
        transfer = await TransferService.reject_request(
            db, request_id, action.action_by, action.comment
        )
        return transfer
    except ValueError as e:
        raise HTTPException(status_code=400, detail=str(e))

@router.post("/{request_id}/dispatch", response_model=TransferRequestRead)
async def dispatch_equipment(
    request_id: UUID,
    current_user: User = Depends(get_current_user),
    db: AsyncSession = Depends(get_db)
):
    """装备出库"""
    # 获取流转请求
    transfer = await TransferService.get_transfer(db, request_id)
    if not transfer:
        raise HTTPException(status_code=404, detail="流转请求不存在")
    
    # 检查权限
    require_permission(current_user, "dispatch_transfer", resource=transfer)
    
    try:
        transfer = await TransferService.dispatch_equipment(db, request_id)
        return transfer
    except ValueError as e:
        raise HTTPException(status_code=400, detail=str(e))

@router.post("/{request_id}/receive", response_model=TransferRequestRead)
async def confirm_receipt(
    request_id: UUID,
    action: TransferAction,
    current_user: User = Depends(get_current_user),
    db: AsyncSession = Depends(get_db)
):
    """确认接收"""
    # 获取流转请求
    transfer = await TransferService.get_transfer(db, request_id)
    if not transfer:
        raise HTTPException(status_code=404, detail="流转请求不存在")
    
    # 检查权限
    require_permission(current_user, "confirm_receipt", resource=transfer)
    
    try:
        transfer = await TransferService.confirm_receipt(db, request_id, action.action_by)
        return transfer
    except ValueError as e:
        raise HTTPException(status_code=400, detail=str(e))

@router.get("/{request_id}", response_model=TransferRequestRead)
async def get_transfer(
    request_id: UUID,
    db: AsyncSession = Depends(get_db)
):
    """获取流转详情"""
    transfer = await TransferService.get_transfer(db, request_id)
    if not transfer:
        raise HTTPException(status_code=404, detail="流转请求不存在")
    return transfer

@router.get("/", response_model=List[TransferRequestRead])
async def list_transfers(
    org_id: Optional[UUID] = None,
    status: Optional[TransferStatus] = None,
    skip: int = 0,
    limit: int = 100,
    db: AsyncSession = Depends(get_db)
):
    """查询流转记录"""
    transfers = await TransferService.list_transfers(db, org_id, status, skip, limit)
    return transfers


@router.post("/push-allocation", response_model=TransferRequestRead, status_code=201)
async def create_push_allocation(
    request_data: TransferRequestCreate,
    current_user: User = Depends(get_current_user),
    db: AsyncSession = Depends(get_db)
):
    """创建推模式下发（上级主动分配装备给下级）"""
    # 检查权限
    require_permission(
        current_user,
        "create_push_allocation",
        from_org_id=request_data.from_org_id
    )
    
    try:
        transfer = await TransferService.create_push_allocation(
            db,
            from_org_id=request_data.from_org_id,
            to_org_id=request_data.to_org_id,
            equipment_id=request_data.equipment_id,
            equipment_type=request_data.equipment_type,
            quantity=request_data.quantity,
            allocator_id=request_data.requested_by,
            reason=request_data.reason or "上级主动下发"
        )
        return transfer
    except ValueError as e:
        raise HTTPException(status_code=400, detail=str(e))


@router.post("/recall", response_model=TransferRequestRead, status_code=201)
async def create_recall(
    request_data: TransferRequestCreate,
    current_user: User = Depends(get_current_user),
    db: AsyncSession = Depends(get_db)
):
    """创建召回请求（上级召回下级的装备）"""
    # 检查权限
    require_permission(
        current_user,
        "create_recall",
        to_org_id=request_data.to_org_id
    )
    
    try:
        transfer = await TransferService.create_recall(
            db,
            from_org_id=request_data.from_org_id,
            to_org_id=request_data.to_org_id,
            equipment_id=request_data.equipment_id,
            equipment_type=request_data.equipment_type,
            quantity=request_data.quantity,
            issuer_id=request_data.requested_by,
            reason=request_data.reason or "上级紧急召回"
        )
        return transfer
    except ValueError as e:
        raise HTTPException(status_code=400, detail=str(e))
