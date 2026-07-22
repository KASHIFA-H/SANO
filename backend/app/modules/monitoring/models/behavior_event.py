"""
BehaviorEvent Model
Stores raw frontend behavioral signals for a session.

event_type values:
  mouse_move | mouse_click | scroll | keyboard_activity |
  page_navigation | window_focus | window_blur | custom

All payload metadata is stored as a JSON string in `metadata_json`
so the schema stays flexible as new event types are added.
"""

import uuid
from datetime import datetime

from sqlalchemy import DateTime, ForeignKey, Index, Integer, String, Text
from sqlalchemy.dialects.postgresql import UUID
from sqlalchemy.orm import Mapped, mapped_column, relationship

from app.db.base import SANOBase

# Valid event types — enforced at service layer, not DB constraint
VALID_EVENT_TYPES = frozenset({
    "mouse_move",
    "mouse_click",
    "scroll",
    "keyboard_activity",
    "page_navigation",
    "window_focus",
    "window_blur",
    "custom",
})


class BehaviorEvent(SANOBase):
    __tablename__ = "behavior_events"

    # --- FK to session ---
    session_id: Mapped[uuid.UUID] = mapped_column(
        UUID(as_uuid=True),
        ForeignKey("sessions.id", ondelete="CASCADE"),
        nullable=False,
        index=True,
    )

    # --- Event classification ---
    event_type: Mapped[str] = mapped_column(
        String(50), nullable=False, index=True
    )  # mouse_move | mouse_click | scroll | keyboard_activity | page_navigation | window_focus | window_blur | custom

    # --- Page context ---
    page_url: Mapped[str | None] = mapped_column(String(500), nullable=True)
    page_title: Mapped[str | None] = mapped_column(String(200), nullable=True)

    # --- Coordinates (for mouse events) ---
    x_position: Mapped[int | None] = mapped_column(Integer, nullable=True)
    y_position: Mapped[int | None] = mapped_column(Integer, nullable=True)

    # --- Scroll depth (for scroll events) ---
    scroll_depth_px: Mapped[int | None] = mapped_column(Integer, nullable=True)
    scroll_depth_pct: Mapped[int | None] = mapped_column(Integer, nullable=True)

    # --- Flexible metadata (JSON string) ---
    metadata_json: Mapped[str | None] = mapped_column(
        Text, nullable=True
    )  # Any additional structured data (key pressed, element id, etc.)

    # --- Client timestamp (when event happened in the browser) ---
    client_timestamp: Mapped[datetime] = mapped_column(
        DateTime(timezone=True), nullable=False, index=True
    )

    # --- Relationship ---
    session: Mapped["Session"] = relationship(  # type: ignore[name-defined]
        "Session", back_populates="behavior_events"
    )

    # Composite index for efficient per-session event queries
    __table_args__ = (
        Index("ix_behavior_events_session_type", "session_id", "event_type"),
        Index("ix_behavior_events_session_ts", "session_id", "client_timestamp"),
    )
