from fastapi import APIRouter

router = APIRouter()


@router.get("/", summary="Service health check")
def health_check():
    """
    Lightweight health endpoint for load balancers,
    monitoring systems, and uptime checks.
    """
    return {
        "status": "ok"
    }
