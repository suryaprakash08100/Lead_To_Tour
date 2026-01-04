from datetime import datetime, timedelta, timezone

from workers.celery_app import celery_app
from db.session import SessionLocal
from db.repositories.tour_repo import TourRepository
from db.repositories.lead_repo import LeadRepository
from domain.state_machine.state_machine import LeadStateMachine
from domain.state_machine.states import LeadState
from services.notifications.email_service import EmailNotificationService
from services.notifications import templates
from services.sheets.lead_logger import LeadLogger
from agents.recovery_agent import RecoveryAgent


@celery_app.task(
    bind=True,
    autoretry_for=(Exception,),
    retry_backoff=True,
    retry_kwargs={"max_retries": 3},
)
def detect_no_shows(self):
    """
    Detect tours that have passed and were not marked attended.

    Rule:
    - If now > tour.end_time + 15 minutes
    - Lead still in TOUR_BOOKED
    → mark NO_SHOW
    """

    db = SessionLocal()
    email_service = EmailNotificationService()
    logger = LeadLogger()

    try:
        now = datetime.now(timezone.utc)
        grace_period = timedelta(minutes=15)

        tours = TourRepository(db).get_unattended_past_tours(
            now=now,
            grace_period=grace_period,
        )

        for tour in tours:
            lead = LeadRepository(db).get_by_id(
                lead_id=tour.lead_id,
                tenant_id=tour.tenant_id,
            )

            if not lead:
                continue

            # Idempotency guard
            if lead.status != LeadState.TOUR_BOOKED.value:
                continue

            # Transition lead → NO_SHOW
            LeadStateMachine(db).transition(
                lead=lead,
                to_state=LeadState.NO_SHOW,
                event="tour_no_show",
                metadata={
                    "tour_id": tour.id,
                    "ended_at": tour.end_time.isoformat(),
                },
            )

            # Log to Google Sheets (best effort)
            try:
                logger.log_no_show(lead_id=lead.id)
            except Exception:
                pass

            # AI-driven recovery attempt
            agent = RecoveryAgent()

            agent_input = {
                "name": lead.name,
                "fitness_goal": lead.fitness_goal,
                "intent_score": lead.intent_score,
                "source": lead.source,
                "previous_tour_time": tour.start_time.isoformat(),
            }

            try:
                result = agent.recover(agent_input)
            except Exception:
                continue

            if (
                result.get("recommended_action") == "reschedule"
                and result.get("confidence", 0) >= 0.6
                and lead.email
            ):
                email_service.client.send(
                    to_email=lead.email,
                    subject="Want to reschedule your gym tour?",
                    body=result["recovery_message"],
                )

    finally:
        db.close()
