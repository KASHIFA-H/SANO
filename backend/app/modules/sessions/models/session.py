"""
Session Model
Represents one full customer support interaction from start to end.

A session is the central entity — almost every other table
links back to a session_id.

Status values: active | resolved | escalated | timed_out
Channel values: web | mobile | chat_widget
"""

import uuid
from datetime import datetime

from sqlalchemy import Boolean, DateTime, ForeignKey, Numeric, String
from sqlalchemy.dialects.postgresql import UUID
from sqlalchemy.orm import Mapped, mapped_column, relationship

from app.db.base import SANOBase


class Session(SANOBase):
    __tablename__ = "sessions"

    # --- Who started this session (authenticated staff user) ---
    created_by_id: Mapped[uuid.UUID | None] = mapped_column(
        UUID(as_uuid=True),
        ForeignKey("users.id", ondelete="SET NULL"),
        nullable=True,
        index=True,
    )

    # --- Customer reference (nullable — customer may be anonymous) ---
    customer_id: Mapped[uuid.UUID | None] = mapped_column(
        UUID(as_uuid=True), nullable=True, index=True
    )  # Will become FK when Customer table is added in future (CRM integration)

    # --- Session metadata ---
    channel: Mapped[str] = mapped_column(
        String(50), nullable=False
    )  # web | mobile | chat_widget
    status: Mapped[str] = mapped_column(
        String(30), nullable=False, default="active", index=True
    )  # active | resolved | escalated | timed_out

    # --- Timing ---
    start_time: Mapped[datetime] = mapped_column(
        DateTime(timezone=True), nullable=False
    )
    end_time: Mapped[datetime | None] = mapped_column(
        DateTime(timezone=True), nullable=True
    )

    # --- AI output ---
    confidence_score: Mapped[float | None] = mapped_column(
        Numeric(5, 2), nullable=True
    )
    zero_query_triggered: Mapped[bool] = mapped_column(
        Boolean, nullable=False, default=False
    )

    # --- Client info ---
    device_type: Mapped[str | None] = mapped_column(String(50), nullable=True)
    browser: Mapped[str | None] = mapped_column(String(100), nullable=True)
    os: Mapped[str | None] = mapped_column(String(50), nullable=True)
    city: Mapped[str | None] = mapped_column(String(100), nullable=True)

    # --- Relationships ---
    created_by: Mapped["User | None"] = relationship(  # type: ignore[name-defined]
        "User", foreign_keys=[created_by_id], lazy="noload"
    )
    context: Mapped["SessionContext | None"] = relationship(  # type: ignore[name-defined]
        "SessionContext", back_populates="session", uselist=False, lazy="noload",
        cascade="all, delete-orphan"
    )
    messages: Mapped[list["Message"]] = relationship(  # type: ignore[name-defined]
        "Message", back_populates="session", lazy="noload",
        cascade="all, delete-orphan"
    )
    behavior_events: Mapped[list["BehaviorEvent"]] = relationship(  # type: ignore[name-defined]
        "BehaviorEvent", back_populates="session", lazy="noload",
        cascade="all, delete-orphan"
    )
    intent: Mapped["Intent | None"] = relationship(  # type: ignore[name-defined]
        "Intent", back_populates="session", uselist=False, lazy="noload",
        cascade="all, delete-orphan"
    )
    resolution: Mapped["Resolution | None"] = relationship(  # type: ignore[name-defined]
        "Resolution", back_populates="session", uselist=False, lazy="noload",
        cascade="all, delete-orphan"
    )
    escalation: Mapped["Escalation | None"] = relationship(  # type: ignore[name-defined]
        "Escalation", back_populates="session", uselist=False, lazy="noload",
        cascade="all, delete-orphan"
    )
    audit_logs: Mapped[list["AuditLog"]] = relationship(  # type: ignore[name-defined]
        "AuditLog", back_populates="session", lazy="noload",
        cascade="all, delete-orphan"
    )
    pii_masking_records: Mapped[list["PIIMaskingRecord"]] = relationship(  # type: ignore[name-defined]
        "PIIMaskingRecord", back_populates="session", lazy="noload",
        cascade="all, delete-orphan"
    )
    integration_records: Mapped[list["IntegrationRecord"]] = relationship(  # type: ignore[name-defined]
        "IntegrationRecord", back_populates="session", lazy="noload",
        cascade="all, delete-orphan"
    )
