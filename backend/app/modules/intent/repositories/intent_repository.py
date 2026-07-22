"""
Intent Repository
DB queries for Intent records. No business logic.
"""

import uuid
from typing import Optional

from sqlalchemy import select
from sqlalchemy.ext.asyncio import AsyncSession

from app.modules.intent.models.intent import Intent


class IntentRepository:
    def __init__(self, db: AsyncSession) -> None:
        self._db = db

    async def get_by_session(self, session_id: uuid.UUID) -> Optional[Intent]:
        result = await self._db.execute(
            select(Intent).where(Intent.session_id == session_id)
        )
        return result.scalar_one_or_none()

    async def upsert(self, intent: Intent) -> Intent:
        self._db.add(intent)
        await self._db.flush()
        return intent

    async def update_fields(self, intent: Intent, **fields) -> Intent:
        for k, v in fields.items():
            setattr(intent, k, v)
        self._db.add(intent)
        return intent
