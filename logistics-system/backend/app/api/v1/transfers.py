from typing import List, Optional
from uuid import UUID
from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy.ext.asyncio import AsyncSession

from app.core.database import get_db
from app.schemas.transfer import TransferRequestCreate, TransferRequestRead, TransferAction
from app.models.transfer import TransferStatus
from app.services.transfer_service import TransferService

router = APIRouter()

@router.post("/pull-request", response_model=TransferRequestRead, status_code=201)
async def create_pull_request(
    request_data: TransferRequestCreate,
    db: AsyncSession = Depends(get_db)
):
    """创建下级申请（拉模式）"""
    try:
        transfer = await TransferService.create_pull_request(db, request_data)
        return transfer
    except ValueError as e:
        raise HTTPException(status_code=400, detail=str(e))

@router.post("/{request_id}/approve", response_model=TransferRequestRead)
async def approve_request(
    request_id: UUID,
    action: TransferAction,
    db: AsyncSession = Depends(get_db)
):
    """批准申请"""
    try:
        transfer = await TransferService.approve_request(db, request_id, action.action_by)
        return transfer
    except ValueError as e:
        raise HTTPException(status_code=400, detail=str(e))

@router.post("/{request_id}/reject", response_model=TransferRequestRead)
async def reject_request(
    request_id: UUID,
    action: TransferAction,
    db: AsyncSession = Depends(get_db)
):
    """拒绝申请"""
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
    db: AsyncSession = Depends(get_db)
):
    """装备出库"""
    try:
        transfer = await TransferService.dispatch_equipment(db, request_id)
        return transfer
    except ValueError as e:
        raise HTTPException(status_code=400, detail=str(e))

@router.post("/{request_id}/receive", response_model=TransferRequestRead)
async def confirm_receipt(
    request_id: UUID,
    action: TransferAction,
    db: AsyncSession = Depends(get_db)
):
    """确认接收"""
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
