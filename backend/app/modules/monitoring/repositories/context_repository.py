"""
Context Repository
DB queries for SessionContext. No business logic.
"""

import uuid
from typing import Optional

from sqlalchemy import select
from sqlalchemy.ext.asyncio import AsyncSession

from app.modules.monitoring.models.session_context import SessionContext


class ContextRepository:
    def __init__(self, db: AsyncSession) -> None:
        self._db = db

    async def get_by_session(self, session_id: uuid.UUID) -> Optional[SessionContext]:
        result = await self._db.execute(
            select(SessionContext).where(SessionContext.session_id == session_id)
        )
        return result.scalar_one_or_none()

    async def upsert(self, ctx: SessionContext) -> SessionContext:
        """Insert or replace the context for a session."""
        self._db.add(ctx)
        await self._db.flush()
        return ctx

    async def delete_by_session(self, session_id: uuid.UUID) -> None:
        existing = await self.get_by_session(session_id)
        if existing:
            await self._db.delete(existing)
