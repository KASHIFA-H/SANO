"""
Intent Model
Stores the predicted intent for a session.
One record per session (1:1).

threshold_met: True when confidence_score >= configured threshold,
               which triggers zero-query proactive resolution.
"""

import uuid
from datetime import datetime

from sqlalchemy import Boolean, DateTime, ForeignKey, Numeric, String, Text
from sqlalchemy.dialects.postgresql import UUID
from sqlalchemy.orm import Mapped, mapped_column, relationship

from app.db.base import SANOBase


class Intent(SANOBase):
    __tablename__ = "intents"

    # --- FK ---
    session_id: Mapped[uuid.UUID] = mapped_column(
        UUID(as_uuid=True),
        ForeignKey("sessions.id", ondelete="CASCADE"),
        nullable=False,
        unique=True,  # 1:1 with session
        index=True,
    )

    # --- Prediction output ---
    predicted_intent: Mapped[str] = mapped_column(
        String(200), nullable=False
    )
    intent_category: Mapped[str | None] = mapped_column(
        String(100), nullable=True
    )  # e.g. billing | delivery | account | returns
    confidence_score: Mapped[float] = mapped_column(
        Numeric(5, 2), nullable=False
    )
    threshold_met: Mapped[bool] = mapped_column(
        Boolean, nullable=False, default=False
    )

    # --- Model info ---
    model_name: Mapped[str | None] = mapped_column(String(100), nullable=True)
    model_version: Mapped[str | None] = mapped_column(String(50), nullable=True)

    # --- Timing ---
    triggered_at: Mapped[datetime] = mapped_column(
        DateTime(timezone=True), nullable=False
    )

    # --- Relationship ---
    session: Mapped["Session"] = relationship(  # type: ignore[name-defined]
        "Session", back_populates="intent"
    )
