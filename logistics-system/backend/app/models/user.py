from enum import Enum as PyEnum
from typing import Optional
from uuid import UUID
from sqlalchemy import String, Boolean, Enum, ForeignKey
from sqlalchemy.orm import Mapped, mapped_column, relationship

from app.core.database import Base
from app.models.base import UUIDMixin, TimestampMixin


class Role(str, PyEnum):
    """用户角色枚举"""
    SYSTEM_ADMIN = "system_admin"      # 系统管理员：全部权限
    ORG_LEADER = "org_leader"          # 编制负责人：可批准申请、主动下发、召回
    ORG_MEMBER = "org_member"          # 编制成员：可申请、确认接收


class User(Base, UUIDMixin, TimestampMixin):
    """用户模型"""
    __tablename__ = "users"

    username: Mapped[str] = mapped_column(String(50), unique=True, nullable=False, index=True)
    hashed_password: Mapped[str] = mapped_column(String(255), nullable=False)
    full_name: Mapped[str] = mapped_column(String(100), nullable=False)
    
    organization_id: Mapped[Optional[UUID]] = mapped_column(
        ForeignKey("organizations.id"), 
        nullable=True,
        comment="所属编制（系统管理员可为空）"
    )
    role: Mapped[Role] = mapped_column(Enum(Role), nullable=False, default=Role.ORG_MEMBER)
    is_active: Mapped[bool] = mapped_column(Boolean, default=True, nullable=False)

    # Relationship
    organization: Mapped[Optional["Organization"]] = relationship("Organization")

    def __repr__(self):
        return f"<User {self.username} ({self.role})>"
