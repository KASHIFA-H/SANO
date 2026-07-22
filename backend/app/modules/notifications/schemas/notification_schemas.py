"""
Notification Schemas — Pydantic v2
"""

import uuid
from datetime import datetime
from typing import Optional

from pydantic import BaseModel, Field


class NotificationResponse(BaseModel):
    id: str
    recipient_id: str
    notification_type: str
    title: str
    body: str
    session_id: Optional[str]
    reference_id: Optional[str]
    is_read: bool
    read_at: Optional[datetime]
    is_delivered: bool
    created_at: datetime

    @classmethod
    def from_orm(cls, n) -> "NotificationResponse":
        return cls(
            id=str(n.id),
            recipient_id=str(n.recipient_id),
            notification_type=n.notification_type,
            title=n.title,
            body=n.body,
            session_id=str(n.session_id) if n.session_id else None,
            reference_id=n.reference_id,
            is_read=n.is_read,
            read_at=n.read_at,
            is_delivered=n.is_delivered,
            created_at=n.created_at,
        )


class NotificationListResponse(BaseModel):
    items: list[NotificationResponse]
    total: int
    unread_count: int
    page: int
    page_size: int
    total_pages: int


class CreateNotificationRequest(BaseModel):
    """Internal use — create a notification for a user."""
    recipient_id: uuid.UUID
    notification_type: str
    title: str = Field(..., min_length=1, max_length=200)
    body: str = Field(..., min_length=1)
    session_id: Optional[uuid.UUID] = None
    reference_id: Optional[str] = Field(None, max_length=200)


class BulkReadRequest(BaseModel):
    """Mark multiple notifications as read at once."""
    notification_ids: list[str] = Field(..., min_length=1, max_length=100)


class UnreadCountResponse(BaseModel):
    unread_count: int
