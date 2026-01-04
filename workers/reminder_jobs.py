from datetime import datetime, timedelta, timezone

from workers.celery_app import celery_app
from db.session import SessionLocal
from db.repositories.tour_repo import TourRepository
from db.repositories.lead_repo import LeadRepository
from domain.state_machine.states import LeadState
from services.notifications.email_service import EmailNotificationService
from services.notifications import templates


@celery_app.task(
    bind=True,
    autoretry_for=(Exception,),
    retry_backoff=True,
    retry_kwargs={"max_retries": 3},
)
def send_tour_reminders(self):
    """
    Periodic job (run every 5 minutes).

    Sends reminder emails:
    - T-24h
    - T-3h
    - T-30m
    """

    db = SessionLocal()
    email_service = EmailNotificationService()

    try:
        now = datetime.now(timezone.utc)
        tours = TourRepository(db).get_upcoming(now)

        for tour in tours:
            lead = LeadRepository(db).get_by_id(
                lead_id=tour.lead_id,
                tenant_id=tour.tenant_id,
            )

            # Safety guards
            if not lead:
                continue
            if lead.status != LeadState.TOUR_BOOKED.value:
                continue
            if not lead.email:
                continue

            delta = tour.start_time - now
            start_time_str = tour.start_time.strftime("%d %b %Y, %I:%M %p")

            # ----------------------------
            # T-24 Hours
            # ----------------------------
            if timedelta(hours=23, minutes=50) <= delta <= timedelta(hours=24, minutes=10):
                email_service.client.send(
                    to_email=lead.email,
                    subject="Your gym tour is tomorrow 💪",
                    body=templates.tour_reminder_24h(
                        lead.name or "there",
                        start_time_str,
                    ),
                )

            # ----------------------------
            # T-3 Hours
            # ----------------------------
            elif timedelta(hours=2, minutes=50) <= delta <= timedelta(hours=3, minutes=10):
                email_service.client.send(
                    to_email=lead.email,
                    subject="Your gym tour is in 3 hours ⏰",
                    body=templates.tour_reminder_3h(
                        lead.name or "there",
                        start_time_str,
                    ),
                )

            # ----------------------------
            # T-30 Minutes
            # ----------------------------
            elif timedelta(minutes=25) <= delta <= timedelta(minutes=35):
                email_service.client.send(
                    to_email=lead.email,
                    subject="Your gym tour starts soon 🏃‍♂️",
                    body=templates.tour_reminder_30m(
                        lead.name or "there",
                        start_time_str,
                    ),
                )

    finally:
        db.close()
