"""
SANO Security Utilities
Handles password hashing and JWT token operations.

- Passwords: bcrypt (direct, no passlib — compatible with Python 3.12+)
- Tokens: HS256 JWT via python-jose
- Two token types: access (short-lived) + refresh (long-lived)
"""

from datetime import datetime, timedelta, timezone
from typing import Any
from uuid import UUID

import bcrypt
from jose import JWTError, jwt
from fastapi.security import OAuth2PasswordBearer

from app.core.config import settings

# -------------------------------------------------------
# Password Hashing — bcrypt direct
# -------------------------------------------------------

def hash_password(plain_password: str) -> str:
    """Returns a bcrypt hash of the plain-text password."""
    salt = bcrypt.gensalt()
    hashed = bcrypt.hashpw(plain_password.encode("utf-8"), salt)
    return hashed.decode("utf-8")


def verify_password(plain_password: str, hashed_password: str) -> bool:
    """Returns True if plain_password matches the stored bcrypt hash."""
    return bcrypt.checkpw(
        plain_password.encode("utf-8"),
        hashed_password.encode("utf-8"),
    )


# -------------------------------------------------------
# JWT
# -------------------------------------------------------

# FastAPI OAuth2 scheme — points to the login endpoint
oauth2_scheme = OAuth2PasswordBearer(
    tokenUrl=f"{settings.API_V1_PREFIX}/auth/login"
)


def _create_token(
    subject: str,
    token_type: str,
    expires_delta: timedelta,
    extra_claims: dict[str, Any] | None = None,
) -> str:
    """
    Internal JWT factory.
    subject : user UUID as string
    token_type : "access" | "refresh"
    """
    now = datetime.now(timezone.utc)
    payload: dict[str, Any] = {
        "sub": subject,
        "type": token_type,
        "iat": now,
        "exp": now + expires_delta,
    }
    if extra_claims:
        payload.update(extra_claims)
    return jwt.encode(payload, settings.SECRET_KEY, algorithm=settings.ALGORITHM)


def create_access_token(user_id: UUID, role: str) -> str:
    """
    Creates a short-lived access token (default 30 min).
    Embeds user_id and role so dependencies can extract them without a DB call.
    """
    return _create_token(
        subject=str(user_id),
        token_type="access",
        expires_delta=timedelta(minutes=settings.ACCESS_TOKEN_EXPIRE_MINUTES),
        extra_claims={"role": role},
    )


def create_refresh_token(user_id: UUID) -> str:
    """
    Creates a long-lived refresh token (default 7 days).
    Does NOT embed role — role is re-read from DB on refresh.
    """
    return _create_token(
        subject=str(user_id),
        token_type="refresh",
        expires_delta=timedelta(days=settings.REFRESH_TOKEN_EXPIRE_DAYS),
    )


def decode_access_token(token: str) -> dict[str, Any]:
    """
    Decodes and validates an access token.
    Raises JWTError if the token is invalid, expired, or wrong type.
    """
    payload = jwt.decode(token, settings.SECRET_KEY, algorithms=[settings.ALGORITHM])
    if payload.get("type") != "access":
        raise JWTError("Token type is not 'access'.")
    return payload


def decode_refresh_token(token: str) -> dict[str, Any]:
    """
    Decodes and validates a refresh token.
    Raises JWTError if the token is invalid, expired, or wrong type.
    """
    payload = jwt.decode(token, settings.SECRET_KEY, algorithms=[settings.ALGORITHM])
    if payload.get("type") != "refresh":
        raise JWTError("Token type is not 'refresh'.")
    return payload
