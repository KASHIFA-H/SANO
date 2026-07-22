"""
Pytest configuration and shared fixtures.
All test modules share fixtures defined here.
"""

import pytest
from httpx import AsyncClient, ASGITransport
from sqlalchemy.ext.asyncio import create_async_engine, async_sessionmaker, AsyncSession

from app.core.config import settings
from app.db.base import SANOBase
from main import app


# -------------------------------------------------------
# Test Database
# -------------------------------------------------------

TEST_DATABASE_URL = "postgresql+asyncpg://postgres:password@localhost:5432/sano_test_db"

test_engine = create_async_engine(TEST_DATABASE_URL, echo=False)
TestSessionFactory = async_sessionmaker(
    bind=test_engine, class_=AsyncSession, expire_on_commit=False
)


@pytest.fixture(scope="session")
async def setup_test_db():
    """Create all tables before tests, drop after."""
    async with test_engine.begin() as conn:
        await conn.run_sync(SANOBase.metadata.create_all)
    yield
    async with test_engine.begin() as conn:
        await conn.run_sync(SANOBase.metadata.drop_all)


@pytest.fixture
async def db_session(setup_test_db):
    """Provides a clean DB session per test, rolled back after."""
    async with TestSessionFactory() as session:
        yield session
        await session.rollback()


@pytest.fixture
async def client():
    """Async HTTP client for API endpoint testing."""
    async with AsyncClient(
        transport=ASGITransport(app=app), base_url="http://test"
    ) as ac:
        yield ac
