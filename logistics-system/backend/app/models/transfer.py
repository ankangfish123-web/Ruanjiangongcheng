from enum import Enum as PyEnum
from typing import Optional, List
from decimal import Decimal
from uuid import UUID
from datetime import datetime
from sqlalchemy import String, ForeignKey, Enum, Numeric, Text, DateTime, Uuid
from sqlalchemy.orm import Mapped, mapped_column, relationship

from app.core.database import Base
from app.models.base import UUIDMixin, TimestampMixin
from app.models.organization import Organization
from app.models.equipment import EquipmentCatalog, EquipmentType
from app.models.inventory import InventoryItem

class TransferType(str, PyEnum):
    PULL_REQUEST = "PULL_REQUEST"       # 下级申请
    PUSH_ALLOCATION = "PUSH_ALLOCATION" # 上级下发
    RECALL = "RECALL"                   # 紧急召回

class TransferStatus(str, PyEnum):
    PENDING = "PENDING"
    APPROVED = "APPROVED"
    REJECTED = "REJECTED"
    IN_TRANSIT = "IN_TRANSIT"
    RECEIVED = "RECEIVED"
    RETURNED = "RETURNED"
    CANCELLED = "CANCELLED"

class TransferRequest(Base, UUIDMixin, TimestampMixin):
    __tablename__ = "transfer_requests"

    request_type: Mapped[TransferType] = mapped_column(Enum(TransferType), nullable=False)
    status: Mapped[TransferStatus] = mapped_column(Enum(TransferStatus), default=TransferStatus.PENDING, nullable=False, index=True)
    
    from_org_id: Mapped[UUID] = mapped_column(ForeignKey("organizations.id"), nullable=False)
    to_org_id: Mapped[UUID] = mapped_column(ForeignKey("organizations.id"), nullable=False)
    
    equipment_id: Mapped[UUID] = mapped_column(ForeignKey("equipment_catalog.id"), nullable=False)
    equipment_type: Mapped[EquipmentType] = mapped_column(Enum(EquipmentType), nullable=False)
    quantity: Mapped[Decimal] = mapped_column(Numeric(10, 2), nullable=False)
    
    reason: Mapped[Optional[str]] = mapped_column(Text, nullable=True)
    
    # Users will be linked later when User model exists
    requested_by: Mapped[UUID] = mapped_column(Uuid, nullable=False) 
    approved_by: Mapped[Optional[UUID]] = mapped_column(Uuid, nullable=True)
    
    completed_at: Mapped[Optional[datetime]] = mapped_column(DateTime(timezone=True), nullable=True)

    # Relationships
    from_org: Mapped["Organization"] = relationship("Organization", foreign_keys=[from_org_id])
    to_org: Mapped["Organization"] = relationship("Organization", foreign_keys=[to_org_id])
    equipment: Mapped["EquipmentCatalog"] = relationship("EquipmentCatalog")
    items: Mapped[List["TransferItem"]] = relationship("TransferItem", back_populates="transfer", cascade="all, delete-orphan")

class TransferItemStatus(str, PyEnum):
    PENDING = "PENDING"
    IN_TRANSIT = "IN_TRANSIT"
    RECEIVED = "RECEIVED"
    REJECTED = "REJECTED"

class TransferItem(Base, UUIDMixin):
    """
    Tracks individual serialized items in a transfer.
    Not used for quantified equipment.
    """
    __tablename__ = "transfer_items"

    transfer_id: Mapped[UUID] = mapped_column(ForeignKey("transfer_requests.id"), nullable=False)
    inventory_item_id: Mapped[UUID] = mapped_column(ForeignKey("inventory_items.id"), nullable=False)
    status: Mapped[TransferItemStatus] = mapped_column(Enum(TransferItemStatus), default=TransferItemStatus.PENDING, nullable=False)

    # Relationships
    transfer: Mapped["TransferRequest"] = relationship("TransferRequest", back_populates="items")
    inventory_item: Mapped["InventoryItem"] = relationship("InventoryItem")
