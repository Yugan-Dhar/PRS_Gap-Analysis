"""Coverage schemas."""

from pydantic import Field, field_validator

from app.schemas.assessment import CoverageStatus
from app.schemas.base import StrictSchemaModel


class CoverageResult(StrictSchemaModel):
    """Coverage determination for a requirement."""

    requirement_id: str = Field(min_length=1)
    status: CoverageStatus
    confidence: float = Field(ge=0.0, le=1.0)
    matched_clause_ids: tuple[str, ...] = ()
    summary: str = Field(min_length=1)

    @field_validator("status", mode="before")
    @classmethod
    def validate_status(cls, value: CoverageStatus | str) -> CoverageStatus:
        if isinstance(value, CoverageStatus):
            return value
        return CoverageStatus(value)

    @field_validator("matched_clause_ids", mode="before")
    @classmethod
    def validate_matched_clause_ids(
        cls,
        value: tuple[str, ...] | list[str],
    ) -> tuple[str, ...]:
        if isinstance(value, tuple):
            return value
        return tuple(value)
