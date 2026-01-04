from __future__ import annotations

from datetime import datetime, timezone
import logging
from typing import Optional

from sqlalchemy.orm import Session

from services.calendar.availability import CalendarAvailabilityService
from services.calendar.google_calendar import GoogleCalendarClient
from services.calendar.rules import CalendarRules

from db.repositories.lead_repo import LeadRepository
from db.repositories.tour_repo import TourRepository
from domain.state_machine.state_machine import LeadStateMachine
from domain.state_machine.states import LeadState
from services.notifications.email_service import EmailNotificationService
from services.sheets.google_sheets import GoogleSheetsClient
from services.sheets.lead_logger import LeadLogger


logger = logging.getLogger(__name__)
logger.setLevel(logging.INFO)

class BookingService:
    """
    Orchestrates booking a tour.

    Flow:
    QUALIFIED lead
      → find slot
      → create calendar event
      → persist tour
      → transition lead → TOUR_BOOKED
      → notify lead + staff
    """

    def __init__(self, db: Session):
        self.db = db

        self.lead_repo = LeadRepository(db)
        self.tour_repo = TourRepository(db)
        self.state_machine = LeadStateMachine(db)

        self.availability_service = CalendarAvailabilityService()
        self.calendar_client = GoogleCalendarClient()
        self.calendar_service = self.calendar_client.get_service()

        self.notification_service = EmailNotificationService()
        self.sheets_client = GoogleSheetsClient()
        self.lead_logger = LeadLogger()


    # ============================
    # Public API
    # ============================

    def book_tour(self, lead_id: str, tenant_id: str) -> Optional[str]:
        """
        Book a tour for a qualified lead.

        Returns:
            tour_id if booked, else None
        """

        lead = self.lead_repo.get_by_id(
            lead_id=lead_id,
            tenant_id=tenant_id,
        )

        if not lead:
            logger.warning("Booking aborted: lead %s not found", lead_id)
            return None

        # Idempotency guard
        if lead.status != LeadState.QUALIFIED.value:
            logger.warning(
                "Booking skipped: lead %s status %s not QUALIFIED",
                lead.id,
                lead.status,
            )
            return None

        # ----------------------------
        # 1. Get available slots
        # ----------------------------

        now = datetime.now(timezone.utc)
        end = now.replace(hour=23, minute=59)

        slots = self.availability_service.get_available_slots(
            start=now,
            end=end,
        )

        if not slots:
            logger.warning("Booking skipped: no available slots for lead %s", lead.id)
            return None

        # ----------------------------
        # 2. Pick best slot
        # (simple MVP strategy)
        # ----------------------------

        selected_slot = slots[0]

        # ----------------------------
        # 3. Create Calendar Event
        # ----------------------------

        event = {
            "summary": f"Tour - {lead.name or lead.phone}",
            "description": (
                f"Lead ID: {lead.id}\n"
                f"Goal: {lead.fitness_goal}\n"
                f"Source: {lead.source}"
            ),
            "start": {
                "dateTime": selected_slot["start"].isoformat(),
                "timeZone": "UTC",
            },
            "end": {
                "dateTime": selected_slot["end"].isoformat(),
                "timeZone": "UTC",
            },
        }

        created_event = (
            self.calendar_service.events()
            .insert(
                calendarId="primary",
                body=event,
            )
            .execute()
        )

        calendar_event_id = created_event["id"]

        # ----------------------------
        # 4. Persist Tour
        # ----------------------------

        staff_id = getattr(lead, "staff_id", None) or "unassigned"
        booking_key = f"{lead.id}:{selected_slot['start'].isoformat()}"

        tour = self.tour_repo.create(
            lead_id=lead.id,
            tenant_id=tenant_id,
            staff_id=staff_id,
            start_time=selected_slot["start"],
            end_time=selected_slot["end"],
            booking_key=booking_key,
            calendar_event_id=calendar_event_id,
        )

        # ----------------------------
        # 5. Transition Lead State
        # ----------------------------

        self.state_machine.transition(
            lead=lead,
            to_state=LeadState.TOUR_BOOKED,
            event="tour_booked",
            metadata={
                "tour_id": tour.id,
                "calendar_event_id": calendar_event_id,
            },
        )
        logger.info(
            "Lead %s booked tour %s from %s to %s",
            lead.id,
            tour.id,
            selected_slot["start"].isoformat(),
            selected_slot["end"].isoformat(),
        )

        try:
            self.lead_logger.log_tour_booked(
                lead_id=lead.id,
                tour_id=tour.id,
                start_time=selected_slot["start"].isoformat(),
                end_time=selected_slot["end"].isoformat(),
            )
        except Exception:
            pass

        # ----------------------------
        # 6. Notifications (BEST EFFORT)
        # ----------------------------

        try:
            # Lead confirmation
            self.notification_service.send_lead_confirmation(
                lead=lead,
                tour=tour,
            )

            # Staff alert (MVP: static email, later tenant-based)
            self.notification_service.send_staff_alert(
                lead=lead,
                tour=tour,
                staff_email="owner@example.com",
            )

        except Exception:
            # IMPORTANT:
            # Notifications must NEVER break booking
            pass

        # ----------------------------
        # 7. Google Sheets Log (best effort)
        # ----------------------------

        try:
            self.sheets_client.append_row(
                [
                    lead.created_at.astimezone(timezone.utc).isoformat(),
                    lead.tenant_id,
                    lead.name,
                    lead.phone,
                    lead.email,
                    lead.location,
                    lead.source,
                    lead.intent_score,
                    lead.status,
                    tour.start_time.isoformat(),
                    tour.end_time.isoformat(),
                ]
            )
        except Exception:
            # Sheets logging must never block booking
            logger.exception("Sheets logging failed for tour %s", tour.id)

        return tour.id
