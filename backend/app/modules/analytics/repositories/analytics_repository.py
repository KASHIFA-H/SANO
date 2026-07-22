"""
Analytics Repository
DB queries for analytics metrics and audit log. No business logic.
"""

import math
import uuid
from datetime import datetime
from typing import Optional

from sqlalchemy import func, select, text
from sqlalchemy.ext.asyncio import AsyncSession

from app.modules.analytics.models.audit_log import AuditLog
from app.modules.intent.models.intent import Intent
from app.modules.knowledge.models.knowledge_chunk import KnowledgeChunk
from app.modules.knowledge.models.knowledge_document import KnowledgeDocument
from app.modules.sessions.models.session import Session
from app.modules.users.models.user import User


class AnalyticsRepository:
    def __init__(self, db: AsyncSession) -> None:
        self._db = db

    # -------------------------------------------------------
    # Session metrics
    # -------------------------------------------------------

    async def session_counts_by_status(self) -> dict[str, int]:
        result = await self._db.execute(
            select(Session.status, func.count().label("cnt"))
            .group_by(Session.status)
        )
        return {row.status: row.cnt for row in result.all()}

    async def zero_query_count(self) -> int:
        result = await self._db.execute(
            select(func.count()).select_from(Session).where(
                Session.zero_query_triggered == True  # noqa: E712
            )
        )
        return result.scalar_one()

    # -------------------------------------------------------
    # Intent metrics
    # -------------------------------------------------------

    async def intent_metrics(self) -> dict:
        total = (await self._db.execute(
            select(func.count()).select_from(Intent)
        )).scalar_one()

        threshold_met = (await self._db.execute(
            select(func.count()).select_from(Intent).where(Intent.threshold_met == True)  # noqa: E712
        )).scalar_one()

        avg_conf_result = await self._db.execute(
            select(func.avg(Intent.confidence_score)).select_from(Intent)
        )
        avg_conf = float(avg_conf_result.scalar_one() or 0.0)

        top_intents_result = await self._db.execute(
            select(Intent.predicted_intent, func.count().label("cnt"))
            .group_by(Intent.predicted_intent)
            .order_by(func.count().desc())
            .limit(5)
        )
        top = [{"intent": r.predicted_intent, "count": r.cnt}
               for r in top_intents_result.all()]

        return {
            "total": total,
            "threshold_met": threshold_met,
            "avg_confidence": round(avg_conf, 4),
            "top_intents": top,
        }

    # -------------------------------------------------------
    # Knowledge metrics
    # -------------------------------------------------------

    async def knowledge_metrics(self) -> dict:
        doc_counts = await self._db.execute(
            select(KnowledgeDocument.status, func.count().label("cnt"))
            .group_by(KnowledgeDocument.status)
        )
        docs = {r.status: r.cnt for r in doc_counts.all()}

        total_chunks = (await self._db.execute(
            select(func.count()).select_from(KnowledgeChunk)
        )).scalar_one()

        active_chunks = (await self._db.execute(
            select(func.count()).select_from(KnowledgeChunk).where(
                KnowledgeChunk.is_active == True  # noqa: E712
            )
        )).scalar_one()

        return {
            "total_documents": sum(docs.values()),
            "indexed_documents": docs.get("indexed", 0),
            "pending_documents": docs.get("pending", 0),
            "total_chunks": total_chunks,
            "active_chunks": active_chunks,
        }

    # -------------------------------------------------------
    # User metrics
    # -------------------------------------------------------

    async def user_metrics(self) -> dict:
        total = (await self._db.execute(
            select(func.count()).select_from(User)
        )).scalar_one()

        active = (await self._db.execute(
            select(func.count()).select_from(User).where(User.is_active == True)  # noqa: E712
        )).scalar_one()

        role_counts = await self._db.execute(
            select(User.role, func.count().label("cnt")).group_by(User.role)
        )
        by_role = {r.role: r.cnt for r in role_counts.all()}

        return {
            "total": total,
            "active": active,
            "admins": by_role.get("admin", 0),
            "operations_managers": by_role.get("operations_manager", 0),
            "agents": by_role.get("agent", 0),
        }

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
    ) -> tuple[list[AuditLog], int]:
        q = select(AuditLog)
        cq = select(func.count()).select_from(AuditLog)

        filters = []
        if event_type:
            filters.append(AuditLog.event_type == event_type)
        if actor:
            filters.append(AuditLog.actor == actor)
        if session_id:
            filters.append(AuditLog.session_id == session_id)
        if user_id:
            filters.append(AuditLog.user_id == user_id)
        if from_dt:
            filters.append(AuditLog.occurred_at >= from_dt)
        if to_dt:
            filters.append(AuditLog.occurred_at <= to_dt)

        for f in filters:
            q = q.where(f)
            cq = cq.where(f)

        offset = (page - 1) * page_size
        q = q.order_by(AuditLog.occurred_at.desc()).offset(offset).limit(page_size)

        total = (await self._db.execute(cq)).scalar_one()
        rows = list((await self._db.execute(q)).scalars().all())
        return rows, total

    async def create_audit_log(self, log: AuditLog) -> AuditLog:
        self._db.add(log)
        await self._db.flush()
        return log
