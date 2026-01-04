from datetime import datetime, timedelta, timezone
from sqlalchemy.orm import Session

from services.leads.normalization import normalize_email, normalize_phone
from db.repositories.lead_repo import LeadRepository
from domain.state_machine.states import LeadState


class LeadDeduplicationService:
    def __init__(self, db: Session):
        self.db = db
        self.repo = LeadRepository(db)

    # ============================
    # Find duplicate
    # ============================

    def find_duplicate(self, payload) -> object | None:
        email = normalize_email(payload.email)
        phone = normalize_phone(payload.phone)

        # 1️⃣ Phone match (strongest)
        if phone:
            lead = self.repo.get_by_phone(tenant_id=payload.tenant_id, phone=phone)
            if lead:
                return lead

        # 2️⃣ Email match
        if email:
            lead = self.repo.get_by_email(tenant_id=payload.tenant_id, email=email)
            if lead:
                return lead

        # 3️⃣ Name + location (soft match)
        if payload.name and payload.location:
            lead = self.repo.get_by_name_and_location(
                tenant_id=payload.tenant_id,
                name=payload.name,
                location=payload.location,
            )
            if lead:
                return lead

        # 4️⃣ Recent submission (24h safety net)
        cutoff = datetime.now(timezone.utc) - timedelta(hours=24)
        return self.repo.find_recent_similar(
            tenant_id=payload.tenant_id,
            email=email,
            phone=phone,
            cutoff=cutoff,
        )

    # ============================
    # Merge logic
    # ============================

    def merge(self, lead, payload):
        updated = False

        # Always prefer latest email
        new_email = normalize_email(payload.email)
        if new_email and new_email != lead.email:
            lead.email = new_email
            updated = True

        # Always prefer latest phone
        new_phone = normalize_phone(payload.phone)
        if new_phone and new_phone != lead.phone:
            lead.phone = new_phone
            updated = True

        # Fill missing fields
        for field in ["name", "location", "fitness_goal", "source"]:
            if getattr(payload, field) and not getattr(lead, field):
                setattr(lead, field, getattr(payload, field))
                updated = True

        lead.submission_count += 1
        lead.last_submission_at = datetime.now(timezone.utc)

        if updated:
            self.db.add(lead)

        return lead

    # ============================
    # State reaction
    # ============================

    def react_to_state(self, lead):
        if lead.status in [LeadState.DEAD.value, LeadState.NO_SHOW.value]:
            lead.status = LeadState.QUALIFYING.value
            lead.intent_score = None

        return lead
