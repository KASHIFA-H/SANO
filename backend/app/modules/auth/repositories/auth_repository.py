"""
Auth Repository
Raw database queries for authentication.
No business logic — only DB access.
"""

import uuid
from sqlalchemy import select
from sqlalchemy.ext.asyncio import AsyncSession

from app.modules.users.models.user import User


class AuthRepository:
    """Handles all DB operations needed by the auth service."""

    def __init__(self, db: AsyncSession) -> None:
        self._db = db

    async def get_user_by_username(self, username: str) -> User | None:
        """Fetch a user by their username (case-insensitive)."""
        result = await self._db.execute(
            select(User).where(User.username.ilike(username))
        )
        return result.scalar_one_or_none()

    async def get_user_by_email(self, email: str) -> User | None:
        """Fetch a user by their email address (case-insensitive)."""
        result = await self._db.execute(
            select(User).where(User.email.ilike(email))
        )
        return result.scalar_one_or_none()

    async def get_user_by_id(self, user_id: uuid.UUID) -> User | None:
        """Fetch a user by primary key UUID."""
        result = await self._db.execute(
            select(User).where(User.id == user_id)
        )
        return result.scalar_one_or_none()

    async def update_last_login(self, user: User) -> None:
        """Stamp the last_login_at field with current UTC time."""
        from datetime import datetime, timezone
        user.last_login_at = datetime.now(timezone.utc)
        self._db.add(user)
        # Caller (service) is responsible for committing via get_db()
