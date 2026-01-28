from typing import List
from uuid import UUID
from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy.ext.asyncio import AsyncSession

from app.core.database import get_db
from app.core.deps import require_admin, get_current_user
from app.core.permissions import require_permission
from app.schemas.organization import OrganizationCreate, OrganizationRead, OrganizationUpdate
from app.models.user import User
from app.services.organization_service import OrganizationService

router = APIRouter()

@router.post("/", response_model=OrganizationRead, status_code=201)
async def create_organization(
    org_data: OrganizationCreate,
    current_user: User = Depends(require_admin),
    db: AsyncSession = Depends(get_db)
):
    """创建编制单位（仅管理员）"""
    try:
        org = await OrganizationService.create_organization(db, org_data)
        return org
    except ValueError as e:
        raise HTTPException(status_code=400, detail=str(e))

@router.get("/", response_model=List[OrganizationRead])
async def list_organizations(
    skip: int = 0,
    limit: int = 100,
    current_user: User = Depends(get_current_user),
    db: AsyncSession = Depends(get_db)
):
    """获取编制列表"""
    orgs = await OrganizationService.list_organizations(db, skip, limit)
    return orgs

@router.get("/{org_id}", response_model=OrganizationRead)
async def get_organization(
    org_id: UUID,
    current_user: User = Depends(get_current_user),
    db: AsyncSession = Depends(get_db)
):
    """获取编制详情"""
    org = await OrganizationService.get_organization(db, org_id)
    if not org:
        raise HTTPException(status_code=404, detail="编制不存在")
    return org

@router.get("/{org_id}/children", response_model=List[OrganizationRead])
async def get_children(
    org_id: UUID,
    current_user: User = Depends(get_current_user),
    db: AsyncSession = Depends(get_db)
):
    """获取直接下级编制"""
    children = await OrganizationService.get_children(db, org_id)
    return children

@router.get("/{org_id}/ancestors", response_model=List[OrganizationRead])
async def get_ancestors(
    org_id: UUID,
    current_user: User = Depends(get_current_user),
    db: AsyncSession = Depends(get_db)
):
    """获取祖先链"""
    ancestors = await OrganizationService.get_ancestors(db, org_id)
    return ancestors

@router.patch("/{org_id}", response_model=OrganizationRead)
async def update_organization(
    org_id: UUID,
    org_update: OrganizationUpdate,
    current_user: User = Depends(require_admin),
    db: AsyncSession = Depends(get_db)
):
    """更新编制信息（仅管理员）"""
    org = await OrganizationService.update_organization(db, org_id, org_update)
    if not org:
        raise HTTPException(status_code=404, detail="编制不存在")
    return org
