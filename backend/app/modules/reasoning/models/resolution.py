"""
Resolution Model
Records the final outcome of a session — the AI-generated response,
verification status, and resolution type.
One record per session (1:1).

resolution_type: zero_query | conversational | escalated
verified: True when self-reflection check passed
"""

import uuid
from datetime import datetime

from sqlalchemy import Boolean, DateTime, ForeignKey, Numeric, String, Text
from sqlalchemy.dialects.postgresql import UUID
from sqlalchemy.orm import Mapped, mapped_column, relationship

from app.db.base import SANOBase
from app.modules.reasoning.models.resolution_chunk import resolution_chunks  # noqa: F401


class Resolution(SANOBase):
    __tablename__ = "resolutions"

    # --- FK ---
    session_id: Mapped[uuid.UUID] = mapped_column(
        UUID(as_uuid=True),
        ForeignKey("sessions.id", ondelete="CASCADE"),
        nullable=False,
        unique=True,  # 1:1 with session
        index=True,
    )

    # --- Resolution details ---
    resolution_type: Mapped[str] = mapped_column(
        String(50), nullable=False
    )  # zero_query | conversational | escalated
    response_text: Mapped[str] = mapped_column(Text, nullable=False)
    verified: Mapped[bool] = mapped_column(Boolean, nullable=False, default=False)
    resolution_status: Mapped[str] = mapped_column(
        String(30), nullable=False, default="pending"
    )  # pending | resolved | failed

    # --- Scoring ---
    confidence_score: Mapped[float | None] = mapped_column(
        Numeric(5, 2), nullable=True
    )
    execution_time_ms: Mapped[float | None] = mapped_column(
        Numeric(10, 2), nullable=True
    )  # LLM response time in milliseconds

    # --- Timing ---
    resolved_at: Mapped[datetime] = mapped_column(
        DateTime(timezone=True), nullable=False
    )

    # --- Relationships ---
    session: Mapped["Session"] = relationship(  # type: ignore[name-defined]
        "Session", back_populates="resolution"
    )
    knowledge_chunks: Mapped[list["KnowledgeChunk"]] = relationship(  # type: ignore[name-defined]
        "KnowledgeChunk",
        secondary="resolution_chunks",
        back_populates="resolutions",
        lazy="noload",
    )
