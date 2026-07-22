"""
User Service
Business logic for user management and profile operations.
"""

import math
import uuid
from typing import Optional

from sqlalchemy.ext.asyncio import AsyncSession

from app.core.exceptions import ConflictError, NotFoundError, AuthorizationError
from app.core.logger import get_logger
from app.core.security import hash_password
from app.modules.users.models.user import User
from app.modules.users.repositories.user_repository import UserRepository
from app.modules.users.schemas.user_schemas import (
    CreateUserRequest,
    UpdateProfileRequest,
    UpdateUserRequest,
    UserListResponse,
    UserResponse,
    UserSummary,
)

logger = get_logger(__name__)


class UserService:
    def __init__(self, db: AsyncSession) -> None:
        self._repo = UserRepository(db)

    # -------------------------------------------------------
    # Profile — self-service (any authenticated user)
    # -------------------------------------------------------

    async def get_my_profile(self, user_id: uuid.UUID) -> UserResponse:
        user = await self._repo.get_by_id(user_id)
        if not user:
            raise NotFoundError("User not found.")
        return UserResponse.from_orm(user)

    async def update_my_profile(
        self, user_id: uuid.UUID, data: UpdateProfileRequest
    ) -> UserResponse:
        user = await self._repo.get_by_id(user_id)
        if not user:
            raise NotFoundError("User not found.")

        updates = data.model_dump(exclude_none=True)
        await self._repo.update_fields(user, **updates)
        logger.info(f"Profile updated: {user.username}")
        return UserResponse.from_orm(user)

    # -------------------------------------------------------
    # Admin — user management
    # -------------------------------------------------------

    async def list_users(
        self,
        role: Optional[str] = None,
        is_active: Optional[bool] = None,
        page: int = 1,
        page_size: int = 20,
    ) -> UserListResponse:
        users, total = await self._repo.list_users(
            role=role, is_active=is_active, page=page, page_size=page_size
        )
        total_pages = math.ceil(total / page_size) if page_size > 0 else 0
        return UserListResponse(
            items=[
                UserSummary(
                    id=str(u.id),
                    full_name=f"{u.first_name} {u.last_name}",
                    username=u.username,
                    email=u.email,
                    role=u.role,
                    is_active=u.is_active,
                    department=u.department,
                    last_login_at=u.last_login_at,
                )
                for u in users
            ],
            total=total,
            page=page,
            page_size=page_size,
            total_pages=total_pages,
        )

    async def get_user(self, user_id: uuid.UUID) -> UserResponse:
        user = await self._repo.get_by_id(user_id)
        if not user:
            raise NotFoundError(f"User {user_id} not found.")
        return UserResponse.from_orm(user)

    async def create_user(self, data: CreateUserRequest) -> UserResponse:
        # Uniqueness checks
        if await self._repo.email_exists(data.email):
            raise ConflictError(f"Email '{data.email}' is already registered.")
        if await self._repo.username_exists(data.username):
            raise ConflictError(f"Username '{data.username}' is already taken.")

        user = User(
            first_name=data.first_name,
            last_name=data.last_name,
            email=data.email,
            phone=data.phone,
            username=data.username,
            hashed_password=hash_password(data.password),
            role=data.role,
            is_active=True,
            department=data.department,
            experience_level=data.experience_level,
        )
        created = await self._repo.create(user)
        logger.info(f"User created: {created.username} (role={created.role})")
        return UserResponse.from_orm(created)

    async def update_user(
        self, user_id: uuid.UUID, data: UpdateUserRequest, actor: User
    ) -> UserResponse:
        user = await self._repo.get_by_id(user_id)
        if not user:
            raise NotFoundError(f"User {user_id} not found.")

        # Prevent non-admins from promoting roles
        if data.role and actor.role != "admin":
            raise AuthorizationError("Only admins can change user roles.")

        updates = data.model_dump(exclude_none=True)
        await self._repo.update_fields(user, **updates)
        logger.info(f"User updated by {actor.username}: {user.username}")
        return UserResponse.from_orm(user)

    async def deactivate_user(self, user_id: uuid.UUID, actor: User) -> UserResponse:
        user = await self._repo.get_by_id(user_id)
        if not user:
            raise NotFoundError(f"User {user_id} not found.")
        if str(user.id) == str(actor.id):
            raise ConflictError("You cannot deactivate your own account.")
        await self._repo.deactivate(user)
        logger.info(f"User deactivated by {actor.username}: {user.username}")
        return UserResponse.from_orm(user)

    async def activate_user(self, user_id: uuid.UUID, actor: User) -> UserResponse:
        user = await self._repo.get_by_id(user_id)
        if not user:
            raise NotFoundError(f"User {user_id} not found.")
        await self._repo.activate(user)
        logger.info(f"User activated by {actor.username}: {user.username}")
        return UserResponse.from_orm(user)
