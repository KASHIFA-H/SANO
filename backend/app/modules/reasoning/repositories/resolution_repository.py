"""
Resolution Repository
DB queries for Resolution records. No business logic.
"""

import uuid
from typing import Optional

from sqlalchemy import select
from sqlalchemy.ext.asyncio import AsyncSession

from app.modules.reasoning.models.resolution import Resolution


class ResolutionRepository:
    def __init__(self, db: AsyncSession) -> None:
        self._db = db

    async def get_by_session(self, session_id: uuid.UUID) -> Optional[Resolution]:
        result = await self._db.execute(
            select(Resolution).where(Resolution.session_id == session_id)
        )
        return result.scalar_one_or_none()

    async def get_by_id(self, resolution_id: uuid.UUID) -> Optional[Resolution]:
        result = await self._db.execute(
            select(Resolution).where(Resolution.id == resolution_id)
        )
        return result.scalar_one_or_none()

    async def create(self, resolution: Resolution) -> Resolution:
        self._db.add(resolution)
        await self._db.flush()
        return resolution

    async def update_fields(self, resolution: Resolution, **fields) -> Resolution:
        for k, v in fields.items():
            setattr(resolution, k, v)
        self._db.add(resolution)
        return resolution
