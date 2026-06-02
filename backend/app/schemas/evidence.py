"""Evidence schemas."""

from pydantic import Field

from app.schemas.base import StrictSchemaModel


class EvidenceItem(StrictSchemaModel):
    """Evidence snippet backing a coverage or matching decision."""

    id: str = Field(min_length=1)
    requirement_id: str = Field(min_length=1)
    document_clause_id: str = Field(min_length=1)
    excerpt: str = Field(min_length=1)
    page_number: int | None = Field(default=None, ge=1)
    explanation: str = Field(min_length=1)
    confidence: float = Field(ge=0.0, le=1.0)
