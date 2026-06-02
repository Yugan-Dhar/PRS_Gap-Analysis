"""Schemas for document extraction pipeline."""

from __future__ import annotations

from pydantic import Field

from app.schemas.base import StrictSchemaModel


class ExtractedDocument(StrictSchemaModel):
    """Raw extracted document from PDF or markdown."""

    file_path: str = Field(min_length=1)
    file_name: str = Field(min_length=1)
    title: str | None = None
    markdown_text: str = Field(min_length=1)
    page_count: int = Field(ge=1)
    file_size_bytes: int = Field(ge=0)
    source_format: str = Field(min_length=1)  # "pdf" or "markdown"


class DocumentSection(StrictSchemaModel):
    """Parsed section within a document."""

    id: str = Field(min_length=1)
    title: str = Field(min_length=1)
    heading_level: int = Field(ge=1, le=6)
    page_start: int | None = Field(default=None, ge=1)
    page_end: int | None = Field(default=None, ge=1)
    order: int = Field(ge=0)


class DocumentClause(StrictSchemaModel):
    """Parsed clause/requirement within a section."""

    id: str = Field(min_length=1)
    section_id: str = Field(min_length=1)
    title: str = Field(min_length=1)
    body: str = Field(min_length=1)
    page_start: int | None = Field(default=None, ge=1)
    page_end: int | None = Field(default=None, ge=1)
    order: int = Field(ge=0)
