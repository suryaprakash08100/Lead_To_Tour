from datetime import datetime, timezone
from typing import Optional

from sqlalchemy.orm import Session

from db.repositories.lead_repo import LeadRepository
from db.repositories.tour_repo import TourRepository
from domain.state_machine.state_machine import LeadStateMachine
from domain.state_machine.states import LeadState

from services.calendar.availability import CalendarAvailabilityService
from services.calendar.google_calendar import GoogleCalendarClient
from services.notifications.email_service import EmailNotificationService


class RescheduleService:
    """
    Handles rescheduling for NO_SHOW leads.
    """

    def __init__(self, db: Session):
        self.db = db
        self.lead_repo = LeadRepository(db)
        self.tour_repo = TourRepository(db)
        self.state_machine = LeadStateMachine(db)

        self.availability = CalendarAvailabilityService()
        self.calendar = GoogleCalendarClient().get_service()
        self.email_service = EmailNotificationService()

    def reschedule(self, lead_id: str, tenant_id: str) -> Optional[str]:
        lead = self.lead_repo.get_by_id(lead_id, tenant_id)

        if not lead:
            return None

        # Only NO_SHOW or QUALIFIED leads can reschedule
        if lead.status not in {
            LeadState.NO_SHOW.value,
            LeadState.QUALIFIED.value,
        }:
            return None

        # 1. Find next available slot
        now = datetime.now(timezone.utc)
        end = now.replace(hour=23, minute=59)

        slots = self.availability.get_available_slots(
            start=now,
            end=end,
        )

        if not slots:
            return None

        selected = slots[0]

        # 2. Create calendar event
        event = {
            "summary": f"Gym Tour - {lead.name or lead.phone}",
            "description": f"Rescheduled tour for lead {lead.id}",
            "start": {
                "dateTime": selected["start"].isoformat(),
                "timeZone": "UTC",
            },
            "end": {
                "dateTime": selected["end"].isoformat(),
                "timeZone": "UTC",
            },
        }

        created = (
            self.calendar.events()
            .insert(calendarId="primary", body=event)
            .execute()
        )

        # 3. Persist new tour
        tour = self.tour_repo.create(
            lead_id=lead.id,
            tenant_id=tenant_id,
            start_time=selected["start"],
            end_time=selected["end"],
            calendar_event_id=created["id"],
        )

        # 4. Transition lead state
        self.state_machine.transition(
            lead=lead,
            to_state=LeadState.TOUR_BOOKED,
            event="tour_rescheduled",
            metadata={
                "tour_id": tour.id,
                "calendar_event_id": created["id"],
            },
        )

        # 5. Notify lead
        if lead.email:
            self.email_service.send_lead_confirmation(
                lead=lead,
                tour=tour,
            )

        return tour.id
