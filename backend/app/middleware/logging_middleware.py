"""
Logging Middleware
Logs every incoming request and outgoing response.

Captures:
  - HTTP method and path
  - Status code
  - Response time in ms
  - Request ID (from request.state)
  - Client IP

Skips logging for health check endpoint to reduce noise.
"""

import time
from starlette.middleware.base import BaseHTTPMiddleware
from starlette.requests import Request
from starlette.responses import Response

from app.core.logger import get_logger

logger = get_logger("sano.access")

SKIP_PATHS = {"/health", "/docs", "/redoc", "/openapi.json", "/favicon.ico"}


class LoggingMiddleware(BaseHTTPMiddleware):
    async def dispatch(self, request: Request, call_next) -> Response:
        if request.url.path in SKIP_PATHS:
            return await call_next(request)

        start = time.perf_counter()
        request_id = getattr(request.state, "request_id", "-")

        response: Response = await call_next(request)

        duration_ms = round((time.perf_counter() - start) * 1000, 2)

        logger.info(
            f"{request.method} {request.url.path} "
            f"status={response.status_code} "
            f"duration={duration_ms}ms "
            f"request_id={request_id} "
            f"client={request.client.host if request.client else 'unknown'}"
        )
        return response
