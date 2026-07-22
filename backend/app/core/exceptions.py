"""
SANO Exception Handling Strategy
Defines all custom exceptions and global exception handlers.

Hierarchy:
  SANOBaseException
    ├── NotFoundError          (404)
    ├── ValidationError        (422)
    ├── AuthenticationError    (401)
    ├── AuthorizationError     (403)
    ├── ConflictError          (409)
    ├── ServiceUnavailableError(503)
    ├── ExternalAPIError       (502)
    └── InternalServerError    (500)

All exceptions produce a consistent JSON response via SANOErrorResponse.
"""

from fastapi import FastAPI, Request, status
from fastapi.responses import JSONResponse
from app.core.logger import get_logger

logger = get_logger(__name__)


# -------------------------------------------------------
# Base Exception
# -------------------------------------------------------

class SANOBaseException(Exception):
    """Base for all SANO application exceptions."""

    status_code: int = status.HTTP_500_INTERNAL_SERVER_ERROR
    error_code: str = "INTERNAL_ERROR"
    message: str = "An unexpected error occurred."

    def __init__(self, message: str | None = None, detail: str | None = None):
        self.message = message or self.__class__.message
        self.detail = detail
        super().__init__(self.message)


# -------------------------------------------------------
# Domain Exceptions
# -------------------------------------------------------

class NotFoundError(SANOBaseException):
    status_code = status.HTTP_404_NOT_FOUND
    error_code = "NOT_FOUND"
    message = "The requested resource was not found."


class ValidationError(SANOBaseException):
    status_code = 422
    error_code = "VALIDATION_ERROR"
    message = "Input validation failed."


class AuthenticationError(SANOBaseException):
    status_code = status.HTTP_401_UNAUTHORIZED
    error_code = "AUTHENTICATION_FAILED"
    message = "Authentication credentials are invalid or missing."


class AuthorizationError(SANOBaseException):
    status_code = status.HTTP_403_FORBIDDEN
    error_code = "FORBIDDEN"
    message = "You do not have permission to perform this action."


class ConflictError(SANOBaseException):
    status_code = status.HTTP_409_CONFLICT
    error_code = "CONFLICT"
    message = "A conflict occurred with the current state of the resource."


class ServiceUnavailableError(SANOBaseException):
    status_code = status.HTTP_503_SERVICE_UNAVAILABLE
    error_code = "SERVICE_UNAVAILABLE"
    message = "The service is temporarily unavailable."


class ExternalAPIError(SANOBaseException):
    status_code = status.HTTP_502_BAD_GATEWAY
    error_code = "EXTERNAL_API_ERROR"
    message = "An external API call failed."


class InternalServerError(SANOBaseException):
    status_code = status.HTTP_500_INTERNAL_SERVER_ERROR
    error_code = "INTERNAL_SERVER_ERROR"
    message = "An internal server error occurred."


# -------------------------------------------------------
# Error Response Builder
# -------------------------------------------------------

def _build_error_response(
    status_code: int,
    error_code: str,
    message: str,
    detail: str | None = None,
    request_id: str | None = None,
) -> dict:
    return {
        "success": False,
        "error": {
            "code": error_code,
            "message": message,
            "detail": detail,
        },
        "request_id": request_id,
    }


# -------------------------------------------------------
# Exception Handlers Registration
# -------------------------------------------------------

def register_exception_handlers(app: FastAPI) -> None:
    """Register all exception handlers on the FastAPI app."""

    from fastapi import Request as _Request
    from fastapi.exceptions import HTTPException as _HTTPException

    @app.exception_handler(SANOBaseException)
    async def sano_exception_handler(request: Request, exc: SANOBaseException):
        request_id = getattr(request.state, "request_id", None)
        logger.warning(
            f"[{exc.error_code}] {exc.message} | path={request.url.path} | request_id={request_id}"
        )
        return JSONResponse(
            status_code=exc.status_code,
            content=_build_error_response(
                exc.status_code, exc.error_code, exc.message, exc.detail, request_id
            ),
        )

    @app.exception_handler(_HTTPException)
    async def http_exception_handler(request: _Request, exc: _HTTPException):
        """
        Override FastAPI/Starlette's default HTTPException handler
        so 401/403 from OAuth2PasswordBearer return SANO's JSON envelope.
        """
        request_id = getattr(request.state, "request_id", None)
        error_code = {
            401: "AUTHENTICATION_FAILED",
            403: "FORBIDDEN",
            404: "NOT_FOUND",
            405: "METHOD_NOT_ALLOWED",
        }.get(exc.status_code, "HTTP_ERROR")
        headers = getattr(exc, "headers", None)
        return JSONResponse(
            status_code=exc.status_code,
            headers=headers,
            content=_build_error_response(
                exc.status_code, error_code, str(exc.detail), None, request_id
            ),
        )

    @app.exception_handler(Exception)
    async def unhandled_exception_handler(request: Request, exc: Exception):
        request_id = getattr(request.state, "request_id", None)
        logger.exception(f"Unhandled exception | path={request.url.path} | request_id={request_id}")
        return JSONResponse(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            content=_build_error_response(
                500, "INTERNAL_SERVER_ERROR", "An unexpected error occurred.", str(exc), request_id
            ),
        )
