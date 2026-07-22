"""
PIIMaskingRecord Model
Records every PII detection and masking event.
Used for compliance reporting (GDPR / CCPA).

field_type: name | phone | email | account_number | payment_detail
masking_status: masked | failed
processed_by: ingestion_pipeline | reasoning_engine
"""

import uuid
from datetime import datetime

from sqlalchemy import Boolean, DateTime, ForeignKey, String
from sqlalchemy.dialects.postgresql import UUID
from sqlalchemy.orm import Mapped, mapped_column, relationship

from app.db.base import SANOBase


class PIIMaskingRecord(SANOBase):
    __tablename__ = "pii_masking_records"

    # --- FKs ---
    session_id: Mapped[uuid.UUID] = mapped_column(
        UUID(as_uuid=True),
        ForeignKey("sessions.id", ondelete="CASCADE"),
        nullable=False,
        index=True,
    )

    # --- PII event details ---
    field_type: Mapped[str] = mapped_column(
        String(50), nullable=False
    )  # name | phone | email | account_number | payment_detail
    masking_status: Mapped[str] = mapped_column(
        String(20), nullable=False
    )  # masked | failed
    masked_before_llm: Mapped[bool] = mapped_column(
        Boolean, nullable=False, default=True
    )

    # --- Compliance ---
    compliance_regulation: Mapped[str | None] = mapped_column(
        String(20), nullable=True
    )  # GDPR | CCPA
    processed_by: Mapped[str] = mapped_column(
        String(50), nullable=False
    )  # ingestion_pipeline | reasoning_engine

    # --- Timing ---
    detected_at: Mapped[datetime] = mapped_column(
        DateTime(timezone=True), nullable=False
    )

    # --- Relationship ---
    session: Mapped["Session"] = relationship(  # type: ignore[name-defined]
        "Session", back_populates="pii_masking_records"
    )
