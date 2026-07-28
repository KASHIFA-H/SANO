"""
Session Service
Business logic for session and message management.
"""

import math
import uuid
from datetime import datetime, timezone
from typing import Optional

from sqlalchemy.ext.asyncio import AsyncSession

from app.core.exceptions import AuthorizationError, ConflictError, NotFoundError
from app.core.logger import get_logger
from app.modules.sessions.models.message import Message
from app.modules.sessions.models.session import Session
from app.modules.sessions.repositories.session_repository import SessionRepository
from app.modules.sessions.schemas.session_schemas import (
    AddMessageRequest,
    MessageResponse,
    SessionListResponse,
    SessionResponse,
    StartSessionRequest,
    UpdateSessionRequest,
)
from app.modules.users.models.user import User

logger = get_logger(__name__)


class SessionService:
    def __init__(self, db: AsyncSession) -> None:
        self._repo = SessionRepository(db)

    # -------------------------------------------------------
    # Start a new session
    # -------------------------------------------------------

    async def start_session(
        self, data: StartSessionRequest, current_user: User
    ) -> SessionResponse:
        session = Session(
            created_by_id=current_user.id,
            customer_id=data.customer_id,
            channel=data.channel,
            status="active",
            start_time=datetime.now(timezone.utc),
            device_type=data.device_type,
            browser=data.browser,
            os=data.os,
            city=data.city,
        )
        created = await self._repo.create(session)
        logger.info(f"Session started: {created.id} by user {current_user.username}")
        return SessionResponse.from_orm(created)

    # -------------------------------------------------------
    # Get a single session
    # -------------------------------------------------------

    async def get_session(
        self, session_id: uuid.UUID, current_user: User
    ) -> SessionResponse:
        session = await self._repo.get_by_id(session_id)
        if not session:
            raise NotFoundError(f"Session {session_id} not found.")
        self._assert_access(session, current_user)
        return SessionResponse.from_orm(session)

    # -------------------------------------------------------
    # List sessions
    # -------------------------------------------------------

    async def list_sessions(
        self,
        current_user: User,
        status: Optional[str] = None,
        channel: Optional[str] = None,
        page: int = 1,
        page_size: int = 20,
    ) -> SessionListResponse:
        # Agents see only their own sessions; admin/ops_manager see all
        owner_filter: Optional[uuid.UUID] = None
        if current_user.role == "agent":
            owner_filter = current_user.id

        sessions, total = await self._repo.list_sessions(
            created_by_id=owner_filter,
            status=status,
            channel=channel,
            page=page,
            page_size=page_size,
        )
        total_pages = math.ceil(total / page_size) if page_size else 0
        return SessionListResponse(
            items=[SessionResponse.from_orm(s) for s in sessions],
            total=total,
            page=page,
            page_size=page_size,
            total_pages=total_pages,
        )

    # -------------------------------------------------------
    # Update session
    # -------------------------------------------------------

    async def update_session(
        self,
        session_id: uuid.UUID,
        data: UpdateSessionRequest,
        current_user: User,
    ) -> SessionResponse:
        session = await self._repo.get_by_id(session_id)
        if not session:
            raise NotFoundError(f"Session {session_id} not found.")
        self._assert_access(session, current_user)

        updates = data.model_dump(exclude_none=True)
        updated = await self._repo.update_fields(session, **updates)
        logger.info(f"Session {session_id} updated by {current_user.username}")
        return SessionResponse.from_orm(updated)

    # -------------------------------------------------------
    # Close session
    # -------------------------------------------------------

    async def close_session(
        self, session_id: uuid.UUID, current_user: User
    ) -> SessionResponse:
        session = await self._repo.get_by_id(session_id)
        if not session:
            raise NotFoundError(f"Session {session_id} not found.")
        self._assert_access(session, current_user)

        if session.status == "resolved":
            raise ConflictError("Session is already closed.")

        updated = await self._repo.update_fields(
            session,
            status="resolved",
            end_time=datetime.now(timezone.utc),
        )
        logger.info(f"Session {session_id} closed by {current_user.username}")
        return SessionResponse.from_orm(updated)

    async def delete_session(
        self, session_id: uuid.UUID, current_user: User
    ) -> None:
        session = await self._repo.get_by_id(session_id)
        if not session:
            raise NotFoundError(f"Session {session_id} not found.")
        self._assert_access(session, current_user)

        await self._repo.delete(session)
        logger.info(f"Session {session_id} deleted by {current_user.username}")

    # -------------------------------------------------------
    # Messages
    # -------------------------------------------------------

    async def add_message(
        self,
        session_id: uuid.UUID,
        data: AddMessageRequest,
        current_user: User,
    ) -> MessageResponse:
        session = await self._repo.get_by_id(session_id)
        if not session:
            raise NotFoundError(f"Session {session_id} not found.")
        self._assert_access(session, current_user)

        if session.status not in ("active", "escalated"):
            raise ConflictError(
                f"Cannot add messages to a session with status '{session.status}'."
            )

        message = Message(
            session_id=session_id,
            sender=data.sender,
            content=data.content,
            is_proactive=data.is_proactive,
            sent_at=datetime.now(timezone.utc),
        )
        created = await self._repo.add_message(message)
        return MessageResponse.from_orm(created)

    async def list_messages(
        self,
        session_id: uuid.UUID,
        current_user: User,
        page: int = 1,
        page_size: int = 50,
    ) -> dict:
        session = await self._repo.get_by_id(session_id)
        if not session:
            raise NotFoundError(f"Session {session_id} not found.")
        self._assert_access(session, current_user)

        messages, total = await self._repo.list_messages(session_id, page, page_size)
        total_pages = math.ceil(total / page_size) if page_size else 0
        return {
            "items": [MessageResponse.from_orm(m) for m in messages],
            "total": total,
            "page": page,
            "page_size": page_size,
            "total_pages": total_pages,
        }

    # -------------------------------------------------------
    # Access control helper
    # -------------------------------------------------------

    @staticmethod
    def _assert_access(session: Session, user: User) -> None:
        """Agents can only access sessions they created. Admins/managers see all."""
        if user.role == "agent" and session.created_by_id != user.id:
            raise AuthorizationError("You do not have access to this session.")
