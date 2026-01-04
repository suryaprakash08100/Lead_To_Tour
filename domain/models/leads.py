import uuid
from datetime import datetime

from sqlalchemy import (
    String,
    DateTime,
    Float,
    Integer,
    Enum,
    Index,
)
from sqlalchemy.orm import Mapped, mapped_column

from db.base import Base


# ============================
# Lead Lifecycle States
# ============================

LEAD_STATES = (
    "NEW",
    "QUALIFYING",
    "QUALIFIED",
    "TOUR_BOOKED",
    "ATTENDED",
    "NO_SHOW",
    "DEAD",
)


class Lead(Base):
    """
    Core Lead entity.

    Represents a single potential customer
    throughout the lead-to-tour lifecycle.
    """

    __tablename__ = "leads"

    # ============================
    # Primary Identifiers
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
    # Contact Information
    # ============================

    name: Mapped[str | None] = mapped_column(
        String(255),
        nullable=True,
    )

    phone: Mapped[str] = mapped_column(
        String(32),
        nullable=False,
    )

    email: Mapped[str | None] = mapped_column(
        String(255),
        nullable=True,
    )

    # ============================
    # Lead Metadata
    # ============================

    source: Mapped[str | None] = mapped_column(
        String(64),
        nullable=True,
        index=True,
    )

    location: Mapped[str | None] = mapped_column(
        String(128),
        nullable=True,
    )

    fitness_goal: Mapped[str | None] = mapped_column(
        String(255),
        nullable=True,
    )
    # ============================
# Scheduling Preferences
# ============================

    preferred_time: Mapped[str | None] = mapped_column(
    String(128),
    nullable=True,
)


    # ============================
    # Qualification
    # ============================

    intent_score: Mapped[float | None] = mapped_column(
        Float,
        nullable=True,
    )

    # ============================
    # Submission Tracking
    # ============================

    submission_count: Mapped[int] = mapped_column(
        Integer,
        default=1,
        nullable=False,
    )

    last_submission_at: Mapped[datetime] = mapped_column(
        DateTime(timezone=True),
        default=datetime.utcnow,
        nullable=False,
    )

    # ============================
    # Lifecycle State
    # ============================

    status: Mapped[str] = mapped_column(
        Enum(*LEAD_STATES, name="lead_status_enum"),
        nullable=False,
        default="NEW",
        index=True,
    )

    # ============================
    # Timestamps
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

Index("ix_leads_phone_tenant", Lead.phone, Lead.tenant_id, unique=True)
