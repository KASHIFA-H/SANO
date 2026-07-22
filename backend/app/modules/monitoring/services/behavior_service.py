"""
Behavior Monitoring Service
Business logic for ingesting and retrieving behavioral events.
"""

import json
import math
import uuid
from typing import Optional

from sqlalchemy.ext.asyncio import AsyncSession

from app.core.exceptions import NotFoundError
from app.core.logger import get_logger
from app.modules.monitoring.models.behavior_event import BehaviorEvent
from app.modules.monitoring.repositories.behavior_repository import BehaviorRepository
from app.modules.monitoring.schemas.behavior_schemas import (
    BehaviorEventListResponse,
    BehaviorEventRequest,
    BehaviorEventResponse,
    BulkIngestResponse,
)
from app.modules.sessions.repositories.session_repository import SessionRepository
from app.modules.users.models.user import User

logger = get_logger(__name__)


class BehaviorService:
    def __init__(self, db: AsyncSession) -> None:
        self._repo = BehaviorRepository(db)
        self._session_repo = SessionRepository(db)

    # -------------------------------------------------------
    # Ingest single event
    # -------------------------------------------------------

    async def ingest_event(
        self,
        session_id: uuid.UUID,
        data: BehaviorEventRequest,
        current_user: User,
    ) -> BehaviorEventResponse:
        await self._assert_session_access(session_id, current_user)

        event = self._build_event(session_id, data)
        created = (await self._repo.create_many([event]))[0]
        logger.debug(f"BehaviorEvent ingested: {created.event_type} session={session_id}")
        return BehaviorEventResponse.from_orm(created)

    # -------------------------------------------------------
    # Bulk ingest (up to 100 events per request)
    # -------------------------------------------------------

    async def ingest_bulk(
        self,
        session_id: uuid.UUID,
        events_data: list[BehaviorEventRequest],
        current_user: User,
    ) -> BulkIngestResponse:
        await self._assert_session_access(session_id, current_user)

        events = [self._build_event(session_id, d) for d in events_data]
        created = await self._repo.create_many(events)
        logger.info(f"Bulk ingested {len(created)} events for session {session_id}")
        return BulkIngestResponse(ingested=len(created), session_id=str(session_id))

    # -------------------------------------------------------
    # List events for a session
    # -------------------------------------------------------

    async def list_events(
        self,
        session_id: uuid.UUID,
        current_user: User,
        event_type: Optional[str] = None,
        page: int = 1,
        page_size: int = 50,
    ) -> BehaviorEventListResponse:
        await self._assert_session_access(session_id, current_user)

        events, total = await self._repo.list_by_session(
            session_id, event_type=event_type, page=page, page_size=page_size
        )
        total_pages = math.ceil(total / page_size) if page_size else 0
        return BehaviorEventListResponse(
            items=[BehaviorEventResponse.from_orm(e) for e in events],
            total=total,
            page=page,
            page_size=page_size,
            total_pages=total_pages,
        )

    # -------------------------------------------------------
    # Private helpers
    # -------------------------------------------------------

    async def _assert_session_access(
        self, session_id: uuid.UUID, user: User
    ) -> None:
        session = await self._session_repo.get_by_id(session_id)
        if not session:
            raise NotFoundError(f"Session {session_id} not found.")
        if user.role == "agent" and session.created_by_id != user.id:
            from app.core.exceptions import AuthorizationError
            raise AuthorizationError("You do not have access to this session.")

    @staticmethod
    def _build_event(
        session_id: uuid.UUID, data: BehaviorEventRequest
    ) -> BehaviorEvent:
        return BehaviorEvent(
            session_id=session_id,
            event_type=data.event_type,
            client_timestamp=data.client_timestamp,
            page_url=data.page_url,
            page_title=data.page_title,
            x_position=data.x_position,
            y_position=data.y_position,
            scroll_depth_px=data.scroll_depth_px,
            scroll_depth_pct=data.scroll_depth_pct,
            metadata_json=json.dumps(data.metadata) if data.metadata else None,
        )
