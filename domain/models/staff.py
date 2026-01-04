import uuid
from datetime import datetime

from sqlalchemy import (
    String,
    Boolean,
    Integer,
    DateTime,
    Index,
)
from sqlalchemy.orm import Mapped, mapped_column

from db.base import Base


class Staff(Base):
    """
    Represents a staff member who can conduct tours.

    Staff availability is derived from:
    - Calendar (Google Calendar)
    - Capacity rules
    - Location assignment
    """

    __tablename__ = "staff"

    # ============================
    # Identifiers
    # ============================

    id: Mapped[str] = mapped_column(
        String(36),
        primary_key=True,
        default=lambda: str(uuid.uuid4()),
    )

    tenant_id: Mapped[str] = mapped_column(
        String(36),
        nullable=False,
        index=True,
    )

    # ============================
    # Staff Profile
    # ============================

    name: Mapped[str] = mapped_column(
        String(255),
        nullable=False,
    )

    email: Mapped[str] = mapped_column(
        String(255),
        nullable=False,
        index=True,
    )

    phone: Mapped[str | None] = mapped_column(
        String(32),
        nullable=True,
    )

    # ============================
    # Availability & Scheduling
    # ============================

    calendar_id: Mapped[str] = mapped_column(
        String(255),
        nullable=False,
        unique=True,
    )

    location: Mapped[str] = mapped_column(
        String(128),
        nullable=False,
        index=True,
    )

    max_tours_per_hour: Mapped[int] = mapped_column(
        Integer,
        nullable=False,
        default=1,
    )

    is_active: Mapped[bool] = mapped_column(
        Boolean,
        nullable=False,
        default=True,
        index=True,
    )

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
# Indexes (Performance)
# ============================

Index("ix_staff_tenant_location", Staff.tenant_id, Staff.location)
