"""
Notification Repository
DB queries for notifications. No business logic.
"""

import math
import uuid
from datetime import datetime, timezone
from typing import Optional

from sqlalchemy import func, select, update
from sqlalchemy.ext.asyncio import AsyncSession

from app.modules.notifications.models.notification import Notification


class NotificationRepository:
    def __init__(self, db: AsyncSession) -> None:
        self._db = db

    async def create(self, notification: Notification) -> Notification:
        self._db.add(notification)
        await self._db.flush()
        return notification

    async def get_by_id(self, notif_id: uuid.UUID) -> Optional[Notification]:
        result = await self._db.execute(
            select(Notification).where(Notification.id == notif_id)
        )
        return result.scalar_one_or_none()

    async def list_for_user(
        self,
        recipient_id: uuid.UUID,
        unread_only: bool = False,
        page: int = 1,
        page_size: int = 20,
    ) -> tuple[list[Notification], int, int]:
        """Returns (items, total, unread_count)."""
        q = select(Notification).where(Notification.recipient_id == recipient_id)
        cq = select(func.count()).select_from(Notification).where(
            Notification.recipient_id == recipient_id
        )
        uq = select(func.count()).select_from(Notification).where(
            Notification.recipient_id == recipient_id,
            Notification.is_read == False,  # noqa: E712
        )

        if unread_only:
            q = q.where(Notification.is_read == False)   # noqa: E712
            cq = cq.where(Notification.is_read == False) # noqa: E712

        offset = (page - 1) * page_size
        q = q.order_by(Notification.created_at.desc()).offset(offset).limit(page_size)

        total = (await self._db.execute(cq)).scalar_one()
        unread = (await self._db.execute(uq)).scalar_one()
        rows = list((await self._db.execute(q)).scalars().all())
        return rows, total, unread

    async def mark_read(self, notif_id: uuid.UUID, recipient_id: uuid.UUID) -> Optional[Notification]:
        notif = await self.get_by_id(notif_id)
        if notif and notif.recipient_id == recipient_id:
            notif.is_read = True
            notif.read_at = datetime.now(timezone.utc)
            self._db.add(notif)
            return notif
        return None

    async def mark_all_read(self, recipient_id: uuid.UUID) -> int:
        result = await self._db.execute(
            update(Notification)
            .where(
                Notification.recipient_id == recipient_id,
                Notification.is_read == False,  # noqa: E712
            )
            .values(is_read=True, read_at=datetime.now(timezone.utc))
        )
        return result.rowcount

    async def delete(self, notif_id: uuid.UUID, recipient_id: uuid.UUID) -> bool:
        notif = await self.get_by_id(notif_id)
        if notif and notif.recipient_id == recipient_id:
            await self._db.delete(notif)
            return True
        return False

    async def count_unread(self, recipient_id: uuid.UUID) -> int:
        result = await self._db.execute(
            select(func.count()).select_from(Notification).where(
                Notification.recipient_id == recipient_id,
                Notification.is_read == False,  # noqa: E712
            )
        )
        return result.scalar_one()
