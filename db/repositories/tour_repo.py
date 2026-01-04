from typing import Optional
from datetime import datetime

from sqlalchemy.orm import Session
from sqlalchemy.exc import IntegrityError
from sqlalchemy import select

from domain.models.tour import Tour


class TourRepository:
    """
    Repository for Tour persistence.

    All DB access for tours must
    go through this class.
    """

    def __init__(self, db: Session):
        self.db = db

    # ============================
    # Create (Idempotent)
    # ============================

    def create(
        self,
        *,
        tenant_id: str,
        lead_id: str,
        staff_id: str,
        start_time: datetime,
        end_time: datetime,
        booking_key: str,
        calendar_event_id: Optional[str] = None,
    ) -> Tour:
        """
        Create a tour booking.

        booking_key guarantees idempotency.
        """
        tour = Tour(
            tenant_id=tenant_id,
            lead_id=lead_id,
            staff_id=staff_id,
            start_time=start_time,
            end_time=end_time,
            booking_key=booking_key,
            calendar_event_id=calendar_event_id,
        )

        self.db.add(tour)

        try:
            self.db.commit()
        except IntegrityError:
            # Duplicate booking_key or calendar_event_id
            self.db.rollback()
            raise

        self.db.refresh(tour)
        return tour

    # ============================
    # Read
    # ============================

    def get_by_id(
        self,
        *,
        tour_id: str,
        tenant_id: str,
    ) -> Optional[Tour]:
        stmt = (
            select(Tour)
            .where(Tour.id == tour_id)
            .where(Tour.tenant_id == tenant_id)
        )
        return self.db.execute(stmt).scalar_one_or_none()

    def get_by_booking_key(
        self,
        *,
        booking_key: str,
        tenant_id: str,
    ) -> Optional[Tour]:
        stmt = (
            select(Tour)
            .where(Tour.booking_key == booking_key)
            .where(Tour.tenant_id == tenant_id)
        )
        return self.db.execute(stmt).scalar_one_or_none()

    def get_by_lead(
        self,
        *,
        lead_id: str,
        tenant_id: str,
    ) -> Optional[Tour]:
        stmt = (
            select(Tour)
            .where(Tour.lead_id == lead_id)
            .where(Tour.tenant_id == tenant_id)
        )
        return self.db.execute(stmt).scalar_one_or_none()

    # ============================
    # Update
    # ============================

    def update_status(
        self,
        *,
        tour: Tour,
        new_status: str,
    ) -> Tour:
        """
        Update tour lifecycle status.

        State correctness enforced elsewhere.
        """
        tour.status = new_status
        self.db.commit()
        self.db.refresh(tour)
        return tour

    def attach_calendar_event(
        self,
        *,
        tour: Tour,
        calendar_event_id: str,
    ) -> Tour:
        """
        Attach Google Calendar event ID
        after async calendar sync.
        """
        tour.calendar_event_id = calendar_event_id
        self.db.commit()
        self.db.refresh(tour)
        return tour
    def get_unattended_past_tours(self, now, grace_period):
     return (
        self.db.query(Tour)
        .filter(Tour.end_time < now - grace_period)
        .filter(Tour.attended.is_(False))
        .all()
    )
