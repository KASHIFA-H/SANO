"""
Dashboard Schemas — Pydantic v2
Response models for the dashboard summary and configuration endpoints.
"""

import uuid
from datetime import datetime
from typing import Any, Optional

from pydantic import BaseModel, Field


# -------------------------------------------------------
# Dashboard summary metrics
# -------------------------------------------------------

class SessionStats(BaseModel):
    """Live session counts from the sessions table."""
    total_today: int = 0
    active_now: int = 0
    resolved_today: int = 0
    escalated_today: int = 0
    zero_query_today: int = 0


class UserStats(BaseModel):
    """User counts — visible to admins only."""
    total_users: int = 0
    active_users: int = 0
    admins: int = 0
    operations_managers: int = 0
    agents: int = 0


class SystemStatus(BaseModel):
    """System health indicators."""
    db_connected: bool = True
    environment: str
    version: str


class DashboardSummaryResponse(BaseModel):
    """
    Full dashboard data payload.
    session_stats available to all roles.
    user_stats available to admin + operations_manager only (None for agents).
    """
    role: str
    full_name: str
    session_stats: SessionStats
    user_stats: Optional[UserStats] = None
    system_status: SystemStatus
    retrieved_at: datetime


# -------------------------------------------------------
# Dashboard configuration
# -------------------------------------------------------

class DashboardConfigResponse(BaseModel):
    """Returns the current dashboard configuration for the authenticated admin."""
    id: str
    admin_id: str
    confidence_threshold: float
    pii_masking_enabled: bool
    pii_masking_rules: Optional[Any] = None       # parsed JSON or None
    escalation_trigger_settings: Optional[Any] = None  # parsed JSON or None
    data_retention_days: int
    updated_at: datetime

    model_config = {"from_attributes": True}


class UpdateDashboardConfigRequest(BaseModel):
    """Admin updating system configuration settings."""
    confidence_threshold: Optional[float] = Field(None, ge=0.0, le=1.0)
    pii_masking_enabled: Optional[bool] = None
    pii_masking_rules: Optional[Any] = None
    escalation_trigger_settings: Optional[Any] = None
    data_retention_days: Optional[int] = Field(None, ge=1, le=3650)
