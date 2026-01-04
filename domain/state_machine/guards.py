from domain.models.leads import Lead
from domain.state_machine.states import LeadState


class StateTransitionError(Exception):
    pass


def ensure_can_transition(
    lead: Lead,
    to_state: LeadState,
):
    """
    Guard conditions that must be true
    before allowing a state transition.
    """

    if lead.status == LeadState.DEAD.value:
        raise StateTransitionError("Cannot transition from DEAD state")

    if to_state == LeadState.TOUR_BOOKED and not lead.intent_score:
        raise StateTransitionError(
            "Cannot book tour without intent score"
        )

    if to_state == LeadState.QUALIFIED and lead.intent_score is None:
        raise StateTransitionError(
            "Cannot qualify lead without intent score"
        )
