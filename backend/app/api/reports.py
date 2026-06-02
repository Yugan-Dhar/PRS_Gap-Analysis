"""Report endpoints."""

from fastapi import APIRouter

router = APIRouter()


@router.get("/health")
def reports_health() -> dict[str, str]:
    return {"status": "reports-ready"}
