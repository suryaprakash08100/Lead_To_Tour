from typing import Optional

from fastapi import APIRouter, Depends, HTTPException, status
from pydantic import BaseModel, Field
from sqlalchemy.orm import Session
from redis import Redis
from services.sheets.lead_logger import LeadLogger
from services.leads.deduplication import LeadDeduplicationService

from api.deps import get_db, get_redis_client
from db.repositories.lead_repo import LeadRepository
from domain.state_machine.state_machine import LeadStateMachine
from domain.state_machine.states import LeadState
from workers.qualification_job import qualify_lead

router = APIRouter()


class LeadWebhookRequest(BaseModel):
    tenant_id: str
    name: Optional[str] = None
    phone: str
    email: Optional[str] = None
    location: Optional[str] = None
    fitness_goal: Optional[str] = None
    preferred_time: Optional[str] = None
    source: Optional[str] = None


class LeadWebhookResponse(BaseModel):
    lead_id: str
    status: str


@router.post(
    "/lead",
    response_model=LeadWebhookResponse,
    status_code=status.HTTP_202_ACCEPTED,
)
def ingest_lead(
    payload: LeadWebhookRequest,
    db: Session = Depends(get_db),
    redis: Redis = Depends(get_redis_client),
):
    repo = LeadRepository(db)
    logger = LeadLogger()
    dedup = LeadDeduplicationService(db)

    # 1️⃣ Deduplication
    existing = dedup.find_duplicate(payload)

    if existing:
        lead = dedup.merge(existing, payload)
        dedup.react_to_state(lead)
    else:
        lead = repo.create(
            tenant_id=payload.tenant_id,
            name=payload.name,
            phone=payload.phone,
            email=payload.email,
            location=payload.location,
            fitness_goal=payload.fitness_goal,
            source=payload.source,
        )

        try:
            logger.log_lead_created(
                tenant_id=lead.tenant_id,
                lead_id=lead.id,
                name=lead.name,
                phone=lead.phone,
                source=lead.source,
            )
        except Exception:
            pass

    # 2️⃣ COMMIT FIRST
    db.commit()
    db.refresh(lead)

    # 3️⃣ 🔥 TRIGGER QUALIFICATION (THIS WAS MISSING)
    qualify_lead.delay(
        lead_id=lead.id,
        tenant_id=payload.tenant_id,
    )

    return LeadWebhookResponse(
        lead_id=lead.id,
        status=lead.status,
    )
