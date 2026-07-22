"""
SANO Database Session Management
Configures the async SQLAlchemy engine and session factory.

- Uses asyncpg driver for async PostgreSQL
- Connection pooling configured via settings
- AsyncSessionFactory is injected per request via dependencies.py
"""

from sqlalchemy import text
from sqlalchemy.ext.asyncio import (
    AsyncEngine,
    AsyncSession,
    async_sessionmaker,
    create_async_engine,
)

from app.core.config import settings
from app.core.logger import get_logger

logger = get_logger(__name__)

# -------------------------------------------------------
# Async Engine
# -------------------------------------------------------

engine: AsyncEngine = create_async_engine(
    settings.DATABASE_URL,
    echo=settings.DATABASE_ECHO,
    pool_size=settings.DATABASE_POOL_SIZE,
    max_overflow=settings.DATABASE_MAX_OVERFLOW,
    pool_pre_ping=True,  # Verify connections before using them
)

# -------------------------------------------------------
# Session Factory
# -------------------------------------------------------

AsyncSessionFactory: async_sessionmaker[AsyncSession] = async_sessionmaker(
    bind=engine,
    class_=AsyncSession,
    expire_on_commit=False,  # Prevents lazy-load issues after commit
    autoflush=False,
    autocommit=False,
)


# -------------------------------------------------------
# Database Lifecycle Helpers
# -------------------------------------------------------

async def connect_db() -> None:
    """
    Called on app startup via lifespan.
    Executes a lightweight SELECT 1 to confirm the DB is reachable.
    Raises an exception (crashing startup) if the DB is unreachable.
    """
    async with engine.connect() as conn:
        await conn.execute(text("SELECT 1"))
    logger.info("Database connection established successfully.")


async def disconnect_db() -> None:
    """
    Called on app shutdown via lifespan.
    Disposes the connection pool gracefully.
    """
    await engine.dispose()
    logger.info("Database connection pool disposed.")
