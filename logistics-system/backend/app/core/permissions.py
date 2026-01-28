from typing import Optional
from uuid import UUID
from fastapi import HTTPException, status

from app.models.user import User, Role
from app.models.transfer import TransferRequest, TransferType


class PermissionChecker:
    """权限检查器"""
    
    @staticmethod
    def is_admin(user: User) -> bool:
        """检查是否是系统管理员"""
        return user.role == Role.SYSTEM_ADMIN
    
    @staticmethod
    def is_leader(user: User) -> bool:
        """检查是否是编制负责人或以上"""
        return user.role in [Role.SYSTEM_ADMIN, Role.ORG_LEADER]
    
    @staticmethod
    def can_manage_organization(user: User, org_id: UUID) -> bool:
        """检查是否可以管理指定编制"""
        # 系统管理员可以管理所有编制
        if user.role == Role.SYSTEM_ADMIN:
            return True
        
        # 编制负责人只能管理自己的编制
        if user.role == Role.ORG_LEADER:
            return user.organization_id == org_id
        
        return False
    
    @staticmethod
    def can_view_inventory(user: User, org_id: UUID) -> bool:
        """检查是否可以查看指定编制的库存"""
        # 系统管理员可以查看所有库存
        if user.role == Role.SYSTEM_ADMIN:
            return True
        
        # 用户只能查看自己所属编制的库存
        # TODO: 编制负责人应该可以查看下级编制的库存（需要实现层级查询）
        return user.organization_id == org_id
    
    @staticmethod
    def can_create_pull_request(user: User, from_org_id: UUID, to_org_id: UUID) -> bool:
        """检查是否可以创建装备申请（拉模式）"""
        # 系统管理员可以代表任何编制申请
        if user.role == Role.SYSTEM_ADMIN:
            return True
        
        # 用户只能代表自己的编制申请
        # to_org_id 应该是用户所属编制
        return user.organization_id == to_org_id
    
    @staticmethod
    def can_approve_transfer(user: User, transfer: TransferRequest) -> bool:
        """检查是否可以批准装备流转申请"""
        # 系统管理员可以批准任何申请
        if user.role == Role.SYSTEM_ADMIN:
            return True
        
        # 只有编制负责人可以批准申请
        if user.role != Role.ORG_LEADER:
            return False
        
        # 拉模式：上级批准下级的申请（from_org 是上级）
        if transfer.request_type == TransferType.PULL_REQUEST:
            return user.organization_id == transfer.from_org_id
        
        # 推模式和召回：不需要批准（直接下发）
        return False
    
    @staticmethod
    def can_create_push_allocation(user: User, from_org_id: UUID) -> bool:
        """检查是否可以主动下发装备（推模式）"""
        # 系统管理员可以代表任何编制下发
        if user.role == Role.SYSTEM_ADMIN:
            return True
        
        # 只有编制负责人可以下发装备
        if user.role != Role.ORG_LEADER:
            return False
        
        # 用户只能从自己的编制下发
        return user.organization_id == from_org_id
    
    @staticmethod
    def can_create_recall(user: User, to_org_id: UUID) -> bool:
        """检查是否可以召回装备"""
        # 系统管理员可以召回到任何编制
        if user.role == Role.SYSTEM_ADMIN:
            return True
        
        # 只有编制负责人可以召回装备
        if user.role != Role.ORG_LEADER:
            return False
        
        # 用户只能召回到自己的编制
        return user.organization_id == to_org_id
    
    @staticmethod
    def can_confirm_receipt(user: User, transfer: TransferRequest) -> bool:
        """检查是否可以确认接收装备"""
        # 系统管理员可以代表任何编制确认
        if user.role == Role.SYSTEM_ADMIN:
            return True
        
        # 用户只能确认发往自己编制的装备
        return user.organization_id == transfer.to_org_id
    
    @staticmethod
    def can_dispatch_transfer(user: User, transfer: TransferRequest) -> bool:
        """检查是否可以执行装备出库"""
        # 系统管理员可以操作任何流转
        if user.role == Role.SYSTEM_ADMIN:
            return True
        
        # 编制负责人可以出库自己编制的装备
        if user.role == Role.ORG_LEADER:
            return user.organization_id == transfer.from_org_id
        
        return False


def require_permission(
    user: User,
    action: str,
    resource: Optional[object] = None,
    **kwargs
) -> None:
    """
    通用权限检查函数（抛出异常）
    
    Args:
        user: 当前用户
        action: 操作类型 (如 'approve_transfer', 'create_pull_request')
        resource: 相关资源对象
        **kwargs: 额外参数
    
    Raises:
        HTTPException: 权限不足时抛出403
    """
    checker = PermissionChecker()
    has_permission = False
    
    if action == "manage_organization":
        org_id = kwargs.get("org_id")
        has_permission = checker.can_manage_organization(user, org_id)
    
    elif action == "view_inventory":
        org_id = kwargs.get("org_id")
        has_permission = checker.can_view_inventory(user, org_id)
    
    elif action == "create_pull_request":
        from_org_id = kwargs.get("from_org_id")
        to_org_id = kwargs.get("to_org_id")
        has_permission = checker.can_create_pull_request(user, from_org_id, to_org_id)
    
    elif action == "approve_transfer":
        if isinstance(resource, TransferRequest):
            has_permission = checker.can_approve_transfer(user, resource)
    
    elif action == "create_push_allocation":
        from_org_id = kwargs.get("from_org_id")
        has_permission = checker.can_create_push_allocation(user, from_org_id)
    
    elif action == "create_recall":
        to_org_id = kwargs.get("to_org_id")
        has_permission = checker.can_create_recall(user, to_org_id)
    
    elif action == "confirm_receipt":
        if isinstance(resource, TransferRequest):
            has_permission = checker.can_confirm_receipt(user, resource)
    
    elif action == "dispatch_transfer":
        if isinstance(resource, TransferRequest):
            has_permission = checker.can_dispatch_transfer(user, resource)
    
    else:
        # 未知操作，默认拒绝
        has_permission = False
    
    if not has_permission:
        raise HTTPException(
            status_code=status.HTTP_403_FORBIDDEN,
            detail=f"权限不足：无法执行 {action} 操作"
        )
