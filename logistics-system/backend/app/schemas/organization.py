from typing import Optional
from uuid import UUID
from datetime import datetime
from pydantic import BaseModel, Field

class OrganizationBase(BaseModel):
    name: str = Field(..., min_length=2, max_length=100)
    code: str = Field(..., min_length=2, max_length=50)
    level: int = Field(..., ge=1, le=10)
    is_active: bool = True

class OrganizationCreate(OrganizationBase):
    parent_id: Optional[UUID] = None

class OrganizationUpdate(BaseModel):
    name: Optional[str] = Field(None, min_length=2, max_length=100)
    is_active: Optional[bool] = None

class OrganizationRead(OrganizationBase):
    id: UUID
    parent_id: Optional[UUID]
    path: str
    created_at: datetime
    updated_at: datetime

    class Config:
        from_attributes = True
