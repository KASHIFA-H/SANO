"""
User Model
Represents admins, operations managers, and human agents.
Maps to the Admin/Agent entity from the SRS.

Roles:
  - admin             → full system access
  - operations_manager → monitoring & reporting
  - agent             → handles escalated sessions
"""

import uuid
from datetime import datetime

from sqlalchemy import Boolean, DateTime, String
from sqlalchemy.dialects.postgresql import UUID
from sqlalchemy.orm import Mapped, mapped_column, relationship

from app.db.base import SANOBase


class User(SANOBase):
    __tablename__ = "users"

    # --- Identity ---
    first_name: Mapped[str] = mapped_column(String(100), nullable=False)
    last_name: Mapped[str] = mapped_column(String(100), nullable=False)
    email: Mapped[str] = mapped_column(
        String(150), nullable=False, unique=True, index=True
    )
    phone: Mapped[str | None] = mapped_column(String(20), nullable=True)
    username: Mapped[str] = mapped_column(
        String(100), nullable=False, unique=True, index=True
    )

    # --- Auth ---
    hashed_password: Mapped[str] = mapped_column(String(255), nullable=False)

    # --- Role & Status ---
    role: Mapped[str] = mapped_column(
        String(30), nullable=False, index=True
    )  # admin | operations_manager | agent
    is_active: Mapped[bool] = mapped_column(Boolean, nullable=False, default=True)

    # --- Activity ---
    last_login_at: Mapped[datetime | None] = mapped_column(
        DateTime(timezone=True), nullable=True
    )
    department: Mapped[str | None] = mapped_column(String(100), nullable=True)
    experience_level: Mapped[str | None] = mapped_column(
        String(50), nullable=True
    )  # junior | mid | senior

    # --- Relationships ---
    escalations: Mapped[list["Escalation"]] = relationship(  # type: ignore[name-defined]
        "Escalation", back_populates="agent", lazy="noload"
    )
    dashboard_config: Mapped["DashboardConfig | None"] = relationship(  # type: ignore[name-defined]
        "DashboardConfig", back_populates="admin", uselist=False, lazy="noload"
    )
    audit_logs: Mapped[list["AuditLog"]] = relationship(  # type: ignore[name-defined]
        "AuditLog", back_populates="user", lazy="noload"
    )
