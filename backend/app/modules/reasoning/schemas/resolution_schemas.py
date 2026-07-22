"""
Zero-Query Resolution Schemas — Pydantic v2
Request / response models for proactive resolution endpoints.
"""

from datetime import datetime
from typing import Optional

from pydantic import BaseModel, Field


class SuggestedChunk(BaseModel):
    """A knowledge chunk suggested as part of a resolution."""
    chunk_id: str
    source_name: str
    source_type: str
    content_preview: str      # first 300 chars
    relevance_score: float
    page_number: Optional[int]


class ResolutionPayload(BaseModel):
    """
    The proactive resolution payload presented to the customer.
    Generated from matched knowledge chunks — no LLM yet.
    """
    resolution_id: str
    session_id: str
    resolution_type: str      # zero_query | conversational | escalated
    resolution_status: str    # pending | resolved | failed
    response_text: str        # assembled from top chunk content
    confidence_score: float
    verified: bool
    suggested_chunks: list[SuggestedChunk]
    resolved_at: datetime
    created_at: datetime

    @classmethod
    def from_orm(cls, r, chunks: list[SuggestedChunk]) -> "ResolutionPayload":
        return cls(
            resolution_id=str(r.id),
            session_id=str(r.session_id),
            resolution_type=r.resolution_type,
            resolution_status=r.resolution_status,
            response_text=r.response_text,
            confidence_score=float(r.confidence_score) if r.confidence_score else 0.0,
            verified=r.verified,
            suggested_chunks=chunks,
            resolved_at=r.resolved_at,
            created_at=r.created_at,
        )


class CustomerResponseRequest(BaseModel):
    """Customer accepts or dismisses a proactive resolution."""
    action: str = Field(..., description="accepted | dismissed | modified")
    feedback: Optional[str] = Field(None, max_length=1000)


class ResolutionStatusResponse(BaseModel):
    resolution_id: str
    session_id: str
    resolution_status: str
    action_recorded: str
    updated_at: datetime
