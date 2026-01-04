# workers/qualification_job.py

from typing import Dict, Any

from celery.utils.log import get_task_logger

from workers.celery_app import celery_app
from db.session import SessionLocal
from db.repositories.lead_repo import LeadRepository
from domain.state_machine.state_machine import LeadStateMachine
from domain.state_machine.states import LeadState
from agents.qualification_agent import QualificationAgent
from services.booking.service import BookingService


logger = get_task_logger(__name__)
logger.setLevel('INFO')



@celery_app.task(
    bind=True,
    autoretry_for=(Exception,),
    retry_backoff=True,
    max_retries=3,
)
def qualify_lead(self, lead_id: str, tenant_id: str) -> None:
    """
    Qualify a lead using LLM and update intent score.

    Flow:
    NEW → QUALIFYING → QUALIFIED / DEAD
    """

    db = SessionLocal()

    logger.info("qualification_job start lead=%s tenant=%s", lead_id, tenant_id)

    try:
        repo = LeadRepository(db)
        state_machine = LeadStateMachine(db)

        lead = repo.get_by_id(lead_id=lead_id, tenant_id=tenant_id)
        if not lead:
            return

        # ----------------------------
        # Idempotency guard
        # ----------------------------
        if lead.status not in {
            LeadState.NEW.value,
            LeadState.QUALIFYING.value,
            LeadState.QUALIFIED.value,
        }:
            return

        # If already qualified (e.g., retry), attempt booking directly
        if lead.status == LeadState.QUALIFIED.value:
            logger.info("Lead %s already QUALIFIED; attempting booking", lead.id)
            booking_service = BookingService(db)
            try:
                tour_id = booking_service.book_tour(
                    lead_id=lead.id,
                    tenant_id=tenant_id,
                )
                logger.info("Booking result for lead %s: %s", lead.id, tour_id)
            except Exception:
                logger.exception("Booking failed for lead %s", lead.id)
            db.commit()
            return

        # ----------------------------
        # Move to QUALIFYING
        # ----------------------------
        if lead.status == LeadState.NEW.value:
            state_machine.transition(
                lead=lead,
                to_state=LeadState.QUALIFYING,
                event="qualification_started",
            )
            db.commit()

        # ----------------------------
        # LLM Qualification
        # ----------------------------
        agent = QualificationAgent()

        raw_result = agent.qualify(
            {
                "name": lead.name,
                "location": lead.location,
                "fitness_goal": lead.fitness_goal,
                "preferred_time": getattr(lead, "preferred_time", None),
                "source": lead.source,
            }
        )

        # ----------------------------
        # HARD VALIDATION (CRITICAL)
        # ----------------------------
        if not isinstance(raw_result, dict):
            raw_result = {}

        intent_score = float(raw_result.get("intent_score", 0.0))
        location_fit = bool(raw_result.get("location_fit", False))
        notes = raw_result.get("qualification_notes", "")

        logger.info(
            "Qualification result lead %s intent_score=%.3f location_fit=%s",
            lead.id,
            intent_score,
            location_fit,
        )

        # Persist intent score
        lead.intent_score = intent_score

        # ----------------------------
        # FINAL DECISION
        # ----------------------------
        if intent_score >= 0.7 and location_fit:
            state_machine.transition(
                lead=lead,
                to_state=LeadState.QUALIFIED,
                event="lead_qualified",
                metadata={
                    "intent_score": intent_score,
                    "location_fit": location_fit,
                },
            )

            db.flush()  # ensure state is visible for booking guard

            logger.info(f"Triggering booking for lead {lead.id}")

            booking_service = BookingService(db)
            try:
                tour_id = booking_service.book_tour(
                    lead_id=lead.id,
                    tenant_id=tenant_id,
                )
                logger.info(f"Booking result for lead {lead.id}: {tour_id}")
            except Exception:
                logger.exception("Booking failed for lead %s", lead.id)
        else:
            logger.info(
                "Lead %s disqualified intent_score=%.3f location_fit=%s",
                lead.id,
                intent_score,
                location_fit,
            )
            state_machine.transition(
                lead=lead,
                to_state=LeadState.DEAD,
                event="lead_disqualified",
                metadata={
                    "intent_score": intent_score,
                    "location_fit": location_fit,
                },
            )

        db.commit()

    finally:
        db.close()
        logger.info("qualification_job end lead=%s tenant=%s", lead_id, tenant_id)
