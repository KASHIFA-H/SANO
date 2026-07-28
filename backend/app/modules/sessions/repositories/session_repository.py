"""
Session Repository
DB queries for sessions and messages. No business logic.
"""

import math
import uuid
from datetime import datetime
from typing import Optional

from sqlalchemy import func, select
from sqlalchemy.ext.asyncio import AsyncSession

from app.modules.sessions.models.message import Message
from app.modules.sessions.models.session import Session


class SessionRepository:
    def __init__(self, db: AsyncSession) -> None:
        self._db = db

    # -------------------------------------------------------
    # Session reads
    # -------------------------------------------------------

    async def get_by_id(self, session_id: uuid.UUID) -> Optional[Session]:
        result = await self._db.execute(
            select(Session).where(Session.id == session_id)
        )
        return result.scalar_one_or_none()

    async def list_sessions(
        self,
        created_by_id: Optional[uuid.UUID] = None,
        status: Optional[str] = None,
        channel: Optional[str] = None,
        page: int = 1,
        page_size: int = 20,
    ) -> tuple[list[Session], int]:
        query = select(Session)
        count_q = select(func.count()).select_from(Session)

        if created_by_id:
            query = query.where(Session.created_by_id == created_by_id)
            count_q = count_q.where(Session.created_by_id == created_by_id)
        if status:
            query = query.where(Session.status == status)
            count_q = count_q.where(Session.status == status)
        if channel:
            query = query.where(Session.channel == channel)
            count_q = count_q.where(Session.channel == channel)

        offset = (page - 1) * page_size
        query = query.order_by(Session.start_time.desc()).offset(offset).limit(page_size)

        total = (await self._db.execute(count_q)).scalar_one()
        rows = list((await self._db.execute(query)).scalars().all())
        return rows, total

    # -------------------------------------------------------
    # Session writes
    # -------------------------------------------------------

    async def create(self, session: Session) -> Session:
        self._db.add(session)
        await self._db.flush()
        return session

    async def update_fields(self, session: Session, **fields) -> Session:
        for k, v in fields.items():
            setattr(session, k, v)
        self._db.add(session)
        return session

    async def delete(self, session: Session) -> None:
        await self._db.delete(session)
        await self._db.flush()

    # -------------------------------------------------------
    # Messages
    # -------------------------------------------------------

    async def add_message(self, message: Message) -> Message:
        self._db.add(message)
        await self._db.flush()
        return message

    async def list_messages(
        self, session_id: uuid.UUID, page: int = 1, page_size: int = 50
    ) -> tuple[list[Message], int]:
        q = select(Message).where(Message.session_id == session_id)
        count_q = select(func.count()).select_from(Message).where(
            Message.session_id == session_id
        )
        offset = (page - 1) * page_size
        q = q.order_by(Message.sent_at.asc()).offset(offset).limit(page_size)

        total = (await self._db.execute(count_q)).scalar_one()
        rows = list((await self._db.execute(q)).scalars().all())
        return rows, total
