"""
Context Processing Service
Processes raw BehaviorEvents for a session into a structured
SessionContext — event counts, engagement metrics, derived signals.

Design principles:
  - Pure computation — no LLM, no AI, no external calls.
  - Idempotent — calling process_context() multiple times on the same
    session always replaces the previous context record.
  - Ready for the intent predictor (Phase 10) to read from.
"""

import json
import uuid
from datetime import datetime, timezone
from typing import Optional

from sqlalchemy.ext.asyncio import AsyncSession

from app.core.exceptions import NotFoundError
from app.core.logger import get_logger
from app.modules.monitoring.models.session_context import SessionContext
from app.modules.monitoring.repositories.behavior_repository import BehaviorRepository
from app.modules.monitoring.repositories.context_repository import ContextRepository
from app.modules.monitoring.schemas.context_schemas import SessionContextResponse
from app.modules.sessions.repositories.session_repository import SessionRepository
from app.modules.users.models.user import User

logger = get_logger(__name__)

# Heuristic thresholds
_FRUSTRATION_CLICKS = 8          # >= N rapid clicks with low scroll
_FRUSTRATION_MAX_SCROLL = 20     # scroll depth % below this
_FRUSTRATION_MIN_DURATION = 5.0  # seconds — too short to have read anything


class ContextService:
    def __init__(self, db: AsyncSession) -> None:
        self._behavior_repo = BehaviorRepository(db)
        self._context_repo = ContextRepository(db)
        self._session_repo = SessionRepository(db)

    # -------------------------------------------------------
    # Build / refresh context for a session
    # -------------------------------------------------------

    async def process_context(
        self, session_id: uuid.UUID, current_user: User
    ) -> SessionContextResponse:
        """
        Fetches all behavior events for the session, computes metrics,
        and upserts the SessionContext record.
        Returns the computed context.
        """
        session = await self._session_repo.get_by_id(session_id)
        if not session:
            raise NotFoundError(f"Session {session_id} not found.")
        self._assert_access(session, current_user)

        # Fetch all events for this session (no pagination — full scan)
        events, total = await self._behavior_repo.list_by_session(
            session_id, page=1, page_size=10_000
        )

        if total == 0:
            logger.info(f"No events to process for session {session_id}")

        # --- Count by type ---
        counts: dict[str, int] = {}
        for e in events:
            counts[e.event_type] = counts.get(e.event_type, 0) + 1

        # --- Duration: time between first and last event ---
        timestamps = sorted(
            [e.client_timestamp for e in events if e.client_timestamp],
            key=lambda t: t
        )
        duration_sec = 0.0
        last_event_at: Optional[datetime] = None
        if len(timestamps) >= 2:
            delta = timestamps[-1] - timestamps[0]
            duration_sec = delta.total_seconds()
            last_event_at = timestamps[-1]
        elif len(timestamps) == 1:
            last_event_at = timestamps[0]

        # --- Max scroll depth ---
        scroll_depths = [
            e.scroll_depth_pct for e in events
            if e.event_type == "scroll" and e.scroll_depth_pct is not None
        ]
        max_scroll_pct = max(scroll_depths) if scroll_depths else 0

        # --- Unique pages visited ---
        pages_visited = list({
            e.page_url for e in events if e.page_url
        })
        unique_pages = len(pages_visited)

        # --- Frustration heuristic ---
        click_count = counts.get("mouse_click", 0)
        is_frustrated = (
            click_count >= _FRUSTRATION_CLICKS
            and max_scroll_pct <= _FRUSTRATION_MAX_SCROLL
            and duration_sec < _FRUSTRATION_MIN_DURATION
        )

        # --- Engagement score 0.0 – 1.0 ---
        engagement_score = self._compute_engagement(
            total_events=total,
            duration_sec=duration_sec,
            scroll_depth=max_scroll_pct,
            page_nav=counts.get("page_navigation", 0),
            keyboard=counts.get("keyboard_activity", 0),
        )

        # --- Build / replace context record (true upsert) ---
        existing = await self._context_repo.get_by_session(session_id)
        if existing:
            # Update in place — avoids unique constraint violation on reprocess
            existing.total_events = total
            existing.mouse_click_count = counts.get("mouse_click", 0)
            existing.mouse_move_count = counts.get("mouse_move", 0)
            existing.scroll_count = counts.get("scroll", 0)
            existing.keyboard_activity_count = counts.get("keyboard_activity", 0)
            existing.page_navigation_count = counts.get("page_navigation", 0)
            existing.window_focus_count = counts.get("window_focus", 0)
            existing.window_blur_count = counts.get("window_blur", 0)
            existing.active_duration_seconds = round(duration_sec, 2)
            existing.max_scroll_depth_pct = max_scroll_pct
            existing.unique_pages_visited = unique_pages
            existing.pages_visited_json = json.dumps(pages_visited)
            existing.is_frustrated = "true" if is_frustrated else "false"
            existing.engagement_score = round(engagement_score, 4)
            existing.last_event_at = last_event_at
            existing.processed_at = datetime.now(timezone.utc)
            saved = await self._context_repo.upsert(existing)
        else:
            ctx = SessionContext(
                session_id=session_id,
                total_events=total,
                mouse_click_count=counts.get("mouse_click", 0),
                mouse_move_count=counts.get("mouse_move", 0),
                scroll_count=counts.get("scroll", 0),
                keyboard_activity_count=counts.get("keyboard_activity", 0),
                page_navigation_count=counts.get("page_navigation", 0),
                window_focus_count=counts.get("window_focus", 0),
                window_blur_count=counts.get("window_blur", 0),
                active_duration_seconds=round(duration_sec, 2),
                max_scroll_depth_pct=max_scroll_pct,
                unique_pages_visited=unique_pages,
                pages_visited_json=json.dumps(pages_visited),
                is_frustrated="true" if is_frustrated else "false",
                engagement_score=round(engagement_score, 4),
                last_event_at=last_event_at,
                processed_at=datetime.now(timezone.utc),
            )
            saved = await self._context_repo.upsert(ctx)
        logger.info(
            f"Context processed for session {session_id}: "
            f"events={total}, score={engagement_score:.3f}, frustrated={is_frustrated}"
        )
        return SessionContextResponse.from_orm(saved)

    # -------------------------------------------------------
    # Get existing context (without reprocessing)
    # -------------------------------------------------------

    async def get_context(
        self, session_id: uuid.UUID, current_user: User
    ) -> SessionContextResponse:
        session = await self._session_repo.get_by_id(session_id)
        if not session:
            raise NotFoundError(f"Session {session_id} not found.")
        self._assert_access(session, current_user)

        ctx = await self._context_repo.get_by_session(session_id)
        if not ctx:
            raise NotFoundError(
                "No context found. Call POST /process to generate it first."
            )
        return SessionContextResponse.from_orm(ctx)

    # -------------------------------------------------------
    # Private helpers
    # -------------------------------------------------------

    @staticmethod
    def _compute_engagement(
        total_events: int,
        duration_sec: float,
        scroll_depth: int,
        page_nav: int,
        keyboard: int,
    ) -> float:
        """
        Lightweight, deterministic engagement score.
        Weighted sum of normalised signals, clamped to [0, 1].
        No ML — purely rule-based for now.
        """
        if total_events == 0:
            return 0.0

        # Normalise each signal to 0–1
        ev_score = min(total_events / 50.0, 1.0)          # 50+ events = full score
        dur_score = min(duration_sec / 120.0, 1.0)        # 2 min = full score
        scroll_score = scroll_depth / 100.0
        nav_score = min(page_nav / 5.0, 1.0)              # 5+ pages = full score
        kbd_score = min(keyboard / 10.0, 1.0)             # 10+ keyboard events

        # Weighted average
        score = (
            ev_score   * 0.20 +
            dur_score  * 0.30 +
            scroll_score * 0.20 +
            nav_score  * 0.15 +
            kbd_score  * 0.15
        )
        return min(max(score, 0.0), 1.0)

    @staticmethod
    def _assert_access(session, user: User) -> None:
        if user.role == "agent" and session.created_by_id != user.id:
            from app.core.exceptions import AuthorizationError
            raise AuthorizationError("You do not have access to this session.")
