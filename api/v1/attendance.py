from fastapi import APIRouter, Depends, HTTPException, status
from pydantic import BaseModel
from sqlalchemy.orm import Session

from api.deps import get_db
from db.repositories.lead_repo import LeadRepository
from domain.state_machine.state_machine import LeadStateMachine
from domain.state_machine.states import LeadState
from services.sheets.lead_logger import LeadLogger


router = APIRouter(prefix="/attendance", tags=["attendance"])


class AttendanceConfirmRequest(BaseModel):
    tenant_id: str
    lead_id: str


class AttendanceConfirmResponse(BaseModel):
    lead_id: str
    status: str


@router.post(
    "/confirm",
    response_model=AttendanceConfirmResponse,
    status_code=status.HTTP_200_OK,
)
def confirm_attendance(
    payload: AttendanceConfirmRequest,
    db: Session = Depends(get_db),
):
    lead_repo = LeadRepository(db)
    state_machine = LeadStateMachine(db)
    logger = LeadLogger()

    lead = lead_repo.get_by_id(
        lead_id=payload.lead_id,
        tenant_id=payload.tenant_id,
    )

    if not lead:
        raise HTTPException(
            status_code=404,
            detail="Lead not found",
        )

    # Idempotency guard
    if lead.status == LeadState.ATTENDED.value:
        return AttendanceConfirmResponse(
            lead_id=lead.id,
            status=lead.status,
        )

    if lead.status != LeadState.TOUR_BOOKED.value:
        raise HTTPException(
            status_code=400,
            detail=f"Cannot mark ATTENDED from state {lead.status}",
        )

    # Transition state
    state_machine.transition(
        lead=lead,
        to_state=LeadState.ATTENDED,
        event="tour_attended",
    )

    # Log to Google Sheets (non-blocking)
    try:
        logger.log_attended(lead_id=lead.id)
    except Exception:
        pass

    return AttendanceConfirmResponse(
        lead_id=lead.id,
        status=LeadState.ATTENDED.value,
    )
