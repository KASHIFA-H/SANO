"""
IntegrationRecord Model
Logs every outbound API call to external enterprise systems.
Used for audit, debugging, and retry tracking.

integration_type: crm | ticketing | billing | notification | auth
response_status: success | failure | timeout
called_by: reasoning_engine | admin | escalation
"""

import uuid
from datetime import datetime

from sqlalchemy import DateTime, ForeignKey, Integer, String, Text
from sqlalchemy.dialects.postgresql import UUID
from sqlalchemy.orm import Mapped, mapped_column, relationship

from app.db.base import SANOBase


class IntegrationRecord(SANOBase):
    __tablename__ = "integration_records"

    # --- FK ---
    session_id: Mapped[uuid.UUID | None] = mapped_column(
        UUID(as_uuid=True),
        ForeignKey("sessions.id", ondelete="SET NULL"),
        nullable=True,
        index=True,
    )

    # --- Integration details ---
    integration_type: Mapped[str] = mapped_column(
        String(50), nullable=False, index=True
    )  # crm | ticketing | billing | notification | auth
    api_endpoint: Mapped[str] = mapped_column(String(500), nullable=False)
    auth_method: Mapped[str] = mapped_column(
        String(50), nullable=False
    )  # api_key | oauth2

    # --- Request / Response ---
    request_payload: Mapped[str | None] = mapped_column(
        Text, nullable=True
    )  # PII-masked JSON
    response_status: Mapped[str] = mapped_column(
        String(20), nullable=False
    )  # success | failure | timeout
    response_body: Mapped[str | None] = mapped_column(
        Text, nullable=True
    )  # truncated response for audit

    # --- Retry ---
    retry_count: Mapped[int] = mapped_column(Integer, nullable=False, default=0)

    # --- Actor ---
    called_by: Mapped[str] = mapped_column(
        String(50), nullable=False
    )  # reasoning_engine | admin | escalation

    # --- Timing ---
    called_at: Mapped[datetime] = mapped_column(
        DateTime(timezone=True), nullable=False
    )

    # --- Relationship ---
    session: Mapped["Session | None"] = relationship(  # type: ignore[name-defined]
        "Session", back_populates="integration_records"
    )
