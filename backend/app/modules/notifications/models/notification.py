"""
Notification Model
Stores in-app notifications for staff users.

notification_type values:
  zero_query_resolution | session_escalated | session_resolved |
  knowledge_indexed | config_changed | system_alert | user_created

Design is WebSocket-ready: the push delivery layer can be added
later without changing this schema — the REST polling API already
provides the full notification feed.
"""

import uuid
from datetime import datetime

from sqlalchemy import Boolean, DateTime, ForeignKey, String, Text
from sqlalchemy.dialects.postgresql import UUID
from sqlalchemy.orm import Mapped, mapped_column, relationship

from app.db.base import SANOBase

VALID_NOTIFICATION_TYPES = frozenset({
    "zero_query_resolution",
    "session_escalated",
    "session_resolved",
    "knowledge_indexed",
    "config_changed",
    "system_alert",
    "user_created",
})


class Notification(SANOBase):
    __tablename__ = "notifications"

    # --- Recipient ---
    recipient_id: Mapped[uuid.UUID] = mapped_column(
        UUID(as_uuid=True),
        ForeignKey("users.id", ondelete="CASCADE"),
        nullable=False,
        index=True,
    )

    # --- Classification ---
    notification_type: Mapped[str] = mapped_column(
        String(60), nullable=False, index=True
    )

    # --- Content ---
    title: Mapped[str] = mapped_column(String(200), nullable=False)
    body: Mapped[str] = mapped_column(Text, nullable=False)

    # --- Related entity (optional) ---
    session_id: Mapped[uuid.UUID | None] = mapped_column(
        UUID(as_uuid=True),
        ForeignKey("sessions.id", ondelete="SET NULL"),
        nullable=True,
        index=True,
    )
    reference_id: Mapped[str | None] = mapped_column(
        String(200), nullable=True
    )  # generic reference (e.g. resolution_id, doc_id)

    # --- State ---
    is_read: Mapped[bool] = mapped_column(
        Boolean, nullable=False, default=False, index=True
    )
    read_at: Mapped[datetime | None] = mapped_column(
        DateTime(timezone=True), nullable=True
    )

    # --- Delivery (WebSocket-ready flag) ---
    is_delivered: Mapped[bool] = mapped_column(
        Boolean, nullable=False, default=False
    )  # True once pushed via WebSocket; always False until WS is implemented

    # --- Relationships ---
    recipient: Mapped["User"] = relationship(  # type: ignore[name-defined]
        "User", lazy="noload"
    )
