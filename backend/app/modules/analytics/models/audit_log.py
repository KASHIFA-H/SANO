"""
AuditLog Model
The central compliance and debugging trail.
Every significant system event is written here.

event_type: session_start | session_end | intent_predicted | retrieval |
            tool_call | llm_generation | escalation | pii_detected |
            api_call | config_change | user_login | user_logout |
            knowledge_ingested | data_deletion_request
actor: system | agent | admin | customer
"""

import uuid
from datetime import datetime

from sqlalchemy import DateTime, ForeignKey, String, Text
from sqlalchemy.dialects.postgresql import UUID
from sqlalchemy.orm import Mapped, mapped_column, relationship

from app.db.base import SANOBase


class AuditLog(SANOBase):
    __tablename__ = "audit_logs"

    # --- FKs ---
    session_id: Mapped[uuid.UUID | None] = mapped_column(
        UUID(as_uuid=True),
        ForeignKey("sessions.id", ondelete="SET NULL"),
        nullable=True,
        index=True,
    )
    user_id: Mapped[uuid.UUID | None] = mapped_column(
        UUID(as_uuid=True),
        ForeignKey("users.id", ondelete="SET NULL"),
        nullable=True,
        index=True,
    )

    # --- Event details ---
    event_type: Mapped[str] = mapped_column(
        String(100), nullable=False, index=True
    )
    event_detail: Mapped[str | None] = mapped_column(Text, nullable=True)
    actor: Mapped[str] = mapped_column(
        String(50), nullable=False, index=True
    )  # system | agent | admin | customer

    # --- Security context ---
    ip_address: Mapped[str | None] = mapped_column(String(45), nullable=True)
    auth_method: Mapped[str | None] = mapped_column(String(50), nullable=True)

    # --- Timing ---
    occurred_at: Mapped[datetime] = mapped_column(
        DateTime(timezone=True), nullable=False, index=True
    )

    # --- Relationships ---
    session: Mapped["Session | None"] = relationship(  # type: ignore[name-defined]
        "Session", back_populates="audit_logs"
    )
    user: Mapped["User | None"] = relationship(  # type: ignore[name-defined]
        "User", back_populates="audit_logs"
    )
