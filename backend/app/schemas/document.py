"""Document schemas."""

from pydantic import Field

from app.schemas.base import StrictSchemaModel


class Document(StrictSchemaModel):
    """Top-level uploaded or generated document record."""

    id: str = Field(min_length=1)
    source_name: str = Field(min_length=1)
    media_type: str = Field(min_length=1)
    checksum: str | None = Field(default=None, min_length=1)
    language: str | None = Field(default=None, min_length=2)
    page_count: int | None = Field(default=None, ge=1)


class DocumentSection(StrictSchemaModel):
    """Logical document section extracted from source content."""

    id: str = Field(min_length=1)
    document_id: str = Field(min_length=1)
    title: str = Field(min_length=1)
    level: int = Field(ge=1)
    order: int = Field(ge=0)
    parent_section_id: str | None = Field(default=None, min_length=1)
    page_start: int | None = Field(default=None, ge=1)
    page_end: int | None = Field(default=None, ge=1)
    text: str = Field(min_length=1)


class DocumentClause(StrictSchemaModel):
    """Clause-like content unit extracted from a document."""

    id: str = Field(min_length=1)
    document_id: str = Field(min_length=1)
    section_id: str | None = Field(default=None, min_length=1)
    clause_number: str | None = Field(default=None, min_length=1)
    title: str | None = Field(default=None, min_length=1)
    text: str = Field(min_length=1)
    order: int = Field(ge=0)
    page_start: int | None = Field(default=None, ge=1)
    page_end: int | None = Field(default=None, ge=1)
