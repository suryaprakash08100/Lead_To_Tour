from db.session import engine
from db.base import Base

# IMPORTANT:
# Import ALL models so SQLAlchemy knows about them

from domain.models.leads import Lead
from domain.models.tour import Tour
from domain.models.staff import Staff
from domain.models.tenant import Tenant
from domain.events.lead_state_transition import LeadStateTransition

print("Creating database tables...")
Base.metadata.create_all(bind=engine)
print("All tables created successfully.")
