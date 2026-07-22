"""
Monitoring Router
Endpoints under /api/v1/monitoring/

All authenticated staff:
  POST   /sessions/{session_id}/events       → ingest single event
  POST   /sessions/{session_id}/events/bulk  → bulk ingest (up to 100)
  GET    /sessions/{session_id}/events       → list events for a session
"""

import uuid
from typing import Optional

from fastapi import APIRouter, Depends, Query, Request, status
from sqlalchemy.ext.asyncio import AsyncSession

from app.core.dependencies import get_db, require_any_staff
from app.modules.monitoring.schemas.behavior_schemas import (
    BehaviorEventListResponse,
    BehaviorEventRequest,
    BehaviorEventResponse,
    BulkBehaviorEventRequest,
    BulkIngestResponse,
)
from app.modules.monitoring.services.behavior_service import BehaviorService
from app.schemas.response import SANOResponse

router = APIRouter()


# -------------------------------------------------------
# POST /sessions/{session_id}/events — single event
# -------------------------------------------------------

@router.post(
    "/sessions/{session_id}/events",
    response_model=SANOResponse[BehaviorEventResponse],
    status_code=status.HTTP_201_CREATED,
    summary="Ingest a single behavior event for a session",
    tags=["Monitoring"],
)
async def ingest_event(
    session_id: uuid.UUID,
    body: BehaviorEventRequest,
    request: Request,
    current_user=Depends(require_any_staff),
    db: AsyncSession = Depends(get_db),
):
    svc = BehaviorService(db)
    event = await svc.ingest_event(session_id, body, current_user)
    return SANOResponse.ok(
        data=event,
        message="Event ingested.",
        request_id=getattr(request.state, "request_id", None),
    )


# -------------------------------------------------------
# POST /sessions/{session_id}/events/bulk — batch ingest
# -------------------------------------------------------

@router.post(
    "/sessions/{session_id}/events/bulk",
    response_model=SANOResponse[BulkIngestResponse],
    status_code=status.HTTP_201_CREATED,
    summary="Bulk ingest behavior events (up to 100 per request)",
    tags=["Monitoring"],
)
async def ingest_bulk_events(
    session_id: uuid.UUID,
    body: BulkBehaviorEventRequest,
    request: Request,
    current_user=Depends(require_any_staff),
    db: AsyncSession = Depends(get_db),
):
    svc = BehaviorService(db)
    result = await svc.ingest_bulk(session_id, body.events, current_user)
    return SANOResponse.ok(
        data=result,
        message=f"{result.ingested} event(s) ingested.",
        request_id=getattr(request.state, "request_id", None),
    )


# -------------------------------------------------------
# GET /sessions/{session_id}/events — list events
# -------------------------------------------------------

@router.get(
    "/sessions/{session_id}/events",
    response_model=SANOResponse[BehaviorEventListResponse],
    summary="List behavior events for a session",
    tags=["Monitoring"],
)
async def list_events(
    session_id: uuid.UUID,
    request: Request,
    event_type: Optional[str] = Query(None, description="Filter by event_type"),
    page: int = Query(1, ge=1),
    page_size: int = Query(50, ge=1, le=200),
    current_user=Depends(require_any_staff),
    db: AsyncSession = Depends(get_db),
):
    svc = BehaviorService(db)
    result = await svc.list_events(
        session_id, current_user, event_type=event_type, page=page, page_size=page_size
    )
    return SANOResponse.ok(
        data=result,
        message="Events retrieved.",
        request_id=getattr(request.state, "request_id", None),
    )
