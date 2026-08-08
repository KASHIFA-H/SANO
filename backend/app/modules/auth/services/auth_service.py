"""
Auth Service
All authentication business logic lives here.

Responsibilities:
  - Validate credentials (username or email + password)
  - Issue access + refresh token pairs
  - Refresh access tokens
  - Change password
  - Revoke tokens (stateless logout via client-side discard)
"""

import uuid
from jose import JWTError
from sqlalchemy.ext.asyncio import AsyncSession

from app.core.config import settings
from app.core.exceptions import AuthenticationError, NotFoundError, ValidationError, ConflictError
from app.core.logger import get_logger
from app.core.security import (
    verify_password,
    hash_password,
    create_access_token,
    create_refresh_token,
    decode_refresh_token,
)
from app.modules.auth.repositories.auth_repository import AuthRepository
from app.modules.auth.schemas.auth_schemas import (
    LoginRequest,
    LoginResponse,
    TokenResponse,
    UserProfileResponse,
    MessageResponse,
    SignupRequest,
)
from app.modules.users.models.user import User
from app.modules.users.services.user_service import UserService
from app.modules.users.schemas.user_schemas import CreateUserRequest

logger = get_logger(__name__)


class AuthService:
    """Handles all authentication operations."""

    def __init__(self, db: AsyncSession) -> None:
        self._db = db
        self._repo = AuthRepository(db)

    # -------------------------------------------------------
    # Signup
    # -------------------------------------------------------

    async def signup(self, data: SignupRequest) -> LoginResponse:
        """
        Creates a new user account and returns the token pair + user profile.
        """
        user_service = UserService(self._db)
        
        # Split name into first and last
        name_parts = data.name.strip().split(" ", 1)
        first_name = name_parts[0]
        last_name = name_parts[1] if len(name_parts) > 1 else "User"

        # Generate a unique username from email
        username = data.email.split("@")[0]
        
        # We need to make sure username is unique, though UserService will check
        # But we will let UserService raise ConflictError if needed.
        create_req = CreateUserRequest(
            first_name=first_name,
            last_name=last_name,
            email=data.email,
            username=username,
            password=data.password,
            role="user"
        )
        
        # This will raise ConflictError if email or username exists
        try:
            created_user = await user_service.create_user(create_req)
        except ConflictError as e:
            # If username conflict, try appending a random string or just fail for now
            # since CreateUserRequest is handled there.
            raise AuthenticationError(str(e))
            
        # To get the full User object for tokens, we resolve it
        user = await self._resolve_user(data.email)
        
        # Stamp last login
        await self._repo.update_last_login(user)

        tokens = self._build_token_response(user)
        profile = self._build_user_profile(user)

        logger.info(f"User signed up: {user.username}")
        return LoginResponse(tokens=tokens, user=profile)

    # -------------------------------------------------------
    # Login
    # -------------------------------------------------------

    async def login(self, credentials: LoginRequest) -> LoginResponse:
        """
        Authenticates a user by username or email + password.
        Returns token pair + user profile on success.
        Raises AuthenticationError on any failure (intentionally vague for security).
        """
        # Resolve user by username OR email
        user = await self._resolve_user(credentials.username)

        if user is None:
            logger.warning(f"Login failed — user not found: {credentials.username}")
            raise AuthenticationError("Invalid credentials.")

        if not user.is_active:
            logger.warning(f"Login failed — inactive account: {user.username}")
            raise AuthenticationError("Account is inactive. Contact your administrator.")

        if not verify_password(credentials.password, user.hashed_password):
            logger.warning(f"Login failed — wrong password for: {user.username}")
            raise AuthenticationError("Invalid credentials.")

        # Stamp last login
        await self._repo.update_last_login(user)

        tokens = self._build_token_response(user)
        profile = self._build_user_profile(user)

        logger.info(f"User logged in: {user.username} (role={user.role})")
        return LoginResponse(tokens=tokens, user=profile)

    # -------------------------------------------------------
    # Refresh Token
    # -------------------------------------------------------

    async def refresh_tokens(self, refresh_token: str) -> TokenResponse:
        """
        Validates a refresh token and issues a new access+refresh pair.
        Raises AuthenticationError if the token is invalid or user not found.
        """
        try:
            payload = decode_refresh_token(refresh_token)
        except JWTError as e:
            raise AuthenticationError(f"Invalid or expired refresh token: {str(e)}")

        user_id = payload.get("sub")
        if not user_id:
            raise AuthenticationError("Malformed refresh token.")

        try:
            uid = uuid.UUID(user_id)
        except ValueError:
            raise AuthenticationError("Malformed refresh token.")

        user = await self._repo.get_user_by_id(uid)
        if user is None or not user.is_active:
            raise AuthenticationError("User no longer exists or is inactive.")

        logger.info(f"Token refreshed for user: {user.username}")
        return self._build_token_response(user)

    # -------------------------------------------------------
    # Change Password
    # -------------------------------------------------------

    async def change_password(
        self, user_id: uuid.UUID, current_password: str, new_password: str
    ) -> MessageResponse:
        """
        Allows an authenticated user to change their own password.
        Raises AuthenticationError if current password is wrong.
        """
        user = await self._repo.get_user_by_id(user_id)
        if user is None:
            raise NotFoundError("User not found.")

        if not verify_password(current_password, user.hashed_password):
            raise AuthenticationError("Current password is incorrect.")

        user.hashed_password = hash_password(new_password)
        self._repo._db.add(user)

        logger.info(f"Password changed for user: {user.username}")
        return MessageResponse(message="Password updated successfully.")

    # -------------------------------------------------------
    # Get Current User (for dependencies)
    # -------------------------------------------------------

    async def get_user_by_id(self, user_id: uuid.UUID) -> User:
        """Fetches a user by ID. Used by auth dependency to validate JWT."""
        user = await self._repo.get_user_by_id(user_id)
        if user is None:
            raise AuthenticationError("User not found.")
        if not user.is_active:
            raise AuthenticationError("Account is inactive.")
        return user

    # -------------------------------------------------------
    # Private Helpers
    # -------------------------------------------------------

    async def _resolve_user(self, identifier: str) -> User | None:
        """Tries username first, then email."""
        user = await self._repo.get_user_by_username(identifier)
        if user is None and "@" in identifier:
            user = await self._repo.get_user_by_email(identifier)
        return user

    @staticmethod
    def _build_token_response(user: User) -> TokenResponse:
        return TokenResponse(
            access_token=create_access_token(user.id, user.role),
            refresh_token=create_refresh_token(user.id),
            token_type="bearer",
            expires_in=settings.ACCESS_TOKEN_EXPIRE_MINUTES * 60,
        )

    @staticmethod
    def _build_user_profile(user: User) -> UserProfileResponse:
        return UserProfileResponse(
            id=str(user.id),
            username=user.username,
            email=user.email,
            role=user.role,
            full_name=f"{user.first_name} {user.last_name}",
            is_active=user.is_active,
        )
