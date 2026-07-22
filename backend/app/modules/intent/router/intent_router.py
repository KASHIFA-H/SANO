"""
Shadow Agent / Intent Router
Endpoints under /api/v1/intent/

All authenticated staff:
  POST  /sessions/{session_id}/predict  → run prediction, store result
  GET   /sessions/{session_id}          → retrieve last stored prediction
"""

import uuid

from fastapi import APIRouter, Depends, Request, status
from sqlalchemy.ext.asyncio import AsyncSession

from app.core.dependencies import get_db, require_any_staff
from app.modules.intent.schemas.intent_schemas import (
    IntentResponse,
    PredictIntentRequest,
    ShadowAgentResponse,
)
from app.modules.intent.services.shadow_agent_service import ShadowAgentService
from app.schemas.response import SANOResponse

router = APIRouter()


@router.post(
    "/sessions/{session_id}/predict",
    response_model=SANOResponse[ShadowAgentResponse],
    status_code=status.HTTP_200_OK,
    summary="Run shadow agent prediction for a session",
    description=(
        "Analyzes the SessionContext and predicts intent + friction level. "
        "Requires context to be processed first via POST /context/sessions/{id}/process."
    ),
    tags=["Shadow Agent"],
)
async def predict_intent(
    session_id: uuid.UUID,
    body: PredictIntentRequest,
    request: Request,
    current_user=Depends(require_any_staff),
    db: AsyncSession = Depends(get_db),
):
    svc = ShadowAgentService(db)
    result = await svc.predict(
        session_id=session_id,
        current_user=current_user,
        confidence_threshold=body.confidence_threshold,
    )
    return SANOResponse.ok(
        data=result,
        message="Intent predicted.",
        request_id=getattr(request.state, "request_id", None),
    )


@router.get(
    "/sessions/{session_id}",
    response_model=SANOResponse[IntentResponse],
    summary="Get last stored intent prediction",
    tags=["Shadow Agent"],
)
async def get_intent(
    session_id: uuid.UUID,
    request: Request,
    current_user=Depends(require_any_staff),
    db: AsyncSession = Depends(get_db),
):
    svc = ShadowAgentService(db)
    intent = await svc.get_prediction(session_id, current_user)
    return SANOResponse.ok(
        data=intent,
        message="Intent retrieved.",
        request_id=getattr(request.state, "request_id", None),
    )
