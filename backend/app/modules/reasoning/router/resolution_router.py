"""
Zero-Query Resolution Router
Endpoints under /api/v1/resolution/

All authenticated staff:
  POST  /sessions/{session_id}/generate        → generate proactive resolution
  GET   /sessions/{session_id}                 → retrieve existing resolution
  POST  /sessions/{session_id}/customer-response → record customer accept/dismiss
"""

import uuid

from fastapi import APIRouter, Depends, Request, status
from sqlalchemy.ext.asyncio import AsyncSession

from app.core.dependencies import get_db, require_any_staff
from app.modules.reasoning.schemas.resolution_schemas import (
    CustomerResponseRequest,
    ResolutionPayload,
    ResolutionStatusResponse,
)
from app.modules.reasoning.services.resolution_service import ResolutionService
from app.schemas.response import SANOResponse

router = APIRouter()


@router.post(
    "/sessions/{session_id}/generate",
    response_model=SANOResponse[ResolutionPayload],
    status_code=status.HTTP_200_OK,
    summary="Generate zero-query resolution for a session",
    description=(
        "Matches predicted intent against the Knowledge Base and builds "
        "a proactive resolution payload. Requires intent prediction to exist. "
        "Idempotent — calling again refreshes the resolution."
    ),
    tags=["Zero-Query Resolution"],
)
async def generate_resolution(
    session_id: uuid.UUID,
    request: Request,
    current_user=Depends(require_any_staff),
    db: AsyncSession = Depends(get_db),
):
    svc = ResolutionService(db)
    result = await svc.generate(session_id, current_user)
    return SANOResponse.ok(
        data=result,
        message="Resolution generated.",
        request_id=getattr(request.state, "request_id", None),
    )


@router.get(
    "/sessions/{session_id}",
    response_model=SANOResponse[ResolutionPayload],
    summary="Get existing resolution for a session",
    tags=["Zero-Query Resolution"],
)
async def get_resolution(
    session_id: uuid.UUID,
    request: Request,
    current_user=Depends(require_any_staff),
    db: AsyncSession = Depends(get_db),
):
    svc = ResolutionService(db)
    result = await svc.get_resolution(session_id, current_user)
    return SANOResponse.ok(
        data=result,
        message="Resolution retrieved.",
        request_id=getattr(request.state, "request_id", None),
    )


@router.post(
    "/sessions/{session_id}/customer-response",
    response_model=SANOResponse[ResolutionStatusResponse],
    status_code=status.HTTP_200_OK,
    summary="Record customer response to a proactive resolution",
    description="Customer accepts, dismisses, or marks the resolution as modified.",
    tags=["Zero-Query Resolution"],
)
async def customer_response(
    session_id: uuid.UUID,
    body: CustomerResponseRequest,
    request: Request,
    current_user=Depends(require_any_staff),
    db: AsyncSession = Depends(get_db),
):
    svc = ResolutionService(db)
    result = await svc.record_customer_response(session_id, body, current_user)
    return SANOResponse.ok(
        data=result,
        message="Customer response recorded.",
        request_id=getattr(request.state, "request_id", None),
    )
