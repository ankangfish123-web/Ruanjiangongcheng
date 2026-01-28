from enum import Enum as PyEnum
from typing import Optional
from sqlalchemy import String, Integer, Enum, Boolean
from sqlalchemy.dialects.postgresql import JSONB
from sqlalchemy.orm import Mapped, mapped_column

from app.core.database import Base
from app.models.base import UUIDMixin, TimestampMixin

class EquipmentType(str, PyEnum):
    SERIALIZED = "SERIALIZED"  # 单件装备（如枪支）
    QUANTIFIED = "QUANTIFIED"  # 数量型装备（如弹药）

class EquipmentCategory(str, PyEnum):
    WEAPON = "WEAPON"
    VEHICLE = "VEHICLE"
    AMMUNITION = "AMMUNITION"
    FUEL = "FUEL"
    COMMUNICATION = "COMMUNICATION"
    OTHER = "OTHER"

class EquipmentCatalog(Base, UUIDMixin, TimestampMixin):
    __tablename__ = "equipment_catalog"

    name: Mapped[str] = mapped_column(String(100), nullable=False, index=True)
    category: Mapped[EquipmentCategory] = mapped_column(Enum(EquipmentCategory), nullable=False)
    equipment_type: Mapped[EquipmentType] = mapped_column(Enum(EquipmentType), nullable=False)
    unit: Mapped[str] = mapped_column(String(20), nullable=False, comment="Unit of measurement e.g. piece, kg, liter")
    
    min_level: Mapped[Optional[int]] = mapped_column(Integer, nullable=True, comment="Minimum organization level allowed to hold this")
    specifications: Mapped[Optional[dict]] = mapped_column(JSONB, nullable=True)
    is_active: Mapped[bool] = mapped_column(Boolean, default=True)

    def __repr__(self):
        return f"<EquipmentCatalog {self.name} ({self.equipment_type})>"
