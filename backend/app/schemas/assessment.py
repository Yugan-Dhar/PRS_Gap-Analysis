"""Assessment and matching schemas."""

from datetime import datetime
from enum import StrEnum

from pydantic import Field, field_validator

from app.schemas.base import StrictSchemaModel


class ApplicabilityStatus(StrEnum):
    """Applicability status assigned before matching."""

    APPLICABLE = "applicable"
    NOT_APPLICABLE = "not_applicable"
    REVIEW_REQUIRED = "review_required"


class MatchStatus(StrEnum):
    """Relationship status between a document clause and a requirement."""

    MATCHED = "matched"
    RELATED = "related"
    REJECTED = "rejected"


class CoverageStatus(StrEnum):
    """Normalized coverage output labels."""

    COVERED = "covered"
    PARTIAL = "partial"
    GAP = "gap"
    REVIEW = "review"
    NOT_APPLICABLE = "not_applicable"


class ApplicabilityDecision(StrictSchemaModel):
    """Applicability determination for a requirement in a project context."""

    requirement_id: str = Field(min_length=1)
    project_id: str = Field(min_length=1)
    status: ApplicabilityStatus
    reason: str = Field(min_length=1)
    matched_tags: tuple[str, ...] = ()

    @field_validator("status", mode="before")
    @classmethod
    def validate_status(
        cls,
        value: ApplicabilityStatus | str,
    ) -> ApplicabilityStatus:
        if isinstance(value, ApplicabilityStatus):
            return value
        return ApplicabilityStatus(value)

    @field_validator("matched_tags", mode="before")
    @classmethod
    def validate_matched_tags(
        cls,
        value: tuple[str, ...] | list[str],
    ) -> tuple[str, ...]:
        if isinstance(value, tuple):
            return value
        return tuple(value)


class MatchCandidate(StrictSchemaModel):
    """Candidate produced during retrieval before final matching."""

    requirement_id: str = Field(min_length=1)
    document_clause_id: str = Field(min_length=1)
    retrieval_score: float = Field(ge=0.0, le=1.0)
    lexical_score: float | None = Field(default=None, ge=0.0, le=1.0)
    semantic_score: float | None = Field(default=None, ge=0.0, le=1.0)


class MatchResult(StrictSchemaModel):
    """Final evaluated mapping between a document clause and requirement."""

    requirement_id: str = Field(min_length=1)
    document_clause_id: str = Field(min_length=1)
    status: MatchStatus
    confidence: float = Field(ge=0.0, le=1.0)
    rationale: str = Field(min_length=1)

    @field_validator("status", mode="before")
    @classmethod
    def validate_match_status(cls, value: MatchStatus | str) -> MatchStatus:
        if isinstance(value, MatchStatus):
            return value
        return MatchStatus(value)


class AssessmentReport(StrictSchemaModel):
    """Top-level assessment response payload."""

    id: str = Field(min_length=1)
    project_id: str = Field(min_length=1)
    standard_code: str = Field(min_length=1)
    standard_version: str = Field(min_length=1)
    generated_at: datetime
    coverage_summary: dict[str, int]
    result_ids: tuple[str, ...] = ()
    evidence_ids: tuple[str, ...] = ()

    @field_validator("result_ids", "evidence_ids", mode="before")
    @classmethod
    def validate_identifier_collections(
        cls,
        value: tuple[str, ...] | list[str],
    ) -> tuple[str, ...]:
        if isinstance(value, tuple):
            return value
        return tuple(value)
