from typing import List, Optional

from sqlalchemy.orm import Session
from sqlalchemy import select

from domain.events.lead_state_transition import LeadStateTransition


class StateRepository:
    """
    Repository for lead state transition logging.

    This repository is APPEND-ONLY.
    No updates. No deletes.
    """

    def __init__(self, db: Session):
        self.db = db

    # ============================
    # Write (append-only)
    # ============================

    def log_transition(
        self,
        *,
        tenant_id: str,
        lead_id: str,
        from_state: str,
        to_state: str,
        event: str,
        metadata: Optional[dict] = None,
    ) -> LeadStateTransition:
        """
        Persist a lead state transition.

        This method must be called
        every time a lead changes state.
        """
        transition = LeadStateTransition(
            tenant_id=tenant_id,
            lead_id=lead_id,
            from_state=from_state,
            to_state=to_state,
            event=event,
            metadata=metadata,
        )

        self.db.add(transition)
        self.db.commit()
        self.db.refresh(transition)

        return transition

    # ============================
    # Read
    # ============================

    def get_transitions_for_lead(
        self,
        *,
        lead_id: str,
        tenant_id: str,
    ) -> List[LeadStateTransition]:
        stmt = (
            select(LeadStateTransition)
            .where(LeadStateTransition.lead_id == lead_id)
            .where(LeadStateTransition.tenant_id == tenant_id)
            .order_by(LeadStateTransition.created_at.asc())
        )

        return list(self.db.execute(stmt).scalars())
