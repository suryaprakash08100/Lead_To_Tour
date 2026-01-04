from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy.orm import Session

from api.deps import get_db
from db.repositories.tour_repo import TourRepository
from services.booking.reschedule_service import RescheduleService

router = APIRouter()


@router.get("/{tour_id}", summary="Get tour by ID")
def get_tour(
    tour_id: str,
    tenant_id: str,
    db: Session = Depends(get_db),
):
    repo = TourRepository(db)

    tour = repo.get_by_id(
        tour_id=tour_id,
        tenant_id=tenant_id,
    )

    if not tour:
        raise HTTPException(status_code=404, detail="Tour not found")

    return {
        "id": tour.id,
        "status": tour.status,
        "staff_id": tour.staff_id,
        "start_time": tour.start_time,
        "end_time": tour.end_time,
    }


@router.post("/{lead_id}/reschedule")
def reschedule_tour(
    lead_id: str,
    tenant_id: str,
    db: Session = Depends(get_db),
):
    service = RescheduleService(db)

    tour_id = service.reschedule(
        lead_id=lead_id,
        tenant_id=tenant_id,
    )

    if not tour_id:
        raise HTTPException(
            status_code=400,
            detail="Unable to reschedule tour",
        )

    return {
        "status": "rescheduled",
        "tour_id": tour_id,
    }
