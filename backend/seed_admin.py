"""
Seed script — creates a default admin user for testing.
Run once: python seed_admin.py

Credentials created:
  username : sano_admin
  email    : admin@sano.ai
  password : Admin@1234
  role     : admin
"""

import asyncio
from sqlalchemy.ext.asyncio import create_async_engine, async_sessionmaker, AsyncSession
from sqlalchemy import select

# Import ALL models so SQLAlchemy can resolve all relationships
from app.modules.users.models.user import User  # noqa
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


async def seed():
    async with SessionFactory() as session:
        # Check if admin already exists
        result = await session.execute(
            select(User).where(User.username == "sano_admin")
        )
        existing = result.scalar_one_or_none()

        if existing:
            print("Admin user already exists — skipping seed.")
        else:
            admin = User(
                first_name="SANO",
                last_name="Admin",
                email="admin@sano.ai",
                phone=None,
                username="sano_admin",
                hashed_password=hash_password("Admin@1234"),
                role="admin",
                is_active=True,
                department="Engineering",
                experience_level="senior",
            )
            session.add(admin)
            await session.commit()
            print(f"Admin user created:")
            print(f"  username : sano_admin")
            print(f"  email    : admin@sano.ai")
            print(f"  password : Admin@1234")
            print(f"  role     : admin")
            print(f"  id       : {admin.id}")

    await engine.dispose()


asyncio.run(seed())
