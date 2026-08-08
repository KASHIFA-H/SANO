"""
Auth Router
Exposes authentication endpoints under /api/v1/auth/

Endpoints:
  POST /login           → issue token pair
  POST /refresh         → exchange refresh token for new access token
  POST /logout          → stateless logout (client discards tokens)
  GET  /me              → return current user profile
  POST /change-password → authenticated password change
"""

from fastapi import APIRouter, Depends, Request, status
from sqlalchemy.ext.asyncio import AsyncSession

from app.core.dependencies import get_current_user, get_db
from app.core.logger import get_logger
from app.modules.auth.schemas.auth_schemas import (
    ChangePasswordRequest,
    LoginRequest,
    LoginResponse,
    MessageResponse,
    RefreshTokenRequest,
    TokenResponse,
    UserProfileResponse,
    SignupRequest,
)
from app.modules.auth.services.auth_service import AuthService
from app.schemas.response import SANOResponse

logger = get_logger(__name__)

router = APIRouter()


# -------------------------------------------------------
# POST /login
# -------------------------------------------------------

@router.post(
    "/login",
    response_model=SANOResponse[LoginResponse],
    status_code=status.HTTP_200_OK,
    summary="Login — obtain access and refresh tokens",
    description="Authenticate with username (or email) and password. Returns JWT access + refresh tokens.",
)
async def login(
    credentials: LoginRequest,
    request: Request,
    db: AsyncSession = Depends(get_db),
):
    service = AuthService(db)
    result = await service.login(credentials)
    return SANOResponse.ok(
        data=result,
        message="Login successful.",
        request_id=getattr(request.state, "request_id", None),
    )


# -------------------------------------------------------
# POST /signup
# -------------------------------------------------------

@router.post(
    "/signup",
    response_model=SANOResponse[LoginResponse],
    status_code=status.HTTP_201_CREATED,
    summary="Signup — create a new user account",
    description="Register a new user and return JWT access + refresh tokens.",
)
async def signup(
    data: SignupRequest,
    request: Request,
    db: AsyncSession = Depends(get_db),
):
    service = AuthService(db)
    result = await service.signup(data)
    return SANOResponse.ok(
        data=result,
        message="Account created successfully.",
        request_id=getattr(request.state, "request_id", None),
    )


# -------------------------------------------------------
# POST /refresh
# -------------------------------------------------------

@router.post(
    "/refresh",
    response_model=SANOResponse[TokenResponse],
    status_code=status.HTTP_200_OK,
    summary="Refresh — exchange refresh token for new access token",
)
async def refresh_token(
    body: RefreshTokenRequest,
    request: Request,
    db: AsyncSession = Depends(get_db),
):
    service = AuthService(db)
    tokens = await service.refresh_tokens(body.refresh_token)
    return SANOResponse.ok(
        data=tokens,
        message="Token refreshed successfully.",
        request_id=getattr(request.state, "request_id", None),
    )


# -------------------------------------------------------
# POST /logout
# -------------------------------------------------------

@router.post(
    "/logout",
    response_model=SANOResponse[MessageResponse],
    status_code=status.HTTP_200_OK,
    summary="Logout — invalidate session client-side",
    description=(
        "Stateless logout — the server does not maintain a token blocklist. "
        "The client must discard both tokens. "
        "A Redis-based blocklist can be added in a future phase."
    ),
)
async def logout(
    request: Request,
    current_user=Depends(get_current_user),
):
    logger.info(f"User logged out: {current_user.username}")
    return SANOResponse.ok(
        data=MessageResponse(message="Logged out successfully. Discard your tokens."),
        message="Logout successful.",
        request_id=getattr(request.state, "request_id", None),
    )


# -------------------------------------------------------
# GET /me
# -------------------------------------------------------

@router.get(
    "/me",
    response_model=SANOResponse[UserProfileResponse],
    status_code=status.HTTP_200_OK,
    summary="Me — return the authenticated user's profile",
)
async def get_me(
    request: Request,
    current_user=Depends(get_current_user),
):
    profile = UserProfileResponse(
        id=str(current_user.id),
        username=current_user.username,
        email=current_user.email,
        role=current_user.role,
        full_name=f"{current_user.first_name} {current_user.last_name}",
        is_active=current_user.is_active,
    )
    return SANOResponse.ok(
        data=profile,
        message="Profile retrieved.",
        request_id=getattr(request.state, "request_id", None),
    )


# -------------------------------------------------------
# POST /change-password
# -------------------------------------------------------

@router.post(
    "/change-password",
    response_model=SANOResponse[MessageResponse],
    status_code=status.HTTP_200_OK,
    summary="Change password — authenticated users only",
)
async def change_password(
    body: ChangePasswordRequest,
    request: Request,
    current_user=Depends(get_current_user),
    db: AsyncSession = Depends(get_db),
):
    service = AuthService(db)
    result = await service.change_password(
        user_id=current_user.id,
        current_password=body.current_password,
        new_password=body.new_password,
    )
    return SANOResponse.ok(
        data=result,
        message="Password changed successfully.",
        request_id=getattr(request.state, "request_id", None),
    )
