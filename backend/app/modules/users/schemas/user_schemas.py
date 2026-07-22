"""
User Schemas — Pydantic v2
Request/response models for user profile and user management endpoints.
"""

import uuid
from datetime import datetime
from typing import Optional

from pydantic import BaseModel, EmailStr, Field, field_validator


# -------------------------------------------------------
# Shared base
# -------------------------------------------------------

class UserBase(BaseModel):
    first_name: str = Field(..., min_length=1, max_length=100)
    last_name: str = Field(..., min_length=1, max_length=100)
    email: EmailStr
    phone: Optional[str] = Field(None, max_length=20)
    username: str = Field(..., min_length=3, max_length=100)
    department: Optional[str] = Field(None, max_length=100)
    experience_level: Optional[str] = Field(None, max_length=50)


# -------------------------------------------------------
# Response schemas
# -------------------------------------------------------

class UserResponse(BaseModel):
    """Full user profile returned in API responses."""
    id: str
    first_name: str
    last_name: str
    full_name: str
    email: str
    phone: Optional[str]
    username: str
    role: str
    is_active: bool
    department: Optional[str]
    experience_level: Optional[str]
    last_login_at: Optional[datetime]
    created_at: datetime
    updated_at: datetime

    model_config = {"from_attributes": True}

    @classmethod
    def from_orm(cls, user) -> "UserResponse":
        return cls(
            id=str(user.id),
            first_name=user.first_name,
            last_name=user.last_name,
            full_name=f"{user.first_name} {user.last_name}",
            email=user.email,
            phone=user.phone,
            username=user.username,
            role=user.role,
            is_active=user.is_active,
            department=user.department,
            experience_level=user.experience_level,
            last_login_at=user.last_login_at,
            created_at=user.created_at,
            updated_at=user.updated_at,
        )


class UserSummary(BaseModel):
    """Compact user info used in list views and dashboard."""
    id: str
    full_name: str
    username: str
    email: str
    role: str
    is_active: bool
    department: Optional[str]
    last_login_at: Optional[datetime]

    model_config = {"from_attributes": True}


# -------------------------------------------------------
# Request schemas
# -------------------------------------------------------

class UpdateProfileRequest(BaseModel):
    """Authenticated user updating their own profile (non-sensitive fields only)."""
    first_name: Optional[str] = Field(None, min_length=1, max_length=100)
    last_name: Optional[str] = Field(None, min_length=1, max_length=100)
    phone: Optional[str] = Field(None, max_length=20)
    department: Optional[str] = Field(None, max_length=100)
    experience_level: Optional[str] = Field(None, max_length=50)


class CreateUserRequest(BaseModel):
    """Admin creates a new user (agent or operations_manager)."""
    first_name: str = Field(..., min_length=1, max_length=100)
    last_name: str = Field(..., min_length=1, max_length=100)
    email: EmailStr
    phone: Optional[str] = Field(None, max_length=20)
    username: str = Field(..., min_length=3, max_length=100)
    password: str = Field(..., min_length=8, max_length=128)
    role: str = Field(..., description="admin | operations_manager | agent")
    department: Optional[str] = Field(None, max_length=100)
    experience_level: Optional[str] = Field(None, max_length=50)

    @field_validator("role")
    @classmethod
    def validate_role(cls, v: str) -> str:
        allowed = {"admin", "operations_manager", "agent"}
        if v not in allowed:
            raise ValueError(f"role must be one of: {allowed}")
        return v


class UpdateUserRequest(BaseModel):
    """Admin updating another user's profile or status."""
    first_name: Optional[str] = Field(None, min_length=1, max_length=100)
    last_name: Optional[str] = Field(None, min_length=1, max_length=100)
    phone: Optional[str] = Field(None, max_length=20)
    role: Optional[str] = None
    is_active: Optional[bool] = None
    department: Optional[str] = Field(None, max_length=100)
    experience_level: Optional[str] = Field(None, max_length=50)

    @field_validator("role")
    @classmethod
    def validate_role(cls, v: Optional[str]) -> Optional[str]:
        if v is None:
            return v
        allowed = {"admin", "operations_manager", "agent"}
        if v not in allowed:
            raise ValueError(f"role must be one of: {allowed}")
        return v


class UserListResponse(BaseModel):
    """Paginated list of users."""
    items: list[UserSummary]
    total: int
    page: int
    page_size: int
    total_pages: int
