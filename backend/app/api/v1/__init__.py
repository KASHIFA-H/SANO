"""
API v1 Router Registry — All module routers registered here.
"""

from fastapi import APIRouter

from app.modules.auth.router.auth_router import router as auth_router
from app.modules.users.router.users_router import router as users_router
from app.modules.admin.router.dashboard_router import router as dashboard_router
from app.modules.sessions.router.sessions_router import router as sessions_router
from app.modules.monitoring.router.monitoring_router import router as monitoring_router
from app.modules.monitoring.router.context_router import router as context_router
from app.modules.knowledge.router.knowledge_router import router as knowledge_router
from app.modules.intent.router.intent_router import router as intent_router
from app.modules.reasoning.router.resolution_router import router as resolution_router
from app.modules.notifications.router.notifications_router import router as notifications_router
from app.modules.analytics.router.analytics_router import router as analytics_router
from app.modules.websites.router.websites_router import router as websites_router
from app.api.v1.behavior_routes import router as behavior_router

router = APIRouter()

router.include_router(auth_router,           prefix="/auth",          tags=["Authentication"])
router.include_router(users_router,          prefix="/users",         tags=["Users"])
router.include_router(dashboard_router,      prefix="/dashboard",     tags=["Dashboard"])
router.include_router(sessions_router,       prefix="/sessions",      tags=["Sessions"])
router.include_router(monitoring_router,     prefix="/monitoring",    tags=["Monitoring"])
router.include_router(context_router,        prefix="/context",       tags=["Context Processing"])
router.include_router(knowledge_router,      prefix="/knowledge",     tags=["Knowledge Base"])
router.include_router(intent_router,         prefix="/intent",        tags=["Shadow Agent"])
router.include_router(resolution_router,     prefix="/resolution",    tags=["Zero-Query Resolution"])
router.include_router(notifications_router,  prefix="/notifications", tags=["Notifications"])
router.include_router(analytics_router,      prefix="/analytics",     tags=["Admin Analytics"])
router.include_router(websites_router,       prefix="/websites",      tags=["Client Websites"])
router.include_router(behavior_router,       prefix="",               tags=["Behavior & Chatbot"])
