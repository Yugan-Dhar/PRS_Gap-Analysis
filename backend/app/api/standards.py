"""Standards endpoints."""

from fastapi import APIRouter

router = APIRouter()


@router.get("/health")
def standards_health() -> dict[str, str]:
    return {"status": "standards-ready"}
