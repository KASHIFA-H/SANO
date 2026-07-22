"""
Intent Prediction Schemas — Pydantic v2
Request / response models for intent prediction endpoints.
"""

from datetime import datetime
from typing import Optional

from pydantic import BaseModel, Field


class PredictIntentRequest(BaseModel):
    """
    Optionally override the confidence threshold for this prediction.
    If omitted, uses the system-wide CONFIDENCE_THRESHOLD from config.
    """
    confidence_threshold: Optional[float] = Field(
        None, ge=0.0, le=1.0,
        description="Override threshold (0.0 – 1.0). Uses system default if omitted."
    )


class IntentResponse(BaseModel):
    """Stored intent prediction result for a session."""
    id: str
    session_id: str
    predicted_intent: str
    intent_category: Optional[str]
    confidence_score: float
    threshold_met: bool
    model_name: Optional[str]
    model_version: Optional[str]
    triggered_at: datetime
    created_at: datetime
    updated_at: datetime

    @classmethod
    def from_orm(cls, intent) -> "IntentResponse":
        return cls(
            id=str(intent.id),
            session_id=str(intent.session_id),
            predicted_intent=intent.predicted_intent,
            intent_category=intent.intent_category,
            confidence_score=float(intent.confidence_score),
            threshold_met=intent.threshold_met,
            model_name=intent.model_name,
            model_version=intent.model_version,
            triggered_at=intent.triggered_at,
            created_at=intent.created_at,
            updated_at=intent.updated_at,
        )


class FrictionLevel(BaseModel):
    """Friction assessment derived from session context signals."""
    level: str          # low | medium | high
    score: float        # 0.0 – 1.0
    signals: list[str]  # human-readable list of detected signals


class ShadowAgentResponse(BaseModel):
    """
    Full shadow agent prediction result for a session.
    Combines intent + friction into one payload.
    """
    session_id: str
    intent: IntentResponse
    friction: FrictionLevel
    zero_query_eligible: bool   # True when threshold_met AND friction is non-trivial
    predicted_at: datetime
