"""Upload endpoints."""

from fastapi import APIRouter

router = APIRouter()


@router.get("/health")
def upload_health() -> dict[str, str]:
    return {"status": "upload-ready"}
