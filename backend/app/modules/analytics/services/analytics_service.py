"""
Analytics Service
Business logic for analytics metrics, health check, and audit log.
"""

import math
import uuid
from datetime import datetime, timezone
from typing import Optional

from sqlalchemy.ext.asyncio import AsyncSession

from app.core.config import settings
from app.core.logger import get_logger
from app.modules.analytics.models.audit_log import AuditLog
from app.modules.analytics.repositories.analytics_repository import AnalyticsRepository
from app.modules.analytics.schemas.analytics_schemas import (
    AnalyticsSummaryResponse,
    AuditLogListResponse,
    AuditLogResponse,
    HealthResponse,
    IntentMetrics,
    KnowledgeMetrics,
    SessionMetrics,
    UserMetrics,
    WriteAuditLogRequest,
)

logger = get_logger(__name__)


class AnalyticsService:
    def __init__(self, db: AsyncSession) -> None:
        self._repo = AnalyticsRepository(db)

    # -------------------------------------------------------
    # System health
    # -------------------------------------------------------

    async def health(self) -> HealthResponse:
        try:
            from sqlalchemy import text
            from app.db.session import engine
            async with engine.connect() as conn:
                await conn.execute(text("SELECT 1"))
            db_ok = True
        except Exception:
            db_ok = False

        return HealthResponse(
            status="ok" if db_ok else "degraded",
            service=settings.APP_NAME,
            version=settings.APP_VERSION,
            environment=settings.ENVIRONMENT,
            db_connected=db_ok,
            checked_at=datetime.now(timezone.utc),
        )

    # -------------------------------------------------------
    # Analytics summary
    # -------------------------------------------------------

    async def get_summary(self) -> AnalyticsSummaryResponse:
        session_counts = await self._repo.session_counts_by_status()
        total_sessions = sum(session_counts.values())
        resolved = session_counts.get("resolved", 0)
        resolution_rate = round((resolved / total_sessions * 100), 2) if total_sessions else 0.0

        session_metrics = SessionMetrics(
            total_sessions=total_sessions,
            active_sessions=session_counts.get("active", 0),
            resolved_sessions=resolved,
            escalated_sessions=session_counts.get("escalated", 0),
            timed_out_sessions=session_counts.get("timed_out", 0),
            zero_query_triggered=await self._repo.zero_query_count(),
            resolution_rate_pct=resolution_rate,
        )

        intent_data = await self._repo.intent_metrics()
        intent_metrics = IntentMetrics(
            total_predictions=intent_data["total"],
            threshold_met=intent_data["threshold_met"],
            threshold_not_met=intent_data["total"] - intent_data["threshold_met"],
            avg_confidence=intent_data["avg_confidence"],
            top_intents=intent_data["top_intents"],
        )

        kb_data = await self._repo.knowledge_metrics()
        knowledge_metrics = KnowledgeMetrics(**kb_data)

        user_data = await self._repo.user_metrics()
        user_metrics = UserMetrics(
            total_users=user_data["total"],
            active_users=user_data["active"],
            admins=user_data["admins"],
            operations_managers=user_data["operations_managers"],
            agents=user_data["agents"],
        )

        return AnalyticsSummaryResponse(
            sessions=session_metrics,
            intents=intent_metrics,
            knowledge=knowledge_metrics,
            users=user_metrics,
            generated_at=datetime.now(timezone.utc),
        )

    # -------------------------------------------------------
    # Audit log
    # -------------------------------------------------------

    async def list_audit_logs(
        self,
        event_type: Optional[str] = None,
        actor: Optional[str] = None,
        session_id: Optional[uuid.UUID] = None,
        user_id: Optional[uuid.UUID] = None,
        from_dt: Optional[datetime] = None,
        to_dt: Optional[datetime] = None,
        page: int = 1,
        page_size: int = 50,
    ) -> AuditLogListResponse:
        logs, total = await self._repo.list_audit_logs(
            event_type=event_type,
            actor=actor,
            session_id=session_id,
            user_id=user_id,
            from_dt=from_dt,
            to_dt=to_dt,
            page=page,
            page_size=page_size,
        )
        return AuditLogListResponse(
            items=[AuditLogResponse.from_orm(log) for log in logs],
            total=total,
            page=page,
            page_size=page_size,
            total_pages=math.ceil(total / page_size) if page_size else 0,
        )

    async def write_audit_log(
        self, data: WriteAuditLogRequest, current_user_id: uuid.UUID
    ) -> AuditLogResponse:
        session_uuid = None
        if data.session_id:
            try:
                session_uuid = uuid.UUID(data.session_id)
            except ValueError:
                pass

        log = AuditLog(
            user_id=current_user_id,
            session_id=session_uuid,
            event_type=data.event_type,
            event_detail=data.event_detail,
            actor=data.actor,
            ip_address=data.ip_address,
            occurred_at=datetime.now(timezone.utc),
        )
        created = await self._repo.create_audit_log(log)
        return AuditLogResponse.from_orm(created)
