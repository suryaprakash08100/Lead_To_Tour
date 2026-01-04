from datetime import datetime, timezone
from typing import Optional

from services.sheets.google_sheets import GoogleSheetsClient


class LeadLogger:
    """
    Business-level logger for lead lifecycle events.
    
    Schema (must match Google Sheet headers):
    A: Created At | B: Tenant ID | C: Lead ID | D: Name | E: Phone
    F: Email | G: Location | H: Fitness Goal | I: Preferred Time
    J: Source | K: Status | L: Intent Score | M: Tour Start | N: Tour End
    """

    def __init__(self):
        self.client = GoogleSheetsClient()

    def _now(self) -> str:
        return datetime.now(timezone.utc).isoformat()

    def log_lead_created(
        self,
        *,
        tenant_id: str,
        lead_id: str,
        name: Optional[str],
        phone: str,
        email: Optional[str] = None,
        location: Optional[str] = None,
        fitness_goal: Optional[str] = None,
        preferred_time: Optional[str] = None,
        source: Optional[str] = None,
        status: str = "NEW",
    ):
        row = [
            self._now(), tenant_id, lead_id, name or "", phone,
            email or "", location or "", fitness_goal or "",
            preferred_time or "", source or "", status, "", "", ""
        ]
        self.client.append_row(row)

    def log_lead_qualified(self, *, lead_id: str, intent_score: float):
        row = [
            self._now(), "", lead_id, "", "", "", "", "", "",
            "", "QUALIFIED", str(intent_score), "", ""
        ]
        self.client.append_row(row)

    def log_tour_booked(self, *, lead_id: str, tour_id: str, start_time: str, end_time: str):
        row = [
            self._now(), "", lead_id, "", "", "", "", "", "",
            "", "TOUR_BOOKED", "", start_time, end_time
        ]
        self.client.append_row(row)

    def log_no_show(self, *, lead_id: str):
        row = [
            self._now(), "", lead_id, "", "", "", "", "", "",
            "", "NO_SHOW", "", "", ""
        ]
        self.client.append_row(row)

    def log_attended(self, *, lead_id: str):
        row = [
            self._now(), "", lead_id, "", "", "", "", "", "",
            "", "ATTENDED", "", "", ""
        ]
        self.client.append_row(row)