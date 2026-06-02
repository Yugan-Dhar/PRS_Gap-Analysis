from pydantic import ValidationError

from app.schemas.document import Document, DocumentClause, DocumentSection


def test_document_validates_and_serializes() -> None:
    document = Document(
        id="doc-1",
        source_name="prs.pdf",
        media_type="application/pdf",
        checksum="abc123",
        language="en",
        page_count=12,
    )

    assert document.model_dump()["source_name"] == "prs.pdf"


def test_document_rejects_non_strict_page_count() -> None:
    try:
        Document(
            id="doc-1",
            source_name="prs.pdf",
            media_type="application/pdf",
            page_count="12",
        )
    except ValidationError as exc:
        assert "page_count" in str(exc)
    else:
        raise AssertionError("ValidationError was expected")


def test_document_section_rejects_invalid_level() -> None:
    try:
        DocumentSection(
            id="sec-1",
            document_id="doc-1",
            title="Overview",
            level=0,
            order=0,
            text="Some section text",
        )
    except ValidationError as exc:
        assert "level" in str(exc)
    else:
        raise AssertionError("ValidationError was expected")


def test_document_clause_serializes_optional_fields() -> None:
    clause = DocumentClause(
        id="clause-1",
        document_id="doc-1",
        section_id="sec-1",
        clause_number="2.1",
        title="Authentication",
        text="The system shall authenticate users.",
        order=1,
        page_start=3,
        page_end=3,
    )

    payload = clause.model_dump()

    assert payload["clause_number"] == "2.1"
    assert payload["page_start"] == 3
