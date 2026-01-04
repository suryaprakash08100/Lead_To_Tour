from fastapi import FastAPI
from contextlib import asynccontextmanager

from settings import get_settings
from api.router import api_router
from observability.logging import setup_logging
from observability.tracing import setup_tracing
from observability.metrics import setup_metrics
from db.session import engine
from db.base import Base


settings = get_settings()


@asynccontextmanager
async def lifespan(app: FastAPI):
    """
    Application startup & shutdown lifecycle.
    """
    # Startup
    setup_logging(settings)
    if settings.enable_tracing:
        setup_tracing(settings)
    if settings.enable_metrics:
        setup_metrics(settings)

    # Create DB tables
    Base.metadata.create_all(bind=engine)

    yield

    # Shutdown
    # (close pools, flush telemetry, etc.)


app = FastAPI(
    title=settings.app_name,
    debug=settings.debug,
    lifespan=lifespan,
)


# ========================
# Routers
# ========================
app.include_router(api_router)


# ========================
# Health Check (infra-level)
# ========================
@app.get("/health", tags=["infra"])
async def health():
    return {
        "status": "ok",
        "environment": settings.environment,
    }
