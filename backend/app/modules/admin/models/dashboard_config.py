"""
DashboardConfig Model
Stores per-admin system configuration settings.
One config record per admin user.

Fields directly from the SRS Dashboard Configuration entity.
"""

import uuid
from datetime import datetime

from sqlalchemy import Boolean, Float, ForeignKey, Integer, String, Text
from sqlalchemy.dialects.postgresql import UUID
from sqlalchemy.orm import Mapped, mapped_column, relationship

from app.db.base import SANOBase


class DashboardConfig(SANOBase):
    __tablename__ = "dashboard_configs"

    # --- FK to admin user ---
    admin_id: Mapped[uuid.UUID] = mapped_column(
        UUID(as_uuid=True),
        ForeignKey("users.id", ondelete="CASCADE"),
        nullable=False,
        unique=True,  # one config per admin
        index=True,
    )

    # --- AI / Intent settings ---
    confidence_threshold: Mapped[float] = mapped_column(
        Float, nullable=False, default=0.75
    )

    # --- PII ---
    pii_masking_enabled: Mapped[bool] = mapped_column(
        Boolean, nullable=False, default=True
    )
    pii_masking_rules: Mapped[str | None] = mapped_column(
        Text, nullable=True
    )  # JSON string of custom masking rules

    # --- Escalation ---
    escalation_trigger_settings: Mapped[str | None] = mapped_column(
        Text, nullable=True
    )  # JSON string

    # --- Data retention ---
    data_retention_days: Mapped[int] = mapped_column(
        Integer, nullable=False, default=90
    )

    # --- Relationship ---
    admin: Mapped["User"] = relationship(  # type: ignore[name-defined]
        "User", back_populates="dashboard_config"
    )
