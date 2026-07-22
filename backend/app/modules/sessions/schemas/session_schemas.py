"""
Session Schemas — Pydantic v2
Request / response models for session and message endpoints.
"""

import uuid
from datetime import datetime
from typing import Optional

from pydantic import BaseModel, Field, field_validator

VALID_CHANNELS = {"web", "mobile", "chat_widget"}
VALID_STATUSES = {"active", "resolved", "escalated", "timed_out"}
VALID_SENDERS = {"customer", "system", "agent"}


# -------------------------------------------------------
# Session
# -------------------------------------------------------

class StartSessionRequest(BaseModel):
    """Payload to open a new support session."""
    channel: str = Field(..., description="web | mobile | chat_widget")
    customer_id: Optional[uuid.UUID] = Field(None, description="Optional CRM customer UUID")
    device_type: Optional[str] = Field(None, max_length=50)
    browser: Optional[str] = Field(None, max_length=100)
    os: Optional[str] = Field(None, max_length=50)
    city: Optional[str] = Field(None, max_length=100)

    @field_validator("channel")
    @classmethod
    def validate_channel(cls, v: str) -> str:
        if v not in VALID_CHANNELS:
            raise ValueError(f"channel must be one of: {VALID_CHANNELS}")
        return v


class UpdateSessionRequest(BaseModel):
    """Partial update to an existing session (status, client info)."""
    status: Optional[str] = None
    device_type: Optional[str] = Field(None, max_length=50)
    browser: Optional[str] = Field(None, max_length=100)
    os: Optional[str] = Field(None, max_length=50)
    city: Optional[str] = Field(None, max_length=100)

    @field_validator("status")
    @classmethod
    def validate_status(cls, v: Optional[str]) -> Optional[str]:
        if v is not None and v not in VALID_STATUSES:
            raise ValueError(f"status must be one of: {VALID_STATUSES}")
        return v


class SessionResponse(BaseModel):
    """Full session record returned by the API."""
    id: str
    created_by_id: Optional[str]
    customer_id: Optional[str]
    channel: str
    status: str
    start_time: datetime
    end_time: Optional[datetime]
    confidence_score: Optional[float]
    zero_query_triggered: bool
    device_type: Optional[str]
    browser: Optional[str]
    os: Optional[str]
    city: Optional[str]
    created_at: datetime
    updated_at: datetime

    @classmethod
    def from_orm(cls, s) -> "SessionResponse":
        return cls(
            id=str(s.id),
            created_by_id=str(s.created_by_id) if s.created_by_id else None,
            customer_id=str(s.customer_id) if s.customer_id else None,
            channel=s.channel,
            status=s.status,
            start_time=s.start_time,
            end_time=s.end_time,
            confidence_score=float(s.confidence_score) if s.confidence_score is not None else None,
            zero_query_triggered=s.zero_query_triggered,
            device_type=s.device_type,
            browser=s.browser,
            os=s.os,
            city=s.city,
            created_at=s.created_at,
            updated_at=s.updated_at,
        )


class SessionListResponse(BaseModel):
    items: list[SessionResponse]
    total: int
    page: int
    page_size: int
    total_pages: int


# -------------------------------------------------------
# Message
# -------------------------------------------------------

class AddMessageRequest(BaseModel):
    """Adds a message to a session conversation."""
    sender: str = Field(..., description="customer | system | agent")
    content: str = Field(..., min_length=1, max_length=10000)
    is_proactive: bool = Field(False)

    @field_validator("sender")
    @classmethod
    def validate_sender(cls, v: str) -> str:
        if v not in VALID_SENDERS:
            raise ValueError(f"sender must be one of: {VALID_SENDERS}")
        return v


class MessageResponse(BaseModel):
    """Single message record."""
    id: str
    session_id: str
    sender: str
    content: str
    is_proactive: bool
    sent_at: datetime
    created_at: datetime

    @classmethod
    def from_orm(cls, m) -> "MessageResponse":
        return cls(
            id=str(m.id),
            session_id=str(m.session_id),
            sender=m.sender,
            content=m.content,
            is_proactive=m.is_proactive,
            sent_at=m.sent_at,
            created_at=m.created_at,
        )
