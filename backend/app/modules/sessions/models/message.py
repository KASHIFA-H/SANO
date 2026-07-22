"""
Message Model
Represents a single message within a session.

Sender values: customer | system | agent
is_proactive: True when the message was a zero-query proactive offer.
"""

import uuid

from sqlalchemy import Boolean, DateTime, ForeignKey, String, Text, func
from sqlalchemy.dialects.postgresql import UUID
from sqlalchemy.orm import Mapped, mapped_column, relationship

from app.db.base import SANOBase


class Message(SANOBase):
    __tablename__ = "messages"

    # --- FK ---
    session_id: Mapped[uuid.UUID] = mapped_column(
        UUID(as_uuid=True),
        ForeignKey("sessions.id", ondelete="CASCADE"),
        nullable=False,
        index=True,
    )

    # --- Content ---
    sender: Mapped[str] = mapped_column(
        String(20), nullable=False
    )  # customer | system | agent
    content: Mapped[str] = mapped_column(Text, nullable=False)
    is_proactive: Mapped[bool] = mapped_column(
        Boolean, nullable=False, default=False
    )

    # --- Timestamp (separate from created_at for explicit ordering) ---
    sent_at: Mapped[str] = mapped_column(
        DateTime(timezone=True), server_default=func.now(), nullable=False
    )

    # --- Relationship ---
    session: Mapped["Session"] = relationship(  # type: ignore[name-defined]
        "Session", back_populates="messages"
    )
