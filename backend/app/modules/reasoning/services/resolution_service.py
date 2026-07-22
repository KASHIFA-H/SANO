"""
Zero-Query Resolution Service
Matches predicted intent to Knowledge Base chunks and generates
a proactive resolution payload — no external LLM involved.

Flow:
  1. Read Intent record for the session (must exist — Phase 10)
  2. Search Knowledge Base using predicted_intent as the query
  3. Assemble response_text from top-K matched chunks
  4. Create / update Resolution record with matched chunks
  5. Return ResolutionPayload to the caller

When threshold_met is False, resolution_type is set to "conversational"
(meaning: we have a suggestion but aren't confident enough for zero-query).
When threshold_met is True, resolution_type is "zero_query".
"""

import uuid
from datetime import datetime, timezone
from typing import Optional

from sqlalchemy.ext.asyncio import AsyncSession

from app.core.exceptions import ConflictError, NotFoundError
from app.core.logger import get_logger
from app.modules.intent.repositories.intent_repository import IntentRepository
from app.modules.knowledge.repositories.knowledge_repository import KnowledgeRepository
from app.modules.reasoning.models.resolution import Resolution
from app.modules.reasoning.repositories.resolution_repository import ResolutionRepository
from app.modules.reasoning.schemas.resolution_schemas import (
    CustomerResponseRequest,
    ResolutionPayload,
    ResolutionStatusResponse,
    SuggestedChunk,
)
from app.modules.sessions.repositories.session_repository import SessionRepository
from app.modules.users.models.user import User

logger = get_logger(__name__)

_TOP_K = 3          # number of chunks to retrieve
_PREVIEW_LEN = 300  # character limit for content preview in response


class ResolutionService:
    def __init__(self, db: AsyncSession) -> None:
        self._resolution_repo = ResolutionRepository(db)
        self._intent_repo = IntentRepository(db)
        self._knowledge_repo = KnowledgeRepository(db)
        self._session_repo = SessionRepository(db)

    # -------------------------------------------------------
    # Generate proactive resolution
    # -------------------------------------------------------

    async def generate(
        self, session_id: uuid.UUID, current_user: User
    ) -> ResolutionPayload:
        """
        Generates and stores a resolution for the session.
        Idempotent — calling again refreshes the resolution.
        """
        session = await self._session_repo.get_by_id(session_id)
        if not session:
            raise NotFoundError(f"Session {session_id} not found.")
        self._assert_access(session, current_user)

        # Must have an intent prediction first
        intent = await self._intent_repo.get_by_session(session_id)
        if not intent:
            raise NotFoundError(
                "No intent prediction found. "
                "Call POST /intent/sessions/{id}/predict first."
            )

        # Search knowledge base with predicted intent as query
        chunks = await self._knowledge_repo.keyword_search(
            query=intent.predicted_intent,
            top_k=_TOP_K,
            active_only=True,
        )

        # Build response text from matched chunks
        if chunks:
            response_text = self._assemble_response(
                intent.predicted_intent, chunks
            )
            verified = True
        else:
            # No matching knowledge — suggest escalation
            response_text = (
                f"We detected a potential issue related to '{intent.predicted_intent}'. "
                "Our team will assist you shortly."
            )
            verified = False

        resolution_type = "zero_query" if intent.threshold_met else "conversational"
        now = datetime.now(timezone.utc)

        # Upsert resolution record
        existing = await self._resolution_repo.get_by_session(session_id)
        if existing:
            await self._resolution_repo.update_fields(
                existing,
                resolution_type=resolution_type,
                response_text=response_text,
                verified=verified,
                resolution_status="resolved" if verified else "pending",
                confidence_score=float(intent.confidence_score),
                resolved_at=now,
            )
            resolution = existing
        else:
            resolution = Resolution(
                session_id=session_id,
                resolution_type=resolution_type,
                response_text=response_text,
                verified=verified,
                resolution_status="resolved" if verified else "pending",
                confidence_score=float(intent.confidence_score),
                resolved_at=now,
            )
            resolution = await self._resolution_repo.create(resolution)

        logger.info(
            f"Resolution generated: session={session_id} "
            f"type={resolution_type} verified={verified} chunks={len(chunks)}"
        )

        suggested = self._build_suggested_chunks(chunks, intent.predicted_intent)
        return ResolutionPayload.from_orm(resolution, suggested)

    # -------------------------------------------------------
    # Get existing resolution
    # -------------------------------------------------------

    async def get_resolution(
        self, session_id: uuid.UUID, current_user: User
    ) -> ResolutionPayload:
        session = await self._session_repo.get_by_id(session_id)
        if not session:
            raise NotFoundError(f"Session {session_id} not found.")
        self._assert_access(session, current_user)

        resolution = await self._resolution_repo.get_by_session(session_id)
        if not resolution:
            raise NotFoundError(
                "No resolution found. "
                "Call POST /resolution/sessions/{id}/generate first."
            )
        return ResolutionPayload.from_orm(resolution, [])

    # -------------------------------------------------------
    # Customer response (accept / dismiss / modify)
    # -------------------------------------------------------

    async def record_customer_response(
        self,
        session_id: uuid.UUID,
        data: CustomerResponseRequest,
        current_user: User,
    ) -> ResolutionStatusResponse:
        session = await self._session_repo.get_by_id(session_id)
        if not session:
            raise NotFoundError(f"Session {session_id} not found.")
        self._assert_access(session, current_user)

        resolution = await self._resolution_repo.get_by_session(session_id)
        if not resolution:
            raise NotFoundError("No resolution found for this session.")

        valid_actions = {"accepted", "dismissed", "modified"}
        if data.action not in valid_actions:
            raise ConflictError(f"action must be one of: {valid_actions}")

        # Map customer action to resolution status
        status_map = {
            "accepted":  "resolved",
            "dismissed": "failed",
            "modified":  "pending",
        }
        new_status = status_map[data.action]
        now = datetime.now(timezone.utc)

        await self._resolution_repo.update_fields(
            resolution,
            resolution_status=new_status,
            resolved_at=now,
        )

        logger.info(
            f"Customer response recorded: session={session_id} "
            f"action={data.action} status={new_status}"
        )

        return ResolutionStatusResponse(
            resolution_id=str(resolution.id),
            session_id=str(session_id),
            resolution_status=new_status,
            action_recorded=data.action,
            updated_at=now,
        )

    # -------------------------------------------------------
    # Private helpers
    # -------------------------------------------------------

    @staticmethod
    def _assemble_response(intent_label: str, chunks) -> str:
        """Builds a human-readable response from matched chunks."""
        intro = f"Based on your activity, here is information about '{intent_label}':\n\n"
        body = "\n\n---\n\n".join(c.content_text[:_PREVIEW_LEN] for c in chunks)
        return intro + body

    @staticmethod
    def _build_suggested_chunks(chunks, query: str) -> list[SuggestedChunk]:
        """Convert ORM chunks to SuggestedChunk response objects."""
        from app.modules.knowledge.services.knowledge_service import KnowledgeService
        return [
            SuggestedChunk(
                chunk_id=str(c.id),
                source_name=c.source_name,
                source_type=c.source_type,
                content_preview=c.content_text[:_PREVIEW_LEN],
                relevance_score=KnowledgeService._keyword_score(query, c.content_text),
                page_number=c.page_number,
            )
            for c in chunks
        ]

    @staticmethod
    def _assert_access(session, user: User) -> None:
        if user.role == "agent" and session.created_by_id != user.id:
            from app.core.exceptions import AuthorizationError
            raise AuthorizationError("You do not have access to this session.")
