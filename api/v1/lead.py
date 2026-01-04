from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy.orm import Session

from api.deps import get_db
from db.repositories.lead_repo import LeadRepository

router = APIRouter()


@router.get("/{lead_id}", summary="Get lead by ID")
def get_lead(
    lead_id: str,
    tenant_id: str,
    db: Session = Depends(get_db),
):
    repo = LeadRepository(db)

    lead = repo.get_by_id(
        lead_id=lead_id,
        tenant_id=tenant_id,
    )

    if not lead:
        raise HTTPException(status_code=404, detail="Lead not found")

    return {
        "id": lead.id,
        "status": lead.status,
        "phone": lead.phone,
        "intent_score": lead.intent_score,
        "created_at": lead.created_at,
    }
