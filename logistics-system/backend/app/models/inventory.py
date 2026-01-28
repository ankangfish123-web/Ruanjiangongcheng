from datetime import datetime
from enum import Enum as PyEnum
from typing import Optional
from decimal import Decimal
from uuid import UUID
from sqlalchemy import String, ForeignKey, Enum, Numeric, Index, CheckConstraint, DateTime
from sqlalchemy.dialects.postgresql import JSONB
from sqlalchemy.orm import Mapped, mapped_column, relationship

from app.core.database import Base
from app.models.base import UUIDMixin, TimestampMixin
from app.models.organization import Organization
from app.models.equipment import EquipmentCatalog

class ItemStatus(str, PyEnum):
    NORMAL = "NORMAL"
    DAMAGED = "DAMAGED"
    UNDER_REPAIR = "UNDER_REPAIR"
    SCRAPPED = "SCRAPPED"
    LOST = "LOST"

class InventoryItem(Base, UUIDMixin):
    """单件装备库存"""
    __tablename__ = "inventory_items"

    equipment_id: Mapped[UUID] = mapped_column(ForeignKey("equipment_catalog.id"), nullable=False)
    organization_id: Mapped[Optional[UUID]] = mapped_column(ForeignKey("organizations.id"), nullable=True, comment="NULL means in transit or not assigned")
    
    serial_number: Mapped[str] = mapped_column(String(100), unique=True, nullable=False, index=True)
    status: Mapped[ItemStatus] = mapped_column(Enum(ItemStatus), default=ItemStatus.NORMAL, nullable=False)
    
    acquired_at: Mapped[Optional[datetime]] = mapped_column(DateTime(timezone=True))
    metadata_info: Mapped[Optional[dict]] = mapped_column(JSONB, nullable=True)

    # Relationships
    equipment: Mapped["EquipmentCatalog"] = relationship("EquipmentCatalog")
    organization: Mapped["Organization"] = relationship("Organization")

    __table_args__ = (
        Index("ix_inv_item_org_equip", "organization_id", "equipment_id"),
    )

class InventoryQuantity(Base, UUIDMixin, TimestampMixin):
    """数量型装备库存"""
    __tablename__ = "inventory_quantity"

    equipment_id: Mapped[UUID] = mapped_column(ForeignKey("equipment_catalog.id"), nullable=False)
    organization_id: Mapped[UUID] = mapped_column(ForeignKey("organizations.id"), nullable=False)
    
    quantity: Mapped[Decimal] = mapped_column(Numeric(10, 2), default=0, nullable=False)
    reserved_quantity: Mapped[Decimal] = mapped_column(Numeric(10, 2), default=0, nullable=False, comment="Locked for transfer")

    # Relationships
    equipment: Mapped["EquipmentCatalog"] = relationship("EquipmentCatalog")
    organization: Mapped["Organization"] = relationship("Organization")

    __table_args__ = (
        Index("ix_inv_qty_org_equip", "organization_id", "equipment_id", unique=True),
        CheckConstraint("quantity >= 0", name="check_quantity_positive"),
        CheckConstraint("reserved_quantity >= 0", name="check_reserved_positive"),
        CheckConstraint("quantity >= reserved_quantity", name="check_quantity_ge_reserved"),
    )
