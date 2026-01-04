from sqlalchemy.orm import Session

from domain.models.leads import Lead
from domain.state_machine.states import LeadState
from domain.state_machine.transitions import ALLOWED_TRANSITIONS
from domain.state_machine.guards import ensure_can_transition
from db.repositories.lead_repo import LeadRepository
from db.repositories.state_repo import StateRepository


class LeadStateMachine:
    """
    Single authority for lead lifecycle transitions.
    """

    def __init__(self, db: Session):
        self.db = db
        self.lead_repo = LeadRepository(db)
        self.state_repo = StateRepository(db)

    def transition(
        self,
        *,
        lead: Lead,
        to_state: LeadState,
        event: str,
        metadata: dict | None = None,
    ) -> Lead:
        from_state = LeadState(lead.status)

        # 1️⃣ Validate transition path
        if to_state not in ALLOWED_TRANSITIONS[from_state]:
            raise ValueError(
                f"Invalid transition {from_state} → {to_state}"
            )

        # 2️⃣ Guard checks (business rules)
        ensure_can_transition(lead, to_state)

        # 3️⃣ Persist transition log
        self.state_repo.log_transition(
            tenant_id=lead.tenant_id,
            lead_id=lead.id,
            from_state=from_state.value,
            to_state=to_state.value,
            event=event,
            metadata=metadata,
        )

        # 4️⃣ Update lead state
        updated_lead = self.lead_repo.update_status(
            lead=lead,
            new_status=to_state.value,
        )

        return updated_lead
