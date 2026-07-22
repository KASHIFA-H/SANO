"""
SANO Common Response Models
All API endpoints return one of these standardized response envelopes.

Ensures consistent shape across every module:
  ✓ Success responses  → SANOResponse[T]
  ✓ Paginated lists    → PaginatedResponse[T]
  ✓ Error responses    → SANOErrorResponse (produced by exception handlers)

Usage:
    return SANOResponse.ok(data=user_schema, message="User retrieved.")
    return PaginatedResponse.build(items=users, total=100, page=1, page_size=20)
"""

from typing import Any, Generic, List, Optional, TypeVar
from pydantic import BaseModel

T = TypeVar("T")


class ErrorDetail(BaseModel):
    code: str
    message: str
    detail: Optional[str] = None


class SANOResponse(BaseModel, Generic[T]):
    """Standard success response envelope."""

    success: bool = True
    message: str = "OK"
    data: Optional[T] = None
    request_id: Optional[str] = None

    @classmethod
    def ok(
        cls,
        data: Any = None,
        message: str = "Success",
        request_id: Optional[str] = None,
    ) -> "SANOResponse":
        return cls(success=True, message=message, data=data, request_id=request_id)


class PaginationMeta(BaseModel):
    """Metadata for paginated responses."""

    page: int
    page_size: int
    total: int
    total_pages: int


class PaginatedResponse(BaseModel, Generic[T]):
    """Paginated list response envelope."""

    success: bool = True
    message: str = "OK"
    data: List[T] = []
    meta: PaginationMeta
    request_id: Optional[str] = None

    @classmethod
    def build(
        cls,
        items: List[Any],
        total: int,
        page: int,
        page_size: int,
        message: str = "Success",
        request_id: Optional[str] = None,
    ) -> "PaginatedResponse":
        import math
        total_pages = math.ceil(total / page_size) if page_size > 0 else 0
        return cls(
            success=True,
            message=message,
            data=items,
            meta=PaginationMeta(
                page=page,
                page_size=page_size,
                total=total,
                total_pages=total_pages,
            ),
            request_id=request_id,
        )


class SANOErrorResponse(BaseModel):
    """Standard error response envelope (returned by exception handlers)."""

    success: bool = False
    error: ErrorDetail
    request_id: Optional[str] = None
