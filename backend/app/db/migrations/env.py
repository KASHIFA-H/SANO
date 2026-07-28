"""
Alembic migrations environment configuration.
Supports async SQLAlchemy engine with asyncpg.

IMPORTANT: Every new model file must be imported here so Alembic
can detect schema changes during autogenerate.
"""

import asyncio
import os
import sys
from logging.config import fileConfig

from sqlalchemy import pool
from sqlalchemy.ext.asyncio import async_engine_from_config, create_async_engine

from alembic import context

# Make sure app/ is on the path when running alembic from backend/
sys.path.insert(0, os.path.join(os.path.dirname(__file__), "..", "..", "..", ".."))

# --- Base (must come first) ---
from app.db.base import SANOBase  # noqa: F401

# --- Import ALL models so Alembic sees them for autogenerate ---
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

# --- Alembic config ---
config = context.config
target_metadata = SANOBase.metadata

# Override sqlalchemy.url from app settings (reads .env)
# configparser treats % as interpolation — escape them with %%
from app.core.config import settings  # noqa: E402
_db_url = settings.DATABASE_URL.replace("%", "%%")
config.set_main_option("sqlalchemy.url", _db_url)

if config.config_file_name is not None:
    fileConfig(config.config_file_name)


def run_migrations_offline() -> None:
    url = config.get_main_option("sqlalchemy.url")
    context.configure(
        url=url,
        target_metadata=target_metadata,
        literal_binds=True,
        dialect_opts={"paramstyle": "named"},
        compare_type=True,
    )
    with context.begin_transaction():
        context.run_migrations()


def do_run_migrations(connection):
    context.configure(
        connection=connection,
        target_metadata=target_metadata,
        compare_type=True,
    )
    with context.begin_transaction():
        context.run_migrations()


async def run_async_migrations() -> None:
    # Use the raw URL directly from settings (bypasses configparser % escaping issue)
    connectable = create_async_engine(
        settings.DATABASE_URL,
        poolclass=pool.NullPool,
    )
    async with connectable.connect() as connection:
        await connection.run_sync(do_run_migrations)
    await connectable.dispose()


def run_migrations_online() -> None:
    asyncio.run(run_async_migrations())


if context.is_offline_mode():
    run_migrations_offline()
else:
    run_migrations_online()
