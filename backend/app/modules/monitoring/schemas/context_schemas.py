"""
Context Processing Schemas — Pydantic v2
Response models for session context endpoints.
"""

from datetime import datetime
from typing import Any, Optional

from pydantic import BaseModel


class SessionContextResponse(BaseModel):
    """Computed context profile for a session."""
    id: str
    session_id: str

    # Event counts
    total_events: int
    mouse_click_count: int
    mouse_move_count: int
    scroll_count: int
    keyboard_activity_count: int
    page_navigation_count: int
    window_focus_count: int
    window_blur_count: int

    # Engagement metrics
    active_duration_seconds: float
    max_scroll_depth_pct: int
    unique_pages_visited: int
    pages_visited: list[str]

    # Derived signals
    is_frustrated: bool
    engagement_score: float

    # Timing
    last_event_at: Optional[datetime]
    processed_at: datetime
    created_at: datetime
    updated_at: datetime

    @classmethod
    def from_orm(cls, ctx) -> "SessionContextResponse":
        import json
        pages = []
        if ctx.pages_visited_json:
            try:
                pages = json.loads(ctx.pages_visited_json)
            except Exception:
                pages = []
        return cls(
            id=str(ctx.id),
            session_id=str(ctx.session_id),
            total_events=ctx.total_events,
            mouse_click_count=ctx.mouse_click_count,
            mouse_move_count=ctx.mouse_move_count,
            scroll_count=ctx.scroll_count,
            keyboard_activity_count=ctx.keyboard_activity_count,
            page_navigation_count=ctx.page_navigation_count,
            window_focus_count=ctx.window_focus_count,
            window_blur_count=ctx.window_blur_count,
            active_duration_seconds=ctx.active_duration_seconds,
            max_scroll_depth_pct=ctx.max_scroll_depth_pct,
            unique_pages_visited=ctx.unique_pages_visited,
            pages_visited=pages,
            is_frustrated=ctx.is_frustrated == "true",
            engagement_score=ctx.engagement_score,
            last_event_at=ctx.last_event_at,
            processed_at=ctx.processed_at,
            created_at=ctx.created_at,
            updated_at=ctx.updated_at,
        )
