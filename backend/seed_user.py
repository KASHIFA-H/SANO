import asyncio
from sqlalchemy.ext.asyncio import create_async_engine, async_sessionmaker, AsyncSession
from sqlalchemy import select

from app.modules.users.models.user import User
from app.modules.admin.models.dashboard_config import DashboardConfig  # noqa
from app.modules.sessions.models.session import Session  # noqa
from app.modules.sessions.models.message import Message  # noqa
from app.modules.intent.models.intent import Intent  # noqa
from app.modules.reasoning.models.resolution_chunk import resolution_chunks  # noqa
from app.modules.reasoning.models.resolution import Resolution  # noqa
from app.modules.knowledge.models.knowledge_chunk import KnowledgeChunk  # noqa
from app.modules.escalation.models.escalation import Escalation  # noqa
from app.modules.pii.models.pii_masking_record import PIIMaskingRecord  # noqa
from app.modules.integrations.models.integration_record import IntegrationRecord  # noqa
from app.modules.analytics.models.audit_log import AuditLog  # noqa
from app.modules.monitoring.models.behavior_event import BehaviorEvent  # noqa
from app.modules.monitoring.models.session_context import SessionContext  # noqa
from app.modules.knowledge.models.knowledge_document import KnowledgeDocument  # noqa
from app.modules.notifications.models.notification import Notification  # noqa
from app.modules.websites.models.website import Website  # noqa
from app.core.config import settings
from app.core.security import hash_password

engine = create_async_engine(settings.DATABASE_URL)
SessionFactory = async_sessionmaker(bind=engine, class_=AsyncSession, expire_on_commit=False)

async def seed_user():
    async with SessionFactory() as session:
        result = await session.execute(
            select(User).where(User.username == "demo_user")
        )
        existing = result.scalar_one_or_none()

        if existing:
            print("Demo user already exists.")
        else:
            demo_user = User(
                first_name="Demo",
                last_name="User",
                email="user@sano.ai",
                phone=None,
                username="demo_user",
                hashed_password=hash_password("User@1234"),
                role="user",
                is_active=True,
                department="Marketing",
                experience_level="junior",
            )
            session.add(demo_user)
            await session.commit()
            print("Demo user created successfully!")

    await engine.dispose()

asyncio.run(seed_user())
