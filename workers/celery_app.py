from celery import Celery
from settings import get_settings

# ============================
# Load settings
# ============================

settings = get_settings()

# ============================
# Celery Application
# ============================

celery_app = Celery(
    "lead_tour_agent",
    broker=settings.redis_url,
    backend=settings.redis_url,
)

celery_app.conf.update(
    task_serializer="json",
    accept_content=["json"],
    result_serializer="json",
    timezone="UTC",
    enable_utc=True,
    task_track_started=True,
)

# ============================
# EXPLICIT TASK REGISTRATION
# (Required on Windows)
# ============================

import workers.qualification_job  # noqa: F401
