"""
Analytics & Audit Schemas — Pydantic v2
"""

from datetime import datetime
from typing import Optional

from pydantic import BaseModel


# -------------------------------------------------------
# System health
# -------------------------------------------------------

class HealthResponse(BaseModel):
    status: str
    service: str
    version: str
    environment: str
    db_connected: bool
    checked_at: datetime


# -------------------------------------------------------
# Dashboard analytics metrics
# -------------------------------------------------------

class SessionMetrics(BaseModel):
    total_sessions: int
    active_sessions: int
    resolved_sessions: int
    escalated_sessions: int
    timed_out_sessions: int
    zero_query_triggered: int
    resolution_rate_pct: float


class IntentMetrics(BaseModel):
    total_predictions: int
    threshold_met: int
    threshold_not_met: int
    avg_confidence: float
    top_intents: list[dict]   # [{intent, count}]


class KnowledgeMetrics(BaseModel):
    total_documents: int
    indexed_documents: int
    pending_documents: int
    total_chunks: int
    active_chunks: int


class UserMetrics(BaseModel):
    total_users: int
    active_users: int
    admins: int
    operations_managers: int
    agents: int


class AnalyticsSummaryResponse(BaseModel):
    sessions: SessionMetrics
    intents: IntentMetrics
    knowledge: KnowledgeMetrics
    users: UserMetrics
    generated_at: datetime


# -------------------------------------------------------
# Audit log
# -------------------------------------------------------

class AuditLogResponse(BaseModel):
    id: str
    session_id: Optional[str]
    user_id: Optional[str]
    event_type: str
    event_detail: Optional[str]
    actor: str
    ip_address: Optional[str]
    auth_method: Optional[str]
    occurred_at: datetime
    created_at: datetime

    @classmethod
    def from_orm(cls, log) -> "AuditLogResponse":
        return cls(
            id=str(log.id),
            session_id=str(log.session_id) if log.session_id else None,
            user_id=str(log.user_id) if log.user_id else None,
            event_type=log.event_type,
            event_detail=log.event_detail,
            actor=log.actor,
            ip_address=log.ip_address,
            auth_method=log.auth_method,
            occurred_at=log.occurred_at,
            created_at=log.created_at,
        )


class AuditLogListResponse(BaseModel):
    items: list[AuditLogResponse]
    total: int
    page: int
    page_size: int
    total_pages: int


class WriteAuditLogRequest(BaseModel):
    """Create a manual audit log entry (admin action)."""
    event_type: str
    event_detail: Optional[str] = None
    actor: str = "admin"
    session_id: Optional[str] = None
    ip_address: Optional[str] = None
