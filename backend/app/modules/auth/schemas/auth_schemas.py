"""
Auth Schemas
Pydantic v2 models for authentication request/response payloads.
"""

from pydantic import BaseModel, EmailStr, Field, field_validator


# -------------------------------------------------------
# Requests
# -------------------------------------------------------

class LoginRequest(BaseModel):
    """
    Accepts username OR email + password.
    The service layer resolves which field was provided.
    """
    username: str = Field(
        ...,
        min_length=3,
        max_length=150,
        description="Username or email address",
        examples=["admin@sano.ai"],
    )
    password: str = Field(
        ...,
        min_length=6,
        max_length=128,
        description="Account password",
        examples=["SecurePass123"],
    )


class SignupRequest(BaseModel):
    """Payload for creating a new user account."""
    name: str = Field(..., min_length=2, max_length=100, description="Full Name")
    email: EmailStr = Field(..., description="Email address")
    password: str = Field(..., min_length=8, max_length=128, description="Account password")


class RefreshTokenRequest(BaseModel):
    """Carries the refresh token to obtain a new access token."""
    refresh_token: str = Field(..., description="Valid refresh token")


class ChangePasswordRequest(BaseModel):
    """Used by authenticated users to change their own password."""
    current_password: str = Field(..., min_length=6, max_length=128)
    new_password: str = Field(..., min_length=8, max_length=128)
    confirm_password: str = Field(..., min_length=8, max_length=128)

    @field_validator("confirm_password")
    @classmethod
    def passwords_must_match(cls, v: str, info) -> str:
        if "new_password" in info.data and v != info.data["new_password"]:
            raise ValueError("new_password and confirm_password do not match.")
        return v


# -------------------------------------------------------
# Responses
# -------------------------------------------------------

class TokenResponse(BaseModel):
    """Returned on successful login or token refresh."""
    access_token: str
    refresh_token: str
    token_type: str = "bearer"
    expires_in: int  # access token TTL in seconds


class UserProfileResponse(BaseModel):
    """Minimal user info embedded in auth responses."""
    id: str
    username: str
    email: str
    role: str
    full_name: str
    is_active: bool

    model_config = {"from_attributes": True}


class LoginResponse(BaseModel):
    """Full response returned on successful login."""
    tokens: TokenResponse
    user: UserProfileResponse


class MessageResponse(BaseModel):
    """Generic message response (e.g., logout confirmation)."""
    message: str
