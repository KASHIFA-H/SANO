"""
SANO Dependency Injection
Central registry for all FastAPI Depends() dependencies.

Includes:
  - get_db()              → async DB session per request
  - PaginationParams      → page / page_size query params
  - get_current_user()    → validates JWT, returns User
  - require_roles()       → role-based access control factory
  - require_admin()       → shortcut: admin only
  - require_agent()       → shortcut: agent or admin
  - require_manager()     → shortcut: operations_manager or admin
"""

import uuid
from typing import AsyncGenerator

from fastapi import Depends, Request
from jose import JWTError
from sqlalchemy.ext.asyncio import AsyncSession

from app.core.exceptions import AuthenticationError, AuthorizationError
from app.core.logger import get_logger
from app.core.security import decode_access_token, oauth2_scheme
from app.db.session import AsyncSessionFactory

logger = get_logger(__name__)


# -------------------------------------------------------
# Database Session
# -------------------------------------------------------

async def get_db() -> AsyncGenerator[AsyncSession, None]:
    """
    Yields an async DB session per request.
    Commits on clean exit, rolls back on exception.
    Usage: db: AsyncSession = Depends(get_db)
    """
    async with AsyncSessionFactory() as session:
        try:
            yield session
            await session.commit()
        except Exception:
            await session.rollback()
            raise
        finally:
            await session.close()


# -------------------------------------------------------
# Pagination
# -------------------------------------------------------

class PaginationParams:
    """
    Standard pagination query params.
    Usage: p: PaginationParams = Depends()
    """
    def __init__(self, page: int = 1, page_size: int = 20):
        self.page = max(1, page)
        self.page_size = min(max(1, page_size), 100)
        self.offset = (self.page - 1) * self.page_size


# -------------------------------------------------------
# JWT Authentication — get_current_user
# -------------------------------------------------------

async def get_current_user(
    token: str = Depends(oauth2_scheme),
    db: AsyncSession = Depends(get_db),
):
    """
    Validates the Bearer JWT token from the Authorization header.
    Returns the authenticated User ORM object.
    Raises AuthenticationError (401) if token is invalid/expired/user not found.

    Usage: current_user = Depends(get_current_user)
    """
    # Decode and validate token
    try:
        payload = decode_access_token(token)
    except JWTError as e:
        raise AuthenticationError(f"Invalid or expired token: {str(e)}")

    user_id_str: str | None = payload.get("sub")
    if not user_id_str:
        raise AuthenticationError("Token missing subject claim.")

    try:
        user_id = uuid.UUID(user_id_str)
    except ValueError:
        raise AuthenticationError("Malformed token subject.")

    # Lazy import to avoid circular dependency
    from app.modules.auth.services.auth_service import AuthService
    service = AuthService(db)
    return await service.get_user_by_id(user_id)


# -------------------------------------------------------
# Role-Based Access Control
# -------------------------------------------------------

def require_roles(*allowed_roles: str):
    """
    Dependency factory — restricts endpoint access to specific roles.

    Usage:
        @router.get("/admin-only")
        async def admin_endpoint(user = Depends(require_roles("admin"))):
            ...
    """
    async def _check_role(current_user=Depends(get_current_user)):
        if current_user.role not in allowed_roles:
            raise AuthorizationError(
                f"Role '{current_user.role}' is not permitted. "
                f"Required: {list(allowed_roles)}"
            )
        return current_user
    return _check_role


# Convenience shortcuts
require_admin = require_roles("admin")
require_agent = require_roles("admin", "agent")
require_manager = require_roles("admin", "operations_manager")
require_any_staff = require_roles("admin", "operations_manager", "agent")
