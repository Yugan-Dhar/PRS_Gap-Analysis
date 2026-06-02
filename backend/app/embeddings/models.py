"""Schemas for embeddings and retrieval."""

from __future__ import annotations

from enum import StrEnum

from pydantic import Field, field_validator

from app.schemas.base import StrictSchemaModel


class SourceType(StrEnum):
    """Provenance category for an embedded text record."""

    REQUIREMENT = "requirement"
    DOCUMENT_CLAUSE = "document_clause"
    DOCUMENT_SECTION = "document_section"
    QUERY = "query"


class EmbeddingModelInfo(StrictSchemaModel):
    """Identity of the embedding model that produced a vector."""

    provider: str = Field(min_length=1)
    name: str = Field(min_length=1)
    dim: int = Field(ge=1)
    normalized: bool = True

    @property
    def model_id(self) -> str:
        return f"{self.provider}:{self.name}:{self.dim}"


class EmbeddingVector(StrictSchemaModel):
    """L2-normalized (when normalized=True) dense vector."""

    values: tuple[float, ...]
    model_info: EmbeddingModelInfo

    @field_validator("values", mode="before")
    @classmethod
    def coerce_values(
        cls,
        value: tuple[float, ...] | list[float],
    ) -> tuple[float, ...]:
        if isinstance(value, tuple):
            return value
        return tuple(float(component) for component in value)

    def check_dim(self) -> None:
        if len(self.values) != self.model_info.dim:
            raise ValueError(
                f"Vector length {len(self.values)} does not match "
                f"model dim {self.model_info.dim}."
            )


class VectorRecord(StrictSchemaModel):
    """A single embedded item stored in a vector store."""

    id: str = Field(min_length=1)
    source_type: SourceType
    text: str = Field(min_length=1)
    vector: EmbeddingVector
    metadata: dict[str, str] = Field(default_factory=dict)

    @field_validator("source_type", mode="before")
    @classmethod
    def validate_source_type(cls, value: SourceType | str) -> SourceType:
        if isinstance(value, SourceType):
            return value
        return SourceType(value)


class RetrievalHit(StrictSchemaModel):
    """A single scored retrieval result."""

    record_id: str = Field(min_length=1)
    source_type: SourceType
    text: str = Field(min_length=1)
    score: float = Field(ge=-1.0, le=1.0)
    rank: int = Field(ge=1)
    metadata: dict[str, str] = Field(default_factory=dict)

    @field_validator("source_type", mode="before")
    @classmethod
    def validate_source_type(cls, value: SourceType | str) -> SourceType:
        if isinstance(value, SourceType):
            return value
        return SourceType(value)


class RetrievalResult(StrictSchemaModel):
    """Ordered list of retrieval hits for a single query."""

    query: str = ""
    hits: tuple[RetrievalHit, ...] = ()
    model_info: EmbeddingModelInfo

    @field_validator("hits", mode="before")
    @classmethod
    def coerce_hits(
        cls,
        value: tuple[RetrievalHit, ...] | list[RetrievalHit],
    ) -> tuple[RetrievalHit, ...]:
        if isinstance(value, tuple):
            return value
        return tuple(value)
