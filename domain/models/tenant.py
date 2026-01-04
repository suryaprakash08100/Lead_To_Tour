import uuid
from datetime import datetime

from sqlalchemy import (
    String,
    Boolean,
    DateTime,
    JSON,
    Index,
)
from sqlalchemy.orm import Mapped, mapped_column

from db.base import Base


class Tenant(Base):
    """
    Represents a single SMB tenant.

    All leads, staff, tours, and configs
    are scoped under a tenant.
    """

    __tablename__ = "tenants"

    # ============================
    # Identifiers
    # ============================

    id: Mapped[str] = mapped_column(
        String(36),
        primary_key=True,
        default=lambda: str(uuid.uuid4()),
    )

    name: Mapped[str] = mapped_column(
        String(255),
        nullable=False,
        unique=True,
    )

    # ============================
    # Operational Status
    # ============================

    is_active: Mapped[bool] = mapped_column(
        Boolean,
        nullable=False,
        default=True,
        index=True,
    )

    # ============================
    # Configuration
    # ============================

    settings: Mapped[dict | None] = mapped_column(
        JSON,
        nullable=True,
    )

    # Example settings (stored as JSON):
    # {
    #   "timezone": "Asia/Kolkata",
    #   "reminder_policy": {
    #       "t24h": true,
    #       "t3h": true,
    #       "t30m": true
    #   },
    #   "max_daily_tours": 50
    # }

    # ============================
    # Audit
    # ============================

    created_at: Mapped[datetime] = mapped_column(
        DateTime(timezone=True),
        default=datetime.utcnow,
        nullable=False,
    )

    updated_at: Mapped[datetime] = mapped_column(
        DateTime(timezone=True),
        default=datetime.utcnow,
        onupdate=datetime.utcnow,
        nullable=False,
    )


# ============================
# Indexes
# ============================

Index("ix_tenant_active", Tenant.is_active)
