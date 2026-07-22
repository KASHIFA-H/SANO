"""
Analytics & Admin Router
Endpoints under /api/v1/analytics/

Health (public):
  GET /health                      → system health check

Admin / ops_manager:
  GET /summary                     → full analytics dashboard metrics

Admin only:
  GET /audit-logs                  → list audit log entries (filterable)
  POST /audit-logs                 → write a manual audit log entry
"""

import uuid
from datetime import datetime
from typing import Optional

from fastapi import APIRouter, Depends, Query, Request, status
from sqlalchemy.ext.asyncio import AsyncSession

from app.core.dependencies import get_db, require_admin, require_manager, get_current_user
from app.modules.analytics.schemas.analytics_schemas import (
    AnalyticsSummaryResponse,
    AuditLogListResponse,
    AuditLogResponse,
    HealthResponse,
    WriteAuditLogRequest,
)
from app.modules.analytics.services.analytics_service import AnalyticsService
from app.schemas.response import SANOResponse

router = APIRouter()


# -------------------------------------------------------
# Health check (no auth required)
# -------------------------------------------------------

@router.get(
    "/health",
    response_model=SANOResponse[HealthResponse],
    summary="Detailed system health check",
    tags=["Admin Analytics"],
)
async def health_check(
    request: Request,
    db: AsyncSession = Depends(get_db),
):
    svc = AnalyticsService(db)
    result = await svc.health()
    return SANOResponse.ok(
        data=result, message="Health check complete.",
        request_id=getattr(request.state, "request_id", None),
    )


# -------------------------------------------------------
# Analytics summary (admin + ops_manager)
# -------------------------------------------------------

@router.get(
    "/summary",
    response_model=SANOResponse[AnalyticsSummaryResponse],
    summary="Full analytics summary (admin / ops_manager)",
    tags=["Admin Analytics"],
)
async def analytics_summary(
    request: Request,
    current_user=Depends(require_manager),
    db: AsyncSession = Depends(get_db),
):
    svc = AnalyticsService(db)
    result = await svc.get_summary()
    return SANOResponse.ok(
        data=result, message="Analytics summary retrieved.",
        request_id=getattr(request.state, "request_id", None),
    )


# -------------------------------------------------------
# Audit logs (admin only)
# -------------------------------------------------------

@router.get(
    "/audit-logs",
    response_model=SANOResponse[AuditLogListResponse],
    summary="List audit log entries (admin only)",
    tags=["Admin Analytics"],
)
async def list_audit_logs(
    request: Request,
    event_type: Optional[str] = Query(None),
    actor: Optional[str] = Query(None),
    session_id: Optional[uuid.UUID] = Query(None),
    user_id: Optional[uuid.UUID] = Query(None),
    from_dt: Optional[datetime] = Query(None, alias="from"),
    to_dt: Optional[datetime] = Query(None, alias="to"),
    page: int = Query(1, ge=1),
    page_size: int = Query(50, ge=1, le=200),
    current_user=Depends(require_admin),
    db: AsyncSession = Depends(get_db),
):
    svc = AnalyticsService(db)
    result = await svc.list_audit_logs(
        event_type=event_type,
        actor=actor,
        session_id=session_id,
        user_id=user_id,
        from_dt=from_dt,
        to_dt=to_dt,
        page=page,
        page_size=page_size,
    )
    return SANOResponse.ok(
        data=result, message="Audit logs retrieved.",
        request_id=getattr(request.state, "request_id", None),
    )


@router.post(
    "/audit-logs",
    response_model=SANOResponse[AuditLogResponse],
    status_code=status.HTTP_201_CREATED,
    summary="Write a manual audit log entry (admin only)",
    tags=["Admin Analytics"],
)
async def write_audit_log(
    body: WriteAuditLogRequest,
    request: Request,
    current_user=Depends(require_admin),
    db: AsyncSession = Depends(get_db),
):
    svc = AnalyticsService(db)
    result = await svc.write_audit_log(body, current_user.id)
    return SANOResponse.ok(
        data=result, message="Audit log entry created.",
        request_id=getattr(request.state, "request_id", None),
    )
