"""
Users Router
Endpoints under /api/v1/users/

Self-service (any authenticated user):
  GET  /me           → own profile
  PATCH /me          → update own profile

Admin-only:
  GET  /             → list all users (paginated, filterable)
  POST /             → create a new user
  GET  /{user_id}    → get any user's profile
  PATCH /{user_id}   → update any user
  POST /{user_id}/deactivate → deactivate user
  POST /{user_id}/activate   → reactivate user
"""

import uuid

from fastapi import APIRouter, Depends, Query, Request, status
from sqlalchemy.ext.asyncio import AsyncSession

from app.core.dependencies import (
    PaginationParams,
    get_current_user,
    get_db,
    require_admin,
    require_any_staff,
    require_manager,
)
from app.modules.users.schemas.user_schemas import (
    CreateUserRequest,
    UpdateProfileRequest,
    UpdateUserRequest,
    UserListResponse,
    UserResponse,
)
from app.modules.users.services.user_service import UserService
from app.schemas.response import SANOResponse

router = APIRouter()


# -------------------------------------------------------
# Self-service — any authenticated user
# -------------------------------------------------------

@router.get(
    "/me",
    response_model=SANOResponse[UserResponse],
    summary="Get my profile",
    tags=["Users"],
)
async def get_my_profile(
    request: Request,
    current_user=Depends(get_current_user),
    db: AsyncSession = Depends(get_db),
):
    service = UserService(db)
    profile = await service.get_my_profile(current_user.id)
    return SANOResponse.ok(
        data=profile,
        message="Profile retrieved.",
        request_id=getattr(request.state, "request_id", None),
    )


@router.patch(
    "/me",
    response_model=SANOResponse[UserResponse],
    summary="Update my profile",
    tags=["Users"],
)
async def update_my_profile(
    body: UpdateProfileRequest,
    request: Request,
    current_user=Depends(get_current_user),
    db: AsyncSession = Depends(get_db),
):
    service = UserService(db)
    profile = await service.update_my_profile(current_user.id, body)
    return SANOResponse.ok(
        data=profile,
        message="Profile updated.",
        request_id=getattr(request.state, "request_id", None),
    )


# -------------------------------------------------------
# Admin — user management
# -------------------------------------------------------

@router.get(
    "/",
    response_model=SANOResponse[UserListResponse],
    summary="List all users (admin only)",
    tags=["Users"],
)
async def list_users(
    request: Request,
    role: str | None = Query(None, description="Filter by role"),
    is_active: bool | None = Query(None, description="Filter by active status"),
    page: int = Query(1, ge=1),
    page_size: int = Query(20, ge=1, le=100),
    current_user=Depends(require_admin),
    db: AsyncSession = Depends(get_db),
):
    service = UserService(db)
    result = await service.list_users(
        role=role, is_active=is_active, page=page, page_size=page_size
    )
    return SANOResponse.ok(
        data=result,
        message="Users retrieved.",
        request_id=getattr(request.state, "request_id", None),
    )


@router.post(
    "/",
    response_model=SANOResponse[UserResponse],
    status_code=status.HTTP_201_CREATED,
    summary="Create a new user (admin only)",
    tags=["Users"],
)
async def create_user(
    body: CreateUserRequest,
    request: Request,
    current_user=Depends(require_admin),
    db: AsyncSession = Depends(get_db),
):
    service = UserService(db)
    user = await service.create_user(body)
    return SANOResponse.ok(
        data=user,
        message="User created successfully.",
        request_id=getattr(request.state, "request_id", None),
    )


@router.get(
    "/{user_id}",
    response_model=SANOResponse[UserResponse],
    summary="Get a user by ID (admin / ops manager)",
    tags=["Users"],
)
async def get_user(
    user_id: uuid.UUID,
    request: Request,
    current_user=Depends(require_manager),
    db: AsyncSession = Depends(get_db),
):
    service = UserService(db)
    user = await service.get_user(user_id)
    return SANOResponse.ok(
        data=user,
        message="User retrieved.",
        request_id=getattr(request.state, "request_id", None),
    )


@router.patch(
    "/{user_id}",
    response_model=SANOResponse[UserResponse],
    summary="Update a user (admin only)",
    tags=["Users"],
)
async def update_user(
    user_id: uuid.UUID,
    body: UpdateUserRequest,
    request: Request,
    current_user=Depends(require_admin),
    db: AsyncSession = Depends(get_db),
):
    service = UserService(db)
    user = await service.update_user(user_id, body, current_user)
    return SANOResponse.ok(
        data=user,
        message="User updated.",
        request_id=getattr(request.state, "request_id", None),
    )


@router.post(
    "/{user_id}/deactivate",
    response_model=SANOResponse[UserResponse],
    summary="Deactivate a user (admin only)",
    tags=["Users"],
)
async def deactivate_user(
    user_id: uuid.UUID,
    request: Request,
    current_user=Depends(require_admin),
    db: AsyncSession = Depends(get_db),
):
    service = UserService(db)
    user = await service.deactivate_user(user_id, current_user)
    return SANOResponse.ok(
        data=user,
        message="User deactivated.",
        request_id=getattr(request.state, "request_id", None),
    )


@router.post(
    "/{user_id}/activate",
    response_model=SANOResponse[UserResponse],
    summary="Activate a user (admin only)",
    tags=["Users"],
)
async def activate_user(
    user_id: uuid.UUID,
    request: Request,
    current_user=Depends(require_admin),
    db: AsyncSession = Depends(get_db),
):
    service = UserService(db)
    user = await service.activate_user(user_id, current_user)
    return SANOResponse.ok(
        data=user,
        message="User activated.",
        request_id=getattr(request.state, "request_id", None),
    )
