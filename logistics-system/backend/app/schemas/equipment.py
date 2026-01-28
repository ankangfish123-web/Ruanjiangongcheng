from typing import Optional, Dict, Any
from uuid import UUID
from datetime import datetime
from pydantic import BaseModel, Field
from app.models.equipment import EquipmentType, EquipmentCategory

class EquipmentBase(BaseModel):
    name: str = Field(..., min_length=2, max_length=100)
    category: EquipmentCategory
    equipment_type: EquipmentType
    unit: str = Field(..., min_length=1, max_length=20)
    min_level: Optional[int] = None
    specifications: Optional[Dict[str, Any]] = None
    is_active: bool = True

class EquipmentCreate(EquipmentBase):
    pass

class EquipmentUpdate(BaseModel):
    name: Optional[str] = None
    category: Optional[EquipmentCategory] = None
    specifications: Optional[Dict[str, Any]] = None
    is_active: Optional[bool] = None

class EquipmentRead(EquipmentBase):
    id: UUID
    created_at: datetime
    updated_at: datetime

    class Config:
        from_attributes = True
