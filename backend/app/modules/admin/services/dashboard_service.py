"""
Dashboard Service
Business logic for dashboard summary and configuration.
"""

import json
import uuid
from datetime import datetime, timezone
from typing import Any, Optional

from sqlalchemy.ext.asyncio import AsyncSession

from app.core.config import settings
from app.core.exceptions import AuthorizationError, NotFoundError
from app.core.logger import get_logger
from app.modules.admin.repositories.dashboard_repository import DashboardRepository
from app.modules.admin.schemas.dashboard_schemas import (
    DashboardConfigResponse,
    DashboardSummaryResponse,
    SessionStats,
    SystemStatus,
    UpdateDashboardConfigRequest,
    UserStats,
)
from app.modules.users.models.user import User
from app.modules.users.repositories.user_repository import UserRepository

logger = get_logger(__name__)


class DashboardService:
    def __init__(self, db: AsyncSession) -> None:
        self._dash_repo = DashboardRepository(db)
        self._user_repo = UserRepository(db)

    # -------------------------------------------------------
    # Summary — all roles see session stats;
    # admin + ops_manager also see user stats
    # -------------------------------------------------------

    async def get_summary(self, current_user: User) -> DashboardSummaryResponse:
        # Session stats — available to all roles
        session_stats = SessionStats(
            total_today=await self._dash_repo.count_sessions_today(),
            active_now=await self._dash_repo.count_active_sessions(),
            resolved_today=await self._dash_repo.count_sessions_by_status_today("resolved"),
            escalated_today=await self._dash_repo.count_sessions_by_status_today("escalated"),
            zero_query_today=await self._dash_repo.count_zero_query_today(),
        )

        # User stats — admin and operations_manager only
        user_stats: Optional[UserStats] = None
        if current_user.role in ("admin", "operations_manager"):
            user_stats = UserStats(
                total_users=await self._user_repo.count_total(),
                active_users=await self._user_repo.count_active(),
                admins=await self._user_repo.count_by_role("admin"),
                operations_managers=await self._user_repo.count_by_role("operations_manager"),
                agents=await self._user_repo.count_by_role("agent"),
            )

        system_status = SystemStatus(
            db_connected=True,
            environment=settings.ENVIRONMENT,
            version=settings.APP_VERSION,
        )

        return DashboardSummaryResponse(
            role=current_user.role,
            full_name=f"{current_user.first_name} {current_user.last_name}",
            session_stats=session_stats,
            user_stats=user_stats,
            system_status=system_status,
            retrieved_at=datetime.now(timezone.utc),
        )

    # -------------------------------------------------------
    # Dashboard config — admin only
    # -------------------------------------------------------

    async def get_config(self, admin_id: uuid.UUID) -> DashboardConfigResponse:
        config = await self._dash_repo.get_config_by_admin(admin_id)
        if config is None:
            # Auto-create default config on first access
            config = await self._dash_repo.create_default_config(admin_id)
            logger.info(f"Created default dashboard config for admin {admin_id}")

        return self._to_config_response(config)

    async def update_config(
        self, admin_id: uuid.UUID, data: UpdateDashboardConfigRequest
    ) -> DashboardConfigResponse:
        config = await self._dash_repo.get_config_by_admin(admin_id)
        if config is None:
            config = await self._dash_repo.create_default_config(admin_id)

        updates: dict[str, Any] = {}
        if data.confidence_threshold is not None:
            updates["confidence_threshold"] = data.confidence_threshold
        if data.pii_masking_enabled is not None:
            updates["pii_masking_enabled"] = data.pii_masking_enabled
        if data.pii_masking_rules is not None:
            updates["pii_masking_rules"] = json.dumps(data.pii_masking_rules)
        if data.escalation_trigger_settings is not None:
            updates["escalation_trigger_settings"] = json.dumps(
                data.escalation_trigger_settings
            )
        if data.data_retention_days is not None:
            updates["data_retention_days"] = data.data_retention_days

        await self._dash_repo.update_config(config, **updates)
        logger.info(f"Dashboard config updated by admin {admin_id}")
        return self._to_config_response(config)

    # -------------------------------------------------------
    # Private helper
    # -------------------------------------------------------

    @staticmethod
    def _to_config_response(config) -> DashboardConfigResponse:
        def _try_parse(val):
            if val is None:
                return None
            try:
                return json.loads(val)
            except (json.JSONDecodeError, TypeError):
                return val

        return DashboardConfigResponse(
            id=str(config.id),
            admin_id=str(config.admin_id),
            confidence_threshold=config.confidence_threshold,
            pii_masking_enabled=config.pii_masking_enabled,
            pii_masking_rules=_try_parse(config.pii_masking_rules),
            escalation_trigger_settings=_try_parse(config.escalation_trigger_settings),
            data_retention_days=config.data_retention_days,
            updated_at=config.updated_at,
        )
