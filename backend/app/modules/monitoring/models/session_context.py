"""
SessionContext Model
Stores computed context derived from raw BehaviorEvents for a session.
One record per session (1:1, upserted on each context build).

Populated by the Context Processing service — not by the frontend.
The intent predictor (Phase 10) will read from this table.
"""

import uuid
from datetime import datetime

from sqlalchemy import DateTime, Float, ForeignKey, Index, Integer, String, Text
from sqlalchemy.dialects.postgresql import UUID
from sqlalchemy.orm import Mapped, mapped_column, relationship

from app.db.base import SANOBase


class SessionContext(SANOBase):
    __tablename__ = "session_contexts"

    # --- FK to session (unique — one context per session) ---
    session_id: Mapped[uuid.UUID] = mapped_column(
        UUID(as_uuid=True),
        ForeignKey("sessions.id", ondelete="CASCADE"),
        nullable=False,
        unique=True,
        index=True,
    )

    # --- Event counts ---
    total_events: Mapped[int] = mapped_column(Integer, nullable=False, default=0)
    mouse_click_count: Mapped[int] = mapped_column(Integer, nullable=False, default=0)
    mouse_move_count: Mapped[int] = mapped_column(Integer, nullable=False, default=0)
    scroll_count: Mapped[int] = mapped_column(Integer, nullable=False, default=0)
    keyboard_activity_count: Mapped[int] = mapped_column(Integer, nullable=False, default=0)
    page_navigation_count: Mapped[int] = mapped_column(Integer, nullable=False, default=0)
    window_focus_count: Mapped[int] = mapped_column(Integer, nullable=False, default=0)
    window_blur_count: Mapped[int] = mapped_column(Integer, nullable=False, default=0)

    # --- Engagement metrics ---
    active_duration_seconds: Mapped[float] = mapped_column(Float, nullable=False, default=0.0)
    # time between first and last event
    max_scroll_depth_pct: Mapped[int] = mapped_column(Integer, nullable=False, default=0)
    unique_pages_visited: Mapped[int] = mapped_column(Integer, nullable=False, default=0)

    # --- Derived signals ---
    is_frustrated: Mapped[bool] = mapped_column(
        # heuristic: high click + low scroll + short duration
        String(5), nullable=False, default="false"
    )
    engagement_score: Mapped[float] = mapped_column(
        Float, nullable=False, default=0.0
    )  # 0.0 – 1.0 normalised score

    # --- Pages visited (JSON list of unique URLs) ---
    pages_visited_json: Mapped[str | None] = mapped_column(Text, nullable=True)

    # --- Last event timestamp ---
    last_event_at: Mapped[datetime | None] = mapped_column(
        DateTime(timezone=True), nullable=True
    )

    # --- When this context was last computed ---
    processed_at: Mapped[datetime] = mapped_column(
        DateTime(timezone=True), nullable=False
    )

    # --- Relationship ---
    session: Mapped["Session"] = relationship(  # type: ignore[name-defined]
        "Session", back_populates="context", lazy="noload"
    )
