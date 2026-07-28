"""
SANO - Sentience-Aware Neural Orchestrator
Main application entry point.

This file initializes the FastAPI application, registers middleware,
mounts routers, and configures application-level settings.
Business logic lives in app/api/v1/routers/.
"""

from contextlib import asynccontextmanager

from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware

from app.core.config import settings
from app.core.logger import configure_root_logger, get_logger
from app.core.exceptions import register_exception_handlers
from app.api.v1 import router as api_v1_router
from app.middleware.logging_middleware import LoggingMiddleware
from app.middleware.request_id_middleware import RequestIDMiddleware
from app.db.session import connect_db, disconnect_db

# --- Import ALL models at startup so SQLAlchemy resolves all relationships ---
from app.modules.users.models.user import User  # noqa: F401
from app.modules.admin.models.dashboard_config import DashboardConfig  # noqa: F401
from app.modules.sessions.models.session import Session  # noqa: F401
from app.modules.sessions.models.message import Message  # noqa: F401
from app.modules.intent.models.intent import Intent  # noqa: F401
from app.modules.reasoning.models.resolution_chunk import resolution_chunks  # noqa: F401
from app.modules.reasoning.models.resolution import Resolution  # noqa: F401
from app.modules.knowledge.models.knowledge_chunk import KnowledgeChunk  # noqa: F401
from app.modules.escalation.models.escalation import Escalation  # noqa: F401
from app.modules.pii.models.pii_masking_record import PIIMaskingRecord  # noqa: F401
from app.modules.integrations.models.integration_record import IntegrationRecord  # noqa: F401
from app.modules.analytics.models.audit_log import AuditLog  # noqa: F401
from app.modules.monitoring.models.behavior_event import BehaviorEvent  # noqa: F401
from app.modules.monitoring.models.session_context import SessionContext  # noqa: F401
from app.modules.knowledge.models.knowledge_document import KnowledgeDocument  # noqa: F401
from app.modules.notifications.models.notification import Notification  # noqa: F401
from app.modules.websites.models.website import Website  # noqa: F401

# Configure root logger immediately at import time
configure_root_logger()
logger = get_logger(__name__)


# -------------------------------------------------------
# Lifespan — startup & shutdown events
# -------------------------------------------------------

@asynccontextmanager
async def lifespan(application: FastAPI):
    """
    Manages application startup and shutdown lifecycle.
    - Startup:  verify DB connection, log boot message
    - Shutdown: dispose DB connection pool
    """
    logger.info(f"Starting {settings.APP_NAME} v{settings.APP_VERSION} [{settings.ENVIRONMENT}]")
    try:
        await connect_db()
    except Exception as exc:
        # In development, allow startup without a live DB so the server
        # remains accessible for health checks and Swagger exploration.
        # In production this will still crash fast (correct behaviour).
        if settings.is_production:
            raise
        logger.warning(f"Database not reachable at startup (dev mode): {exc}")
        logger.warning("Server starting without DB — API docs and health check are still available.")
    yield
    logger.info(f"Shutting down {settings.APP_NAME}...")
    await disconnect_db()


# -------------------------------------------------------
# Application Factory
# -------------------------------------------------------

def create_application() -> FastAPI:
    """
    Creates and fully configures the FastAPI instance.
    All middleware, exception handlers, and routers are registered here.
    """
    application = FastAPI(
        title=settings.APP_NAME,
        version=settings.APP_VERSION,
        description=settings.APP_DESCRIPTION,
        docs_url="/docs",
        redoc_url="/redoc",
        openapi_url="/openapi.json",
        lifespan=lifespan,
    )

    # --- Middleware (registered outermost-first) ---
    application.add_middleware(RequestIDMiddleware)
    application.add_middleware(LoggingMiddleware)
    application.add_middleware(
        CORSMiddleware,
        allow_origins=settings.CORS_ORIGINS,
        allow_credentials=True,
        allow_methods=["*"],
        allow_headers=["*"],
    )

    # --- Global exception handlers ---
    register_exception_handlers(application)

    # --- API routers ---
    application.include_router(api_v1_router, prefix=settings.API_V1_PREFIX)

    # --- Health check (no auth, no DB required) ---
    @application.get("/health", tags=["Health"], summary="Service health check")
    async def health_check():
        return {
            "status": "ok",
            "service": settings.APP_NAME,
            "version": settings.APP_VERSION,
            "environment": settings.ENVIRONMENT,
        }

    return application


app = create_application()

