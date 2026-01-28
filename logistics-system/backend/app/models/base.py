from datetime import datetime
from uuid import uuid4, UUID
from sqlalchemy import DateTime, func
from sqlalchemy.orm import Mapped, mapped_column
from typing import Optional

class TimestampMixin:
    created_at: Mapped[datetime] = mapped_column(
        DateTime(timezone=True), server_default=func.now(), nullable=False
    )
    updated_at: Mapped[datetime] = mapped_column(
        DateTime(timezone=True), 
        server_default=func.now(), 
        onupdate=func.now(), 
        nullable=False
    )

class UUIDMixin:
    id: Mapped[UUID] = mapped_column(
        primary_key=True, default=uuid4, index=True
    )
