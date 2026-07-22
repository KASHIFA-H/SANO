"""
Context Processing Router
Endpoints under /api/v1/context/

All authenticated staff:
  POST  /sessions/{session_id}/process  → compute/refresh context from events
  GET   /sessions/{session_id}          → retrieve existing context
"""

import uuid

from fastapi import APIRouter, Depends, Request, status
from sqlalchemy.ext.asyncio import AsyncSession

from app.core.dependencies import get_db, require_any_staff
from app.modules.monitoring.schemas.context_schemas import SessionContextResponse
from app.modules.monitoring.services.context_service import ContextService
from app.schemas.response import SANOResponse

router = APIRouter()


@router.post(
    "/sessions/{session_id}/process",
    response_model=SANOResponse[SessionContextResponse],
    status_code=status.HTTP_200_OK,
    summary="Process behavior events into session context",
    tags=["Context Processing"],
)
async def process_context(
    session_id: uuid.UUID,
    request: Request,
    current_user=Depends(require_any_staff),
    db: AsyncSession = Depends(get_db),
):
    svc = ContextService(db)
    ctx = await svc.process_context(session_id, current_user)
    return SANOResponse.ok(
        data=ctx,
        message="Session context processed.",
        request_id=getattr(request.state, "request_id", None),
    )


@router.get(
    "/sessions/{session_id}",
    response_model=SANOResponse[SessionContextResponse],
    summary="Get existing session context",
    tags=["Context Processing"],
)
async def get_context(
    session_id: uuid.UUID,
    request: Request,
    current_user=Depends(require_any_staff),
    db: AsyncSession = Depends(get_db),
):
    svc = ContextService(db)
    ctx = await svc.get_context(session_id, current_user)
    return SANOResponse.ok(
        data=ctx,
        message="Session context retrieved.",
        request_id=getattr(request.state, "request_id", None),
    )
