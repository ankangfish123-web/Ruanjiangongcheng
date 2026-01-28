from typing import List, Optional
from uuid import UUID
from sqlalchemy import select
from sqlalchemy.ext.asyncio import AsyncSession

from app.models.organization import Organization
from app.schemas.organization import OrganizationCreate, OrganizationUpdate


class OrganizationService:
    """编制管理服务"""
    
    @staticmethod
    async def create_organization(
        db: AsyncSession,
        org_data: OrganizationCreate
    ) -> Organization:
        """创建编制单位"""
        # 计算 path（物化路径）
        path = "/"
        if org_data.parent_id:
            # 获取父编制
            result = await db.execute(
                select(Organization).where(Organization.id == org_data.parent_id)
            )
            parent = result.scalar_one_or_none()
            if not parent:
                raise ValueError(f"父编制不存在: {org_data.parent_id}")
            
            # 验证层级关系
            if org_data.level != parent.level + 1:
                raise ValueError(f"层级错误：子编制层级必须是父编制层级+1")
            
            path = f"{parent.path}{parent.id}/"
        
        # 创建编制
        org = Organization(
            name=org_data.name,
            code=org_data.code,
            level=org_data.level,
            parent_id=org_data.parent_id,
            path=path,
            is_active=org_data.is_active
        )
        
        db.add(org)
        await db.commit()
        await db.refresh(org)
        return org
    
    @staticmethod
    async def get_organization(db: AsyncSession, org_id: UUID) -> Optional[Organization]:
        """获取编制详情"""
        result = await db.execute(
            select(Organization).where(Organization.id == org_id)
        )
        return result.scalar_one_or_none()
    
    @staticmethod
    async def list_organizations(
        db: AsyncSession,
        skip: int = 0,
        limit: int = 100
    ) -> List[Organization]:
        """获取编制列表"""
        result = await db.execute(
            select(Organization)
            .where(Organization.is_active == True)
            .offset(skip)
            .limit(limit)
        )
        return list(result.scalars().all())
    
    @staticmethod
    async def get_children(db: AsyncSession, parent_id: UUID) -> List[Organization]:
        """获取直接下级编制"""
        result = await db.execute(
            select(Organization)
            .where(Organization.parent_id == parent_id)
            .where(Organization.is_active == True)
        )
        return list(result.scalars().all())
    
    @staticmethod
    async def get_ancestors(db: AsyncSession, org_id: UUID) -> List[Organization]:
        """获取祖先链（从根到当前节点）"""
        # 先获取当前编制
        current = await OrganizationService.get_organization(db, org_id)
        if not current:
            return []
        
        # 解析 path 获取所有祖先 ID
        ancestor_ids = [UUID(id_str) for id_str in current.path.strip('/').split('/') if id_str]
        
        if not ancestor_ids:
            return []
        
        result = await db.execute(
            select(Organization)
            .where(Organization.id.in_(ancestor_ids))
            .order_by(Organization.level)
        )
        return list(result.scalars().all())
    
    @staticmethod
    async def get_descendants(db: AsyncSession, org_id: UUID) -> List[Organization]:
        """获取所有后代编制"""
        current = await OrganizationService.get_organization(db, org_id)
        if not current:
            return []
        
        # 使用物化路径查询：path LIKE '/parent_id/%'
        search_path = f"{current.path}{current.id}/%"
        result = await db.execute(
            select(Organization)
            .where(Organization.path.like(search_path))
            .where(Organization.is_active == True)
        )
        return list(result.scalars().all())
    
    @staticmethod
    async def is_direct_child(
        db: AsyncSession,
        parent_id: UUID,
        child_id: UUID
    ) -> bool:
        """验证是否是直接上下级关系"""
        child = await OrganizationService.get_organization(db, child_id)
        return child is not None and child.parent_id == parent_id
    
    @staticmethod
    async def update_organization(
        db: AsyncSession,
        org_id: UUID,
        org_update: OrganizationUpdate
    ) -> Optional[Organization]:
        """更新编制信息"""
        org = await OrganizationService.get_organization(db, org_id)
        if not org:
            return None
        
        update_data = org_update.model_dump(exclude_unset=True)
        for field, value in update_data.items():
            setattr(org, field, value)
        
        await db.commit()
        await db.refresh(org)
        return org
