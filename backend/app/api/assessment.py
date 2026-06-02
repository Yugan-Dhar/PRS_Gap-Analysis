"""Assessment endpoints."""

from fastapi import APIRouter

router = APIRouter()


@router.get("/health")
def assessment_health() -> dict[str, str]:
    return {"status": "assessment-ready"}
