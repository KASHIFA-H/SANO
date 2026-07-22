"""
SANO SQLAlchemy Declarative Base
All ORM models must inherit from SANOBase.

Provides:
  - UUID primary key  (id)
  - created_at / updated_at auto-timestamps
  - Consistent __repr__

Every model across all modules imports SANOBase from here,
ensuring consistent table structure and migration tracking.

Usage:
    from app.db.base import SANOBase

    class Customer(SANOBase):
        __tablename__ = "customers"
        name: Mapped[str] = mapped_column(String(100))
"""

import uuid
from datetime import datetime, timezone

from sqlalchemy import DateTime, func
from sqlalchemy.dialects.postgresql import UUID
from sqlalchemy.orm import DeclarativeBase, Mapped, mapped_column


class SANOBase(DeclarativeBase):
    """
    Declarative base for all SANO ORM models.
    Every model must define its own __tablename__.
    """

    # All tables share a UUID primary key
    id: Mapped[uuid.UUID] = mapped_column(
        UUID(as_uuid=True),
        primary_key=True,
        default=uuid.uuid4,
        index=True,
        nullable=False,
    )

    # Auto-managed audit timestamps
    created_at: Mapped[datetime] = mapped_column(
        DateTime(timezone=True),
        server_default=func.now(),
        nullable=False,
    )
    updated_at: Mapped[datetime] = mapped_column(
        DateTime(timezone=True),
        server_default=func.now(),
        onupdate=lambda: datetime.now(timezone.utc),
        nullable=False,
    )

    def __repr__(self) -> str:
        return f"<{self.__class__.__name__} id={self.id}>"
