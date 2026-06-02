"""Build canonical embedding text for documents and standards.

The output of these builders is what gets sent to the embedder. Keeping the
construction deterministic and centralized is critical for caching, reproducible
retrieval, and meaningful benchmark comparisons across embedders.
"""

from __future__ import annotations

import re

from app.schemas.extraction import DocumentClause, DocumentSection
from app.schemas.standards import Requirement


_WHITESPACE_PATTERN = re.compile(r"[\t\r\f\v ]+")
_MULTI_NEWLINE_PATTERN = re.compile(r"\n{3,}")


def normalize_embedding_text(text: str) -> str:
    """Collapse redundant whitespace while preserving sentence and list structure."""

    if not text:
        return ""
    collapsed = _WHITESPACE_PATTERN.sub(" ", text)
    collapsed = _MULTI_NEWLINE_PATTERN.sub("\n\n", collapsed)
    return collapsed.strip()


def build_requirement_text(requirement: Requirement) -> str:
    """Compose embedding text for a standard requirement.

    Prefers the precomputed `embedding_text` field on the requirement, falling
    back to a structured composition of title, optional domain/obligation hints,
    and body. Casing is preserved because most modern encoders are case-sensitive.
    """

    if requirement.embedding_text:
        return normalize_embedding_text(requirement.embedding_text)

    parts: list[str] = [requirement.title.strip()]

    hints: list[str] = []
    if requirement.domain:
        hints.append(f"domain: {requirement.domain.strip()}")
    if requirement.obligation:
        hints.append(f"obligation: {requirement.obligation.strip()}")
    if hints:
        parts.append(" | ".join(hints))

    body = (requirement.requirement_text or requirement.body).strip()
    parts.append(body)

    return normalize_embedding_text("\n\n".join(part for part in parts if part))


def build_document_clause_text(
    clause: DocumentClause,
    *,
    section_title: str | None = None,
) -> str:
    """Compose embedding text for a parsed document clause.

    Including the parent section title gives the encoder more context for short
    or ambiguous clauses, which materially improves retrieval recall.
    """

    parts: list[str] = []
    if section_title:
        parts.append(section_title.strip())
    parts.append(clause.title.strip())
    parts.append(clause.body.strip())
    return normalize_embedding_text("\n\n".join(part for part in parts if part))


def build_document_section_text(section: DocumentSection) -> str:
    """Compose embedding text for a parsed document section header."""

    return normalize_embedding_text(section.title.strip())


def build_query_text(query: str) -> str:
    """Normalize a free-text query before embedding."""

    return normalize_embedding_text(query)
