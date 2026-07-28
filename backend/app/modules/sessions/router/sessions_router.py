"""
Sessions Router
Endpoints under /api/v1/sessions/

All authenticated staff (admin, ops_manager, agent):
  POST   /                        → start new session
  GET    /                        → list sessions (agents see own only)
  GET    /{session_id}            → get session detail
  PATCH  /{session_id}            → update session metadata / status
  POST   /{session_id}/close      → close / resolve a session
  POST   /{session_id}/messages   → add a message to the conversation
  GET    /{session_id}/messages   → list messages in a session
"""

import uuid
from typing import Optional

from fastapi import APIRouter, Depends, Query, Request, status
from sqlalchemy.ext.asyncio import AsyncSession

from app.core.dependencies import get_current_user, get_db, require_any_staff
from app.modules.sessions.schemas.session_schemas import (
    AddMessageRequest,
    MessageResponse,
    SessionListResponse,
    SessionResponse,
    StartSessionRequest,
    UpdateSessionRequest,
)
from app.modules.sessions.services.session_service import SessionService
from app.schemas.response import SANOResponse

router = APIRouter()


# -------------------------------------------------------
# POST / — start session
# -------------------------------------------------------

@router.post(
    "/",
    response_model=SANOResponse[SessionResponse],
    status_code=status.HTTP_201_CREATED,
    summary="Start a new support session",
    tags=["Sessions"],
)
async def start_session(
    body: StartSessionRequest,
    request: Request,
    current_user=Depends(require_any_staff),
    db: AsyncSession = Depends(get_db),
):
    svc = SessionService(db)
    session = await svc.start_session(body, current_user)
    return SANOResponse.ok(
        data=session,
        message="Session started.",
        request_id=getattr(request.state, "request_id", None),
    )


# -------------------------------------------------------
# GET / — list sessions
# -------------------------------------------------------

@router.get(
    "/",
    response_model=SANOResponse[SessionListResponse],
    summary="List sessions (agents see own only)",
    tags=["Sessions"],
)
async def list_sessions(
    request: Request,
    status_filter: Optional[str] = Query(None, alias="status"),
    channel: Optional[str] = Query(None),
    page: int = Query(1, ge=1),
    page_size: int = Query(20, ge=1, le=100),
    current_user=Depends(require_any_staff),
    db: AsyncSession = Depends(get_db),
):
    svc = SessionService(db)
    result = await svc.list_sessions(
        current_user=current_user,
        status=status_filter,
        channel=channel,
        page=page,
        page_size=page_size,
    )
    return SANOResponse.ok(
        data=result,
        message="Sessions retrieved.",
        request_id=getattr(request.state, "request_id", None),
    )


# -------------------------------------------------------
# GET /{session_id} — get one session
# -------------------------------------------------------

@router.get(
    "/{session_id}",
    response_model=SANOResponse[SessionResponse],
    summary="Get session by ID",
    tags=["Sessions"],
)
async def get_session(
    session_id: uuid.UUID,
    request: Request,
    current_user=Depends(require_any_staff),
    db: AsyncSession = Depends(get_db),
):
    svc = SessionService(db)
    session = await svc.get_session(session_id, current_user)
    return SANOResponse.ok(
        data=session,
        message="Session retrieved.",
        request_id=getattr(request.state, "request_id", None),
    )


# -------------------------------------------------------
# PATCH /{session_id} — update session
# -------------------------------------------------------

@router.patch(
    "/{session_id}",
    response_model=SANOResponse[SessionResponse],
    summary="Update session metadata or status",
    tags=["Sessions"],
)
async def update_session(
    session_id: uuid.UUID,
    body: UpdateSessionRequest,
    request: Request,
    current_user=Depends(require_any_staff),
    db: AsyncSession = Depends(get_db),
):
    svc = SessionService(db)
    session = await svc.update_session(session_id, body, current_user)
    return SANOResponse.ok(
        data=session,
        message="Session updated.",
        request_id=getattr(request.state, "request_id", None),
    )


# -------------------------------------------------------
# DELETE /{session_id} — delete session
# -------------------------------------------------------

@router.delete(
    "/{session_id}",
    response_model=SANOResponse[dict],
    summary="Delete a session",
    tags=["Sessions"],
)
async def delete_session(
    session_id: uuid.UUID,
    request: Request,
    current_user=Depends(require_any_staff),
    db: AsyncSession = Depends(get_db),
):
    svc = SessionService(db)
    # Just call a delete method (we will implement it next)
    await svc.delete_session(session_id, current_user)
    return SANOResponse.ok(
        data={"deleted": True},
        message="Session deleted.",
        request_id=getattr(request.state, "request_id", None),
    )


# -------------------------------------------------------
# POST /{session_id}/close — close session
# -------------------------------------------------------

@router.post(
    "/{session_id}/close",
    response_model=SANOResponse[SessionResponse],
    summary="Close / resolve a session",
    tags=["Sessions"],
)
async def close_session(
    session_id: uuid.UUID,
    request: Request,
    current_user=Depends(require_any_staff),
    db: AsyncSession = Depends(get_db),
):
    svc = SessionService(db)
    session = await svc.close_session(session_id, current_user)
    return SANOResponse.ok(
        data=session,
        message="Session closed.",
        request_id=getattr(request.state, "request_id", None),
    )


# -------------------------------------------------------
# POST /{session_id}/messages — add message
# -------------------------------------------------------

@router.post(
    "/{session_id}/messages",
    response_model=SANOResponse[MessageResponse],
    status_code=status.HTTP_201_CREATED,
    summary="Add a message to a session",
    tags=["Sessions"],
)
async def add_message(
    session_id: uuid.UUID,
    body: AddMessageRequest,
    request: Request,
    current_user=Depends(require_any_staff),
    db: AsyncSession = Depends(get_db),
):
    svc = SessionService(db)
    message = await svc.add_message(session_id, body, current_user)
    return SANOResponse.ok(
        data=message,
        message="Message added.",
        request_id=getattr(request.state, "request_id", None),
    )


# -------------------------------------------------------
# GET /{session_id}/messages — list messages
# -------------------------------------------------------

@router.get(
    "/{session_id}/messages",
    response_model=SANOResponse[dict],
    summary="List messages in a session",
    tags=["Sessions"],
)
async def list_messages(
    session_id: uuid.UUID,
    request: Request,
    page: int = Query(1, ge=1),
    page_size: int = Query(50, ge=1, le=200),
    current_user=Depends(require_any_staff),
    db: AsyncSession = Depends(get_db),
):
    svc = SessionService(db)
    result = await svc.list_messages(session_id, current_user, page, page_size)
    return SANOResponse.ok(
        data=result,
        message="Messages retrieved.",
        request_id=getattr(request.state, "request_id", None),
    )
