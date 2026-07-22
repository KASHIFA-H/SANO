"""
Notification Service
Creates, lists, marks read, and deletes notifications.
WebSocket push is stubbed — when WS is added, call _push_ws() from create().
"""

import math
import uuid
from datetime import datetime, timezone
from typing import Optional

from sqlalchemy.ext.asyncio import AsyncSession

from app.core.exceptions import NotFoundError
from app.core.logger import get_logger
from app.modules.notifications.models.notification import Notification
from app.modules.notifications.repositories.notification_repository import NotificationRepository
from app.modules.notifications.schemas.notification_schemas import (
    BulkReadRequest,
    CreateNotificationRequest,
    NotificationListResponse,
    NotificationResponse,
    UnreadCountResponse,
)
from app.modules.users.models.user import User

logger = get_logger(__name__)


class NotificationService:
    def __init__(self, db: AsyncSession) -> None:
        self._repo = NotificationRepository(db)

    # -------------------------------------------------------
    # Create
    # -------------------------------------------------------

    async def create(self, data: CreateNotificationRequest) -> NotificationResponse:
        notif = Notification(
            recipient_id=data.recipient_id,
            notification_type=data.notification_type,
            title=data.title,
            body=data.body,
            session_id=data.session_id,
            reference_id=data.reference_id,
            is_read=False,
            is_delivered=False,
        )
        created = await self._repo.create(notif)
        logger.info(
            f"Notification created: type={data.notification_type} "
            f"recipient={data.recipient_id}"
        )
        # --- WebSocket stub ---
        # When WS is implemented: await self._push_ws(created)
        return NotificationResponse.from_orm(created)

    # -------------------------------------------------------
    # Helpers used by other services (e.g. resolution, session)
    # -------------------------------------------------------

    async def notify_zero_query_resolution(
        self,
        recipient_id: uuid.UUID,
        session_id: uuid.UUID,
        resolution_id: str,
    ) -> None:
        """Convenience wrapper called after a resolution is generated."""
        await self.create(CreateNotificationRequest(
            recipient_id=recipient_id,
            notification_type="zero_query_resolution",
            title="Proactive Resolution Available",
            body="A zero-query resolution has been generated for a session.",
            session_id=session_id,
            reference_id=resolution_id,
        ))

    async def notify_session_escalated(
        self,
        recipient_id: uuid.UUID,
        session_id: uuid.UUID,
    ) -> None:
        await self.create(CreateNotificationRequest(
            recipient_id=recipient_id,
            notification_type="session_escalated",
            title="Session Escalated",
            body="A session has been escalated and requires your attention.",
            session_id=session_id,
        ))

    # -------------------------------------------------------
    # List
    # -------------------------------------------------------

    async def list_my_notifications(
        self,
        current_user: User,
        unread_only: bool = False,
        page: int = 1,
        page_size: int = 20,
    ) -> NotificationListResponse:
        items, total, unread = await self._repo.list_for_user(
            recipient_id=current_user.id,
            unread_only=unread_only,
            page=page,
            page_size=page_size,
        )
        return NotificationListResponse(
            items=[NotificationResponse.from_orm(n) for n in items],
            total=total,
            unread_count=unread,
            page=page,
            page_size=page_size,
            total_pages=math.ceil(total / page_size) if page_size else 0,
        )

    async def get_unread_count(self, current_user: User) -> UnreadCountResponse:
        count = await self._repo.count_unread(current_user.id)
        return UnreadCountResponse(unread_count=count)

    # -------------------------------------------------------
    # Mark read
    # -------------------------------------------------------

    async def mark_read(
        self, notif_id: uuid.UUID, current_user: User
    ) -> NotificationResponse:
        notif = await self._repo.mark_read(notif_id, current_user.id)
        if not notif:
            raise NotFoundError("Notification not found or does not belong to you.")
        return NotificationResponse.from_orm(notif)

    async def mark_all_read(self, current_user: User) -> dict:
        count = await self._repo.mark_all_read(current_user.id)
        return {"marked_read": count}

    async def bulk_mark_read(
        self, data: BulkReadRequest, current_user: User
    ) -> dict:
        marked = 0
        for id_str in data.notification_ids:
            try:
                nid = uuid.UUID(id_str)
                result = await self._repo.mark_read(nid, current_user.id)
                if result:
                    marked += 1
            except (ValueError, Exception):
                continue
        return {"marked_read": marked}

    # -------------------------------------------------------
    # Delete
    # -------------------------------------------------------

    async def delete(
        self, notif_id: uuid.UUID, current_user: User
    ) -> dict:
        deleted = await self._repo.delete(notif_id, current_user.id)
        if not deleted:
            raise NotFoundError("Notification not found or does not belong to you.")
        return {"deleted": str(notif_id)}
