"""Standards schemas."""

from datetime import date
from enum import StrEnum

from pydantic import Field, field_validator

from app.schemas.base import StrictSchemaModel


class NodeType(StrEnum):
    """Supported normalized standard node types."""

    CHAPTER = "chapter"
    SECTION = "section"
    SUBSECTION = "subsection"
    GROUP = "group"
    REQUIREMENT = "requirement"


class RequirementType(StrEnum):
    """Normalized requirement classification."""

    COMMON = "common"
    SPECIFIC = "specific"
    SUPPLEMENTAL = "supplemental"


class ReferenceType(StrEnum):
    """Supported requirement reference categories."""

    STANDARD = "standard"
    REGULATION = "regulation"
    URL = "url"
    INTERNAL = "internal"


class Standard(StrictSchemaModel):
    """Standard family metadata."""

    code: str = Field(min_length=1)
    name: str = Field(min_length=1)
    family: str = Field(min_length=1)
    description: str | None = None


class StandardVersion(StrictSchemaModel):
    """Specific released version of a standard."""

    standard_code: str = Field(min_length=1)
    version: str = Field(min_length=1)
    source_format: str = Field(min_length=1)
    source_path: str = Field(min_length=1)
    release_date: date | None = None
    is_active: bool = True

    @field_validator("release_date", mode="before")
    @classmethod
    def parse_release_date(cls, value):
        if isinstance(value, str):
            return date.fromisoformat(value)
        return value

class StandardNode(StrictSchemaModel):
    """Normalized hierarchy node for a standard."""

    id: str = Field(min_length=1)
    standard_code: str = Field(min_length=1)
    standard_version: str = Field(min_length=1)
    node_type: NodeType
    identifier: str = Field(min_length=1)
    title: str = Field(min_length=1)
    parent_id: str | None = Field(default=None, min_length=1)
    order: int = Field(ge=0)
    page_start: int | None = Field(default=None, ge=1)
    page_end: int | None = Field(default=None, ge=1)

    @field_validator("node_type", mode="before")
    @classmethod
    def validate_node_type(cls, value: NodeType | str) -> NodeType:
        if isinstance(value, NodeType):
            return value
        return NodeType(value)


class RequirementReference(StrictSchemaModel):
    """Citation or external reference attached to a requirement."""

    type: ReferenceType
    label: str = Field(min_length=1)
    locator: str | None = Field(default=None, min_length=1)

    @field_validator("type", mode="before")
    @classmethod
    def validate_reference_type(cls, value: ReferenceType | str) -> ReferenceType:
        if isinstance(value, ReferenceType):
            return value
        return ReferenceType(value)


class Requirement(StrictSchemaModel):
    """Normalized standard requirement record."""

    id: str = Field(min_length=1)
    standard_code: str = Field(min_length=1)
    standard_version: str = Field(min_length=1)
    node_id: str = Field(min_length=1)
    clause_id: str = Field(min_length=1)
    title: str = Field(min_length=1)
    body: str = Field(min_length=1)
    requirement_type: RequirementType
    applicability_tags: tuple[str, ...] = ()
    references: tuple[RequirementReference, ...] = ()
    page_start: int | None = Field(default=None, ge=1)
    page_end: int | None = Field(default=None, ge=1)
    # Derived metadata for embeddings and analytics
    domain: str | None = None
    obligation: str | None = None
    requirement_text: str | None = None
    embedding_text: str | None = None

    @field_validator("requirement_type", mode="before")
    @classmethod
    def validate_requirement_type(
        cls,
        value: RequirementType | str,
    ) -> RequirementType:
        if isinstance(value, RequirementType):
            return value
        return RequirementType(value)

    @field_validator("applicability_tags", mode="before")
    @classmethod
    def validate_applicability_tags(
        cls,
        value: tuple[str, ...] | list[str],
    ) -> tuple[str, ...]:
        if isinstance(value, tuple):
            return value
        return tuple(value)

    @field_validator("references", mode="before")
    @classmethod
    def validate_references(
        cls,
        value: tuple[RequirementReference, ...] | list[RequirementReference | dict[str, str]],
    ) -> tuple[RequirementReference | dict[str, str], ...]:
        if isinstance(value, tuple):
            return value
        return tuple(value)
