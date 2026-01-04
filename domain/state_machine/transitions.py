from domain.state_machine.states import LeadState


ALLOWED_TRANSITIONS: dict[LeadState, set[LeadState]] = {
    LeadState.NEW: {
        LeadState.QUALIFYING,
        LeadState.DEAD,
    },
    LeadState.QUALIFYING: {
        LeadState.QUALIFIED,
        LeadState.DEAD,
    },
    LeadState.QUALIFIED: {
        LeadState.TOUR_BOOKED,
        LeadState.DEAD,
    },
    LeadState.TOUR_BOOKED: {
        LeadState.ATTENDED,
        LeadState.NO_SHOW,
    },
    LeadState.NO_SHOW: {
        LeadState.TOUR_BOOKED,
        LeadState.DEAD,
    },
    LeadState.ATTENDED: set(),
    LeadState.DEAD: set(),
}
