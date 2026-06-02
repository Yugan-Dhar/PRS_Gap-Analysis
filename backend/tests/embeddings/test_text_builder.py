"""Tests for embedding text builders."""

from __future__ import annotations

from app.embeddings.embedding_text_builder import (
    build_document_clause_text,
    build_document_section_text,
    build_query_text,
    build_requirement_text,
    normalize_embedding_text,
)
from app.schemas.extraction import DocumentClause, DocumentSection
from app.schemas.standards import Requirement, RequirementType


def _make_requirement(**overrides: object) -> Requirement:
    defaults: dict[str, object] = {
        "id": "req-1",
        "standard_code": "ITSAR",
        "standard_version": "2.0.0",
        "node_id": "node-1",
        "clause_id": "2.1.1",
        "title": "Authentication for Management Interfaces",
        "body": "The system shall enforce mutual authentication on management interfaces.",
        "requirement_type": RequirementType.COMMON,
    }
    defaults.update(overrides)
    return Requirement(**defaults)


def test_normalize_collapses_whitespace_and_preserves_paragraphs() -> None:
    raw = "  line one   has    spaces\n\n\n\nline two\t\there\n"
    normalized = normalize_embedding_text(raw)

    assert "    " not in normalized
    assert "\n\n\n" not in normalized
    assert normalized.startswith("line one has spaces")
    assert normalized.endswith("line two here")


def test_normalize_handles_empty() -> None:
    assert normalize_embedding_text("") == ""
    assert normalize_embedding_text("   \t  ") == ""


def test_requirement_text_prefers_embedding_text_field() -> None:
    req = _make_requirement(embedding_text="Custom canonical text for retrieval.")
    text = build_requirement_text(req)

    assert text == "Custom canonical text for retrieval."


def test_requirement_text_composes_title_hints_and_body() -> None:
    req = _make_requirement(
        domain="access-control",
        obligation="shall",
        requirement_text="System shall enforce MFA on all admin sessions.",
    )
    text = build_requirement_text(req)

    assert text.startswith("Authentication for Management Interfaces")
    assert "domain: access-control" in text
    assert "obligation: shall" in text
    assert "System shall enforce MFA on all admin sessions." in text


def test_requirement_text_falls_back_to_body() -> None:
    req = _make_requirement()
    text = build_requirement_text(req)

    assert "Authentication for Management Interfaces" in text
    assert "mutual authentication" in text


def test_document_clause_text_includes_section_title_when_provided() -> None:
    clause = DocumentClause(
        id="clause-1",
        section_id="section-1",
        title="MFA",
        body="The product shall support MFA with at least two factors.",
        order=0,
    )

    with_section = build_document_clause_text(clause, section_title="Authentication")
    without_section = build_document_clause_text(clause)

    assert "Authentication" in with_section
    assert "MFA" in with_section
    assert "Authentication" not in without_section
    assert "MFA" in without_section


def test_document_section_text_is_title_only() -> None:
    section = DocumentSection(
        id="section-1",
        title="Access Control",
        heading_level=1,
        order=0,
    )

    assert build_document_section_text(section) == "Access Control"


def test_query_text_is_normalized() -> None:
    assert build_query_text("  password   rotation  ") == "password rotation"
    assert build_query_text("") == ""
