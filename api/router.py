from fastapi import APIRouter

from api.v1 import health, lead, webhooks, tours
from api.v1.attendance import router as attendance_router

# Root API router
api_router = APIRouter()

# ============================
# Version 1 APIs
# ============================
v1_router = APIRouter(prefix="/v1")

v1_router.include_router(
    health.router,
    prefix="/health",
    tags=["Health"]
)

v1_router.include_router(
    webhooks.router,
    prefix="/webhooks",
    tags=["Webhooks"]
)

v1_router.include_router(
    lead.router,
    prefix="/leads",
    tags=["Leads"]
)

v1_router.include_router(
    tours.router,
    prefix="/tours",
    tags=["Tours"]
)

# ✅ ADD THIS BLOCK
v1_router.include_router(
    attendance_router,
    prefix="/attendance",
    tags=["Attendance"]
)

# Attach v1 router to root
api_router.include_router(v1_router)
