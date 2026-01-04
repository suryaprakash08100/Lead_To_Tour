from typing import Optional

from sqlalchemy.orm import Session
from sqlalchemy.exc import IntegrityError
from sqlalchemy import select

from domain.models.leads import Lead


class LeadRepository:
    """
    Repository for Lead persistence.

    All database access for Lead
    must go through this class.
    """

    def __init__(self, db: Session):
        self.db = db

    # ============================
    # Create
    # ============================

    def create(
        self,
        *,
        tenant_id: str,
        phone: str,
        name: Optional[str] = None,
        email: Optional[str] = None,
        source: Optional[str] = None,
        location: Optional[str] = None,
        fitness_goal: Optional[str] = None,
    ) -> Lead:
        """
        Create a new lead.

        Relies on DB unique constraint for deduplication.
        """
        lead = Lead(
            tenant_id=tenant_id,
            phone=phone,
            name=name,
            email=email,
            source=source,
            location=location,
            fitness_goal=fitness_goal,
        )

        self.db.add(lead)

        try:
            self.db.commit()
        except IntegrityError:
            self.db.rollback()
            raise

        self.db.refresh(lead)
        return lead

    # ============================
    # Read
    # ============================

    def get_by_id(self, *, lead_id: str, tenant_id: str) -> Optional[Lead]:
        stmt = (
            select(Lead)
            .where(Lead.id == lead_id)
            .where(Lead.tenant_id == tenant_id)
        )
        return self.db.execute(stmt).scalar_one_or_none()

    def get_by_phone(self, *, phone: str, tenant_id: str) -> Optional[Lead]:
        stmt = (
            select(Lead)
            .where(Lead.phone == phone)
            .where(Lead.tenant_id == tenant_id)
        )
        return self.db.execute(stmt).scalar_one_or_none()

    def get_by_email(self, tenant_id: str, email: str) -> Optional[Lead]:
        return (
            self.db.query(Lead)
            .filter(
                Lead.tenant_id == tenant_id,
                Lead.email == email,
            )
            .first()
        )

    def get_by_name_and_location(self, tenant_id: str, name: str, location: str) -> Optional[Lead]:
        return (
            self.db.query(Lead)
            .filter(
                Lead.tenant_id == tenant_id,
                Lead.name == name,
                Lead.location == location,
            )
            .first()
        )

    def find_recent_similar(self, tenant_id: str, email: Optional[str], phone: Optional[str], cutoff) -> Optional[Lead]:
        q = self.db.query(Lead).filter(
            Lead.tenant_id == tenant_id,
            Lead.last_submission_at >= cutoff,
        )

        if email:
            q = q.filter(Lead.email == email)

        if phone:
            q = q.filter(Lead.phone == phone)

        return q.first()

    # ============================
    # Update
    # ============================

    def update_intent_score(
        self,
        *,
        lead: Lead,
        intent_score: float,
    ) -> Lead:
        lead.intent_score = intent_score
        self.db.commit()
        self.db.refresh(lead)
        return lead

    def update_status(
        self,
        *,
        lead: Lead,
        new_status: str,
    ) -> Lead:
        """
        NOTE:
        This does NOT validate state transitions.
        State machine will enforce correctness.
        """
        lead.status = new_status
        self.db.commit()
        self.db.refresh(lead)
        return lead
