from enum import Enum


class LeadState(str, Enum):
    NEW = "NEW"
    QUALIFYING = "QUALIFYING"
    QUALIFIED = "QUALIFIED"
    TOUR_BOOKED = "TOUR_BOOKED"
    ATTENDED = "ATTENDED"
    NO_SHOW = "NO_SHOW"
    DEAD = "DEAD"
