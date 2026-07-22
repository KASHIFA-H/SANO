"""
Escalation Model
Records the transfer of a session to a human agent.
One record per session (1:1, optional — not every session escalates).

reason values: low_confidence | verification_failed | manual_takeover | out_of_scope
outcome values: resolved | unresolved
"""

import uuid
from datetime import datetime

from sqlalchemy import Boolean, DateTime, ForeignKey, String, Text
from sqlalchemy.dialects.postgresql import UUID
from sqlalchemy.orm import Mapped, mapped_column, relationship

from app.db.base import SANOBase


class Escalation(SANOBase):
    __tablename__ = "escalations"

    # --- FKs ---
    session_id: Mapped[uuid.UUID] = mapped_column(
        UUID(as_uuid=True),
        ForeignKey("sessions.id", ondelete="CASCADE"),
        nullable=False,
        unique=True,  # 1:1 optional with session
        index=True,
    )
    agent_id: Mapped[uuid.UUID | None] = mapped_column(
        UUID(as_uuid=True),
        ForeignKey("users.id", ondelete="SET NULL"),
        nullable=True,
        index=True,
    )

    # --- Escalation details ---
    reason: Mapped[str] = mapped_column(
        String(100), nullable=False, index=True
    )  # low_confidence | verification_failed | manual_takeover | out_of_scope
    context_transferred: Mapped[bool] = mapped_column(
        Boolean, nullable=False, default=False
    )

    # --- Timing ---
    escalated_at: Mapped[datetime] = mapped_column(
        DateTime(timezone=True), nullable=False
    )
    resolved_at: Mapped[datetime | None] = mapped_column(
        DateTime(timezone=True), nullable=True
    )

    # --- Resolution ---
    agent_notes: Mapped[str | None] = mapped_column(Text, nullable=True)
    outcome: Mapped[str | None] = mapped_column(
        String(30), nullable=True
    )  # resolved | unresolved

    # --- Relationships ---
    session: Mapped["Session"] = relationship(  # type: ignore[name-defined]
        "Session", back_populates="escalation"
    )
    agent: Mapped["User | None"] = relationship(  # type: ignore[name-defined]
        "User", back_populates="escalations"
    )
