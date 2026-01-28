from typing import Optional, Dict, Any
from uuid import UUID
from decimal import Decimal
from datetime import datetime
from pydantic import BaseModel, Field
from app.models.inventory import ItemStatus
from app.schemas.equipment import EquipmentRead
from app.schemas.organization import OrganizationRead

class InventoryItemBase(BaseModel):
    serial_number: str = Field(..., min_length=1, max_length=100)
    status: ItemStatus = ItemStatus.NORMAL
    metadata_info: Optional[Dict[str, Any]] = None

class InventoryItemCreate(InventoryItemBase):
    equipment_id: UUID
    organization_id: Optional[UUID] = None

class InventoryItemUpdate(BaseModel):
    status: Optional[ItemStatus] = None
    organization_id: Optional[UUID] = None
    metadata_info: Optional[Dict[str, Any]] = None

class InventoryItemRead(InventoryItemBase):
    id: UUID
    equipment_id: UUID
    organization_id: Optional[UUID]
    acquired_at: Optional[datetime]
    
    # Optional nested models for detailed views
    equipment: Optional[EquipmentRead] = None
    organization: Optional[OrganizationRead] = None

    class Config:
        from_attributes = True

class InventoryQuantityBase(BaseModel):
    quantity: Decimal = Field(..., ge=0)
    reserved_quantity: Decimal = Field(default=0, ge=0)

class InventoryQuantityCreate(BaseModel):
    equipment_id: UUID
    organization_id: UUID
    quantity: Decimal = Field(..., ge=0)

class InventoryQuantityUpdate(BaseModel):
    quantity: Optional[Decimal] = Field(None, ge=0)
    reserved_quantity: Optional[Decimal] = Field(None, ge=0)

class InventoryQuantityRead(InventoryQuantityBase):
    id: UUID
    equipment_id: UUID
    organization_id: UUID
    last_updated: datetime
    
    equipment: Optional[EquipmentRead] = None
    organization: Optional[OrganizationRead] = None

    class Config:
        from_attributes = True
