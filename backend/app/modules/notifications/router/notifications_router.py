"""
Notifications Router
Endpoints under /api/v1/notifications/

All authenticated staff (own notifications only):
  GET    /                     → list my notifications
  GET    /unread-count          → get unread count
  POST   /                     → create notification (admin/manager)
  POST   /mark-all-read         → mark all as read
  POST   /bulk-mark-read        → mark selected as read
  PATCH  /{id}/read             → mark single as read
  DELETE /{id}                  → delete a notification
"""

import uuid
from typing import Optional

from fastapi import APIRouter, Depends, Query, Request, status
from sqlalchemy.ext.asyncio import AsyncSession

from app.core.dependencies import get_current_user, get_db, require_manager
from app.modules.notifications.schemas.notification_schemas import (
    BulkReadRequest,
    CreateNotificationRequest,
    NotificationListResponse,
    NotificationResponse,
    UnreadCountResponse,
)
from app.modules.notifications.services.notification_service import NotificationService
from app.schemas.response import SANOResponse

router = APIRouter()


@router.get(
    "/",
    response_model=SANOResponse[NotificationListResponse],
    summary="List my notifications",
    tags=["Notifications"],
)
async def list_notifications(
    request: Request,
    unread_only: bool = Query(False),
    page: int = Query(1, ge=1),
    page_size: int = Query(20, ge=1, le=100),
    current_user=Depends(get_current_user),
    db: AsyncSession = Depends(get_db),
):
    svc = NotificationService(db)
    result = await svc.list_my_notifications(
        current_user, unread_only=unread_only, page=page, page_size=page_size
    )
    return SANOResponse.ok(
        data=result, message="Notifications retrieved.",
        request_id=getattr(request.state, "request_id", None),
    )


@router.get(
    "/unread-count",
    response_model=SANOResponse[UnreadCountResponse],
    summary="Get unread notification count",
    tags=["Notifications"],
)
async def unread_count(
    request: Request,
    current_user=Depends(get_current_user),
    db: AsyncSession = Depends(get_db),
):
    svc = NotificationService(db)
    result = await svc.get_unread_count(current_user)
    return SANOResponse.ok(
        data=result, message="Unread count retrieved.",
        request_id=getattr(request.state, "request_id", None),
    )


@router.post(
    "/",
    response_model=SANOResponse[NotificationResponse],
    status_code=status.HTTP_201_CREATED,
    summary="Create a notification (admin / ops_manager)",
    tags=["Notifications"],
)
async def create_notification(
    body: CreateNotificationRequest,
    request: Request,
    current_user=Depends(require_manager),
    db: AsyncSession = Depends(get_db),
):
    svc = NotificationService(db)
    notif = await svc.create(body)
    return SANOResponse.ok(
        data=notif, message="Notification created.",
        request_id=getattr(request.state, "request_id", None),
    )


@router.post(
    "/mark-all-read",
    response_model=SANOResponse[dict],
    summary="Mark all my notifications as read",
    tags=["Notifications"],
)
async def mark_all_read(
    request: Request,
    current_user=Depends(get_current_user),
    db: AsyncSession = Depends(get_db),
):
    svc = NotificationService(db)
    result = await svc.mark_all_read(current_user)
    return SANOResponse.ok(
        data=result, message="All notifications marked as read.",
        request_id=getattr(request.state, "request_id", None),
    )


@router.post(
    "/bulk-mark-read",
    response_model=SANOResponse[dict],
    summary="Mark selected notifications as read",
    tags=["Notifications"],
)
async def bulk_mark_read(
    body: BulkReadRequest,
    request: Request,
    current_user=Depends(get_current_user),
    db: AsyncSession = Depends(get_db),
):
    svc = NotificationService(db)
    result = await svc.bulk_mark_read(body, current_user)
    return SANOResponse.ok(
        data=result, message="Notifications marked as read.",
        request_id=getattr(request.state, "request_id", None),
    )


@router.patch(
    "/{notif_id}/read",
    response_model=SANOResponse[NotificationResponse],
    summary="Mark a single notification as read",
    tags=["Notifications"],
)
async def mark_read(
    notif_id: uuid.UUID,
    request: Request,
    current_user=Depends(get_current_user),
    db: AsyncSession = Depends(get_db),
):
    svc = NotificationService(db)
    notif = await svc.mark_read(notif_id, current_user)
    return SANOResponse.ok(
        data=notif, message="Notification marked as read.",
        request_id=getattr(request.state, "request_id", None),
    )


@router.delete(
    "/{notif_id}",
    response_model=SANOResponse[dict],
    summary="Delete a notification",
    tags=["Notifications"],
)
async def delete_notification(
    notif_id: uuid.UUID,
    request: Request,
    current_user=Depends(get_current_user),
    db: AsyncSession = Depends(get_db),
):
    svc = NotificationService(db)
    result = await svc.delete(notif_id, current_user)
    return SANOResponse.ok(
        data=result, message="Notification deleted.",
        request_id=getattr(request.state, "request_id", None),
    )
