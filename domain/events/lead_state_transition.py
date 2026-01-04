import uuid
from datetime import datetime

from sqlalchemy import String, DateTime, JSON, Index
from sqlalchemy.orm import Mapped, mapped_column

from db.base import Base


class LeadStateTransition(Base):
    """
    Immutable log of lead lifecycle transitions.

    This table is append-only.
    """

    __tablename__ = "lead_state_transitions"

    id: Mapped[str] = mapped_column(
        String(36),
        primary_key=True,
        default=lambda: str(uuid.uuid4()),
    )

    lead_id: Mapped[str] = mapped_column(
        String(36),
        nullable=False,
        index=True,
    )

    tenant_id: Mapped[str] = mapped_column(
        String(36),
        nullable=False,
        index=True,
    )

    from_state: Mapped[str] = mapped_column(
        String(32),
        nullable=False,
    )

    to_state: Mapped[str] = mapped_column(
        String(32),
        nullable=False,
    )

    event: Mapped[str] = mapped_column(
        String(64),
        nullable=False,
    )

    # Rename the attribute to avoid conflict
    transition_metadata = mapped_column(
        JSON,
        nullable=True,
    )

    created_at: Mapped[datetime] = mapped_column(
        DateTime(timezone=True),
        default=datetime.utcnow,
        nullable=False,
    )


Index(
    "ix_lead_state_transition_lead_time",
    LeadStateTransition.lead_id,
    LeadStateTransition.created_at,
)
