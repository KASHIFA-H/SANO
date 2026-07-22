"""
User Repository
All DB queries for user management.
No business logic — only data access.
"""

import uuid
import math
from typing import Optional

from sqlalchemy import func, select, update
from sqlalchemy.ext.asyncio import AsyncSession

from app.modules.users.models.user import User


class UserRepository:
    def __init__(self, db: AsyncSession) -> None:
        self._db = db

    # -------------------------------------------------------
    # Reads
    # -------------------------------------------------------

    async def get_by_id(self, user_id: uuid.UUID) -> Optional[User]:
        result = await self._db.execute(select(User).where(User.id == user_id))
        return result.scalar_one_or_none()

    async def get_by_username(self, username: str) -> Optional[User]:
        result = await self._db.execute(
            select(User).where(User.username.ilike(username))
        )
        return result.scalar_one_or_none()

    async def get_by_email(self, email: str) -> Optional[User]:
        result = await self._db.execute(
            select(User).where(User.email.ilike(email))
        )
        return result.scalar_one_or_none()

    async def list_users(
        self,
        role: Optional[str] = None,
        is_active: Optional[bool] = None,
        page: int = 1,
        page_size: int = 20,
    ) -> tuple[list[User], int]:
        """Returns (items, total_count) for paginated user list."""
        query = select(User)
        count_query = select(func.count()).select_from(User)

        if role:
            query = query.where(User.role == role)
            count_query = count_query.where(User.role == role)
        if is_active is not None:
            query = query.where(User.is_active == is_active)
            count_query = count_query.where(User.is_active == is_active)

        offset = (page - 1) * page_size
        query = query.order_by(User.created_at.desc()).offset(offset).limit(page_size)

        total_result = await self._db.execute(count_query)
        total = total_result.scalar_one()

        result = await self._db.execute(query)
        users = list(result.scalars().all())

        return users, total

    # -------------------------------------------------------
    # Counts (for dashboard)
    # -------------------------------------------------------

    async def count_by_role(self, role: str) -> int:
        result = await self._db.execute(
            select(func.count()).select_from(User).where(User.role == role)
        )
        return result.scalar_one()

    async def count_active(self) -> int:
        result = await self._db.execute(
            select(func.count()).select_from(User).where(User.is_active == True)  # noqa: E712
        )
        return result.scalar_one()

    async def count_total(self) -> int:
        result = await self._db.execute(select(func.count()).select_from(User))
        return result.scalar_one()

    # -------------------------------------------------------
    # Writes
    # -------------------------------------------------------

    async def create(self, user: User) -> User:
        self._db.add(user)
        await self._db.flush()  # assigns id before commit
        return user

    async def update_fields(self, user: User, **fields) -> User:
        for key, value in fields.items():
            if value is not None:
                setattr(user, key, value)
        self._db.add(user)
        return user

    async def deactivate(self, user: User) -> User:
        user.is_active = False
        self._db.add(user)
        return user

    async def activate(self, user: User) -> User:
        user.is_active = True
        self._db.add(user)
        return user

    # -------------------------------------------------------
    # Existence checks
    # -------------------------------------------------------

    async def email_exists(self, email: str, exclude_id: Optional[uuid.UUID] = None) -> bool:
        query = select(func.count()).select_from(User).where(User.email.ilike(email))
        if exclude_id:
            query = query.where(User.id != exclude_id)
        result = await self._db.execute(query)
        return result.scalar_one() > 0

    async def username_exists(self, username: str, exclude_id: Optional[uuid.UUID] = None) -> bool:
        query = select(func.count()).select_from(User).where(User.username.ilike(username))
        if exclude_id:
            query = query.where(User.id != exclude_id)
        result = await self._db.execute(query)
        return result.scalar_one() > 0
