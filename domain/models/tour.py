import uuid
from datetime import datetime

from sqlalchemy import (
    String,
    DateTime,
    Enum,
    ForeignKey,
    Index,
)
from sqlalchemy.orm import Mapped, mapped_column

from db.base import Base


# ============================
# Tour Lifecycle States
# ============================

TOUR_STATES = (
    "BOOKED",
    "ATTENDED",
    "NO_SHOW",
    "CANCELLED",
)


class Tour(Base):
    """
    Represents a scheduled tour / visit.

    A tour is created only after a lead
    is QUALIFIED and a slot is locked.
    """

    __tablename__ = "tours"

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
    # Relations
    # ============================

    lead_id: Mapped[str] = mapped_column(
        String(36),
        ForeignKey("leads.id", ondelete="CASCADE"),
        nullable=False,
        index=True,
    )

    staff_id: Mapped[str] = mapped_column(
        String(36),
        nullable=False,
        index=True,
    )

    # ============================
    # Scheduling
    # ============================

    start_time: Mapped[datetime] = mapped_column(
        DateTime(timezone=True),
        nullable=False,
        index=True,
    )

    end_time: Mapped[datetime] = mapped_column(
        DateTime(timezone=True),
        nullable=False,
    )

    calendar_event_id: Mapped[str | None] = mapped_column(
        String(255),
        nullable=True,
        unique=True,
    )

    # ============================
    # Lifecycle State
    # ============================

    status: Mapped[str] = mapped_column(
        Enum(*TOUR_STATES, name="tour_status_enum"),
        nullable=False,
        default="BOOKED",
        index=True,
    )

    # ============================
    # Idempotency
    # ============================

    booking_key: Mapped[str] = mapped_column(
        String(128),
        nullable=False,
        unique=True,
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
# Indexes (Performance & Safety)
# ============================

Index("ix_tours_lead_tenant", Tour.lead_id, Tour.tenant_id)
Index("ix_tours_staff_time", Tour.staff_id, Tour.start_time)
