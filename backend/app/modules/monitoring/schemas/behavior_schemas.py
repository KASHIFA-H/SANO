"""
Behavior Event Schemas — Pydantic v2
Request / response models for frontend behavioral signal ingestion.
"""

import uuid
from datetime import datetime
from typing import Any, Optional

from pydantic import BaseModel, Field, field_validator

from app.modules.monitoring.models.behavior_event import VALID_EVENT_TYPES


class BehaviorEventRequest(BaseModel):
    """
    Single behavioral event sent from the frontend.
    client_timestamp must be a UTC ISO-8601 datetime string.
    """
    event_type: str = Field(..., description=f"One of: {sorted(VALID_EVENT_TYPES)}")
    client_timestamp: datetime = Field(..., description="UTC timestamp when event occurred in browser")
    page_url: Optional[str] = Field(None, max_length=500)
    page_title: Optional[str] = Field(None, max_length=200)
    x_position: Optional[int] = Field(None, ge=0)
    y_position: Optional[int] = Field(None, ge=0)
    scroll_depth_px: Optional[int] = Field(None, ge=0)
    scroll_depth_pct: Optional[int] = Field(None, ge=0, le=100)
    metadata: Optional[dict[str, Any]] = Field(
        None, description="Any additional structured metadata (key pressed, element id, etc.)"
    )

    @field_validator("event_type")
    @classmethod
    def validate_event_type(cls, v: str) -> str:
        if v not in VALID_EVENT_TYPES:
            raise ValueError(f"event_type must be one of: {sorted(VALID_EVENT_TYPES)}")
        return v


class BulkBehaviorEventRequest(BaseModel):
    """Batch ingestion — frontend sends a list of events at once."""
    events: list[BehaviorEventRequest] = Field(
        ..., min_length=1, max_length=100,
        description="Up to 100 events per batch"
    )


class BehaviorEventResponse(BaseModel):
    """Single stored behavior event."""
    id: str
    session_id: str
    event_type: str
    client_timestamp: datetime
    page_url: Optional[str]
    page_title: Optional[str]
    x_position: Optional[int]
    y_position: Optional[int]
    scroll_depth_px: Optional[int]
    scroll_depth_pct: Optional[int]
    metadata: Optional[dict[str, Any]]
    created_at: datetime

    @classmethod
    def from_orm(cls, e) -> "BehaviorEventResponse":
        import json
        meta = None
        if e.metadata_json:
            try:
                meta = json.loads(e.metadata_json)
            except Exception:
                meta = None
        return cls(
            id=str(e.id),
            session_id=str(e.session_id),
            event_type=e.event_type,
            client_timestamp=e.client_timestamp,
            page_url=e.page_url,
            page_title=e.page_title,
            x_position=e.x_position,
            y_position=e.y_position,
            scroll_depth_px=e.scroll_depth_px,
            scroll_depth_pct=e.scroll_depth_pct,
            metadata=meta,
            created_at=e.created_at,
        )


class BehaviorEventListResponse(BaseModel):
    items: list[BehaviorEventResponse]
    total: int
    page: int
    page_size: int
    total_pages: int


class BulkIngestResponse(BaseModel):
    ingested: int
    session_id: str
