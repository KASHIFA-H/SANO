"""
Behavior Event Repository
DB queries for behavior events. No business logic.
"""

import uuid
from typing import Optional

from sqlalchemy import func, select
from sqlalchemy.ext.asyncio import AsyncSession

from app.modules.monitoring.models.behavior_event import BehaviorEvent


class BehaviorRepository:
    def __init__(self, db: AsyncSession) -> None:
        self._db = db

    async def create_many(self, events: list[BehaviorEvent]) -> list[BehaviorEvent]:
        """Bulk insert behavior events."""
        for e in events:
            self._db.add(e)
        await self._db.flush()
        return events

    async def list_by_session(
        self,
        session_id: uuid.UUID,
        event_type: Optional[str] = None,
        page: int = 1,
        page_size: int = 50,
    ) -> tuple[list[BehaviorEvent], int]:
        q = select(BehaviorEvent).where(BehaviorEvent.session_id == session_id)
        count_q = select(func.count()).select_from(BehaviorEvent).where(
            BehaviorEvent.session_id == session_id
        )
        if event_type:
            q = q.where(BehaviorEvent.event_type == event_type)
            count_q = count_q.where(BehaviorEvent.event_type == event_type)

        offset = (page - 1) * page_size
        q = q.order_by(BehaviorEvent.client_timestamp.asc()).offset(offset).limit(page_size)

        total = (await self._db.execute(count_q)).scalar_one()
        rows = list((await self._db.execute(q)).scalars().all())
        return rows, total

    async def count_by_session(self, session_id: uuid.UUID) -> int:
        result = await self._db.execute(
            select(func.count()).select_from(BehaviorEvent).where(
                BehaviorEvent.session_id == session_id
            )
        )
        return result.scalar_one()
