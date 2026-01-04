from __future__ import annotations

from datetime import datetime, timedelta, timezone
from typing import List, Dict

from services.calendar.google_calendar import GoogleCalendarClient
from services.calendar.rules import CalendarRules
from settings import get_settings


settings = get_settings()


class CalendarAvailabilityService:
    """
    Service to fetch available time slots from Google Calendar.

    Responsibilities:
    - Query Google Free/Busy API
    - Apply business rules (duration, buffer, working hours)
    - Return concrete available slots

    This service does NOT:
    - Decide which slot to book
    - Create calendar events
    - Use LLMs
    """

    def __init__(self):
        self.calendar_id = settings.google_calendar_id

        self.tour_duration = timedelta(
            minutes=CalendarRules.tour_duration_minutes()
        )
        self.buffer = timedelta(
            minutes=CalendarRules.buffer_minutes()
        )

        self.working_hours = CalendarRules.working_hours()

        self.client = GoogleCalendarClient()
        self.service = self.client.get_service()

    # ============================
    # Public API
    # ============================

    def get_available_slots(
        self,
        start: datetime,
        end: datetime,
    ) -> List[Dict[str, datetime]]:
        """
        Return available slots between start and end.

        Args:
            start: range start (UTC)
            end: range end (UTC)

        Returns:
            List of slots:
            [
              {"start": datetime, "end": datetime}
            ]
        """

        start, end = self._apply_working_hours(start, end)

        busy_periods = self._fetch_busy_periods(start, end)

        return self._compute_free_slots(start, end, busy_periods)

    # ============================
    # Google Free/Busy
    # ============================

    def _fetch_busy_periods(
        self,
        start: datetime,
        end: datetime,
    ) -> List[Dict[str, datetime]]:
        """
        Call Google Calendar freeBusy API.
        """

        body = {
            "timeMin": start.isoformat(),
            "timeMax": end.isoformat(),
            "items": [{"id": self.calendar_id}],
        }

        response = self.service.freebusy().query(body=body).execute()

        busy = response["calendars"][self.calendar_id]["busy"]

        return [
            {
                "start": datetime.fromisoformat(b["start"]),
                "end": datetime.fromisoformat(b["end"]),
            }
            for b in busy
        ]

    # ============================
    # Slot Computation
    # ============================

    def _compute_free_slots(
        self,
        start: datetime,
        end: datetime,
        busy_periods: List[Dict[str, datetime]],
    ) -> List[Dict[str, datetime]]:
        """
        Compute free slots considering duration and buffers.
        """

        slots: List[Dict[str, datetime]] = []
        cursor = start

        for busy in busy_periods:
            busy_start = busy["start"] - self.buffer
            busy_end = busy["end"] + self.buffer

            if cursor + self.tour_duration <= busy_start:
                slots.append(
                    {
                        "start": cursor,
                        "end": cursor + self.tour_duration,
                    }
                )

            cursor = max(cursor, busy_end)

        # After last busy event
        if cursor + self.tour_duration <= end:
            slots.append(
                {
                    "start": cursor,
                    "end": cursor + self.tour_duration,
                }
            )

        return slots

    # ============================
    # Helpers
    # ============================

    def _apply_working_hours(
        self,
        start: datetime,
        end: datetime,
    ) -> tuple[datetime, datetime]:
        """
        Clamp start/end to gym working hours.
        """

        start = start.replace(
            hour=self.working_hours["start"],
            minute=0,
            second=0,
            microsecond=0,
        )

        end = end.replace(
            hour=self.working_hours["end"],
            minute=0,
            second=0,
            microsecond=0,
        )

        return start, end
