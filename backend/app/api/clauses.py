"""Clause endpoints."""

from fastapi import APIRouter

router = APIRouter()


@router.get("/health")
def clauses_health() -> dict[str, str]:
    return {"status": "clauses-ready"}
