"""Central API router."""

from fastapi import APIRouter

from app.api.assessment import router as assessment_router
from app.api.clauses import router as clauses_router
from app.api.reports import router as reports_router
from app.api.standards import router as standards_router
from app.api.upload import router as upload_router

api_router = APIRouter()
api_router.include_router(upload_router, prefix="/upload", tags=["upload"])
api_router.include_router(assessment_router, prefix="/assessment", tags=["assessment"])
api_router.include_router(standards_router, prefix="/standards", tags=["standards"])
api_router.include_router(clauses_router, prefix="/clauses", tags=["clauses"])
api_router.include_router(reports_router, prefix="/reports", tags=["reports"])
