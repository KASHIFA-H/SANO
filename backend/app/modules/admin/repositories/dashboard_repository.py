"""
Dashboard Repository
DB queries for dashboard config and session stats.
No business logic.
"""

import uuid
from datetime import date, datetime, timezone
from typing import Optional

from sqlalchemy import func, select
from sqlalchemy.ext.asyncio import AsyncSession

from app.modules.admin.models.dashboard_config import DashboardConfig
from app.modules.sessions.models.session import Session


class DashboardRepository:
    def __init__(self, db: AsyncSession) -> None:
        self._db = db

    # -------------------------------------------------------
    # DashboardConfig CRUD
    # -------------------------------------------------------

    async def get_config_by_admin(self, admin_id: uuid.UUID) -> Optional[DashboardConfig]:
        result = await self._db.execute(
            select(DashboardConfig).where(DashboardConfig.admin_id == admin_id)
        )
        return result.scalar_one_or_none()

    async def create_default_config(self, admin_id: uuid.UUID) -> DashboardConfig:
        """Creates a default config when an admin logs in for the first time."""
        config = DashboardConfig(admin_id=admin_id)
        self._db.add(config)
        await self._db.flush()
        return config

    async def update_config(self, config: DashboardConfig, **fields) -> DashboardConfig:
        for key, value in fields.items():
            if value is not None:
                setattr(config, key, value)
        self._db.add(config)
        return config

    # -------------------------------------------------------
    # Session stats (for dashboard summary)
    # -------------------------------------------------------

    async def count_sessions_today(self) -> int:
        today_start = datetime.combine(date.today(), datetime.min.time()).replace(
            tzinfo=timezone.utc
        )
        result = await self._db.execute(
            select(func.count())
            .select_from(Session)
            .where(Session.start_time >= today_start)
        )
        return result.scalar_one()

    async def count_sessions_by_status_today(self, status: str) -> int:
        today_start = datetime.combine(date.today(), datetime.min.time()).replace(
            tzinfo=timezone.utc
        )
        result = await self._db.execute(
            select(func.count())
            .select_from(Session)
            .where(Session.start_time >= today_start, Session.status == status)
        )
        return result.scalar_one()

    async def count_active_sessions(self) -> int:
        result = await self._db.execute(
            select(func.count())
            .select_from(Session)
            .where(Session.status == "active")
        )
        return result.scalar_one()

    async def count_zero_query_today(self) -> int:
        today_start = datetime.combine(date.today(), datetime.min.time()).replace(
            tzinfo=timezone.utc
        )
        result = await self._db.execute(
            select(func.count())
            .select_from(Session)
            .where(
                Session.start_time >= today_start,
                Session.zero_query_triggered == True,  # noqa: E712
            )
        )
        return result.scalar_one()
