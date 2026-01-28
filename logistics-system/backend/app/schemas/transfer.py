from typing import Optional, List
from uuid import UUID
from decimal import Decimal
from datetime import datetime
from pydantic import BaseModel, Field
from app.models.transfer import TransferType, TransferStatus, TransferItemStatus
from app.models.equipment import EquipmentType
from app.schemas.organization import OrganizationRead
from app.schemas.equipment import EquipmentRead

class TransferRequestBase(BaseModel):
    request_type: TransferType
    from_org_id: UUID
    to_org_id: UUID
    equipment_id: UUID
    equipment_type: EquipmentType
    quantity: Decimal = Field(..., gt=0)
    reason: Optional[str] = None

class TransferRequestCreate(TransferRequestBase):
    requested_by: UUID

class TransferAction(BaseModel):
    action_by: UUID
    comment: Optional[str] = None

class TransferItemRead(BaseModel):
    id: UUID
    transfer_id: UUID
    inventory_item_id: UUID
    status: TransferItemStatus
    
    class Config:
        from_attributes = True

class TransferRequestRead(TransferRequestBase):
    id: UUID
    status: TransferStatus
    requested_by: UUID
    approved_by: Optional[UUID]
    created_at: datetime
    updated_at: datetime
    completed_at: Optional[datetime]
    
    from_org: Optional[OrganizationRead] = None
    to_org: Optional[OrganizationRead] = None
    equipment: Optional[EquipmentRead] = None
    items: List[TransferItemRead] = []

    class Config:
        from_attributes = True
