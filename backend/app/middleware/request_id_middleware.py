"""
Request ID Middleware
Attaches a unique request_id to every incoming request.

- Checks for X-Request-ID header from the client
- Generates a new UUID if none is provided
- Stores it in request.state.request_id
- Echoes it back in the response headers

This enables end-to-end request tracing across logs.
"""

import uuid
from starlette.middleware.base import BaseHTTPMiddleware
from starlette.requests import Request
from starlette.responses import Response


class RequestIDMiddleware(BaseHTTPMiddleware):
    async def dispatch(self, request: Request, call_next) -> Response:
        request_id = request.headers.get("X-Request-ID") or str(uuid.uuid4())
        request.state.request_id = request_id

        response: Response = await call_next(request)
        response.headers["X-Request-ID"] = request_id
        return response
