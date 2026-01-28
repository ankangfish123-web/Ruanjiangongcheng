from typing import Optional, List
from uuid import UUID
from sqlalchemy import String, Integer, ForeignKey, Boolean, Index
from sqlalchemy.orm import Mapped, mapped_column, relationship

from app.core.database import Base
from app.models.base import UUIDMixin, TimestampMixin

class Organization(Base, UUIDMixin, TimestampMixin):
    __tablename__ = "organizations"

    name: Mapped[str] = mapped_column(String(100), nullable=False)
    code: Mapped[str] = mapped_column(String(50), unique=True, nullable=False, index=True)
    level: Mapped[int] = mapped_column(Integer, nullable=False, comment="1=Battalion, 2=Company, 3=Platoon, 4=Squad")
    
    parent_id: Mapped[Optional[UUID]] = mapped_column(ForeignKey("organizations.id"), nullable=True)
    path: Mapped[str] = mapped_column(String(255), nullable=False, index=True, comment="Materialized path e.g. /uuid/uuid/")
    is_active: Mapped[bool] = mapped_column(Boolean, default=True)

    # Relationships
    parent: Mapped[Optional["Organization"]] = relationship("Organization", remote_side="Organization.id", back_populates="children")
    children: Mapped[List["Organization"]] = relationship("Organization", back_populates="parent", cascade="all, delete-orphan")
    
    # Inventory relationships will be added later
    
    __table_args__ = (
        Index("ix_organizations_path_prefix", path, postgresql_ops={"path": "varchar_pattern_ops"}),
    )

    def __repr__(self):
        return f"<Organization {self.code} - {self.name}>"
