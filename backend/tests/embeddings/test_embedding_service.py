"""Tests for the EmbeddingService orchestration."""

from __future__ import annotations

import pytest

from app.embeddings.cache import InMemoryEmbeddingCache
from app.embeddings.embedder import HashEmbedder
from app.embeddings.embedding_service import EmbeddingService
from app.embeddings.models import SourceType
from app.embeddings.vector_store import InMemoryVectorStore
from app.schemas.extraction import DocumentClause, DocumentSection
from app.schemas.standards import Requirement, RequirementType


def _service(dim: int = 128) -> tuple[EmbeddingService, HashEmbedder, InMemoryEmbeddingCache]:
    embedder = HashEmbedder(dim=dim)
    cache = InMemoryEmbeddingCache()
    store = InMemoryVectorStore(embedder.model_info)
    return EmbeddingService(embedder, store, cache=cache), embedder, cache


def _make_requirement(req_id: str, title: str, body: str, **extra: object) -> Requirement:
    payload: dict[str, object] = {
        "id": req_id,
        "standard_code": "ITSAR",
        "standard_version": "2.0.0",
        "node_id": "node-1",
        "clause_id": "2.1.1",
        "title": title,
        "body": body,
        "requirement_type": RequirementType.COMMON,
    }
    payload.update(extra)
    return Requirement(**payload)


def test_service_rejects_mismatched_embedder_and_store() -> None:
    embedder = HashEmbedder(dim=32)
    other = HashEmbedder(dim=32, name="other")
    store = InMemoryVectorStore(other.model_info)

    with pytest.raises(ValueError):
        EmbeddingService(embedder, store)


def test_embed_requirements_indexes_and_supports_retrieval() -> None:
    service, _embedder, _cache = _service()
    requirements = [
        _make_requirement("r1", "Password Rotation", "Passwords shall be rotated every 90 days."),
        _make_requirement("r2", "TLS Configuration", "TLS 1.2 or higher shall be enforced."),
    ]

    records = service.embed_requirements(requirements)

    assert {r.id for r in records} == {"r1", "r2"}
    assert all(r.source_type is SourceType.REQUIREMENT for r in records)
    assert all(r.metadata["standard_code"] == "ITSAR" for r in records)
    assert len(service.store) == 2

    result = service.retrieve("Passwords shall be rotated every 90 days.", top_k=2)
    assert result.hits[0].record_id == "r1"
    assert result.hits[0].score > result.hits[1].score
    assert result.hits[0].score <= 1.0


def test_embed_document_clauses_uses_section_title_context() -> None:
    service, _embedder, _cache = _service()
    section = DocumentSection(id="s1", title="Access Control", heading_level=1, order=0)
    clauses = [
        DocumentClause(
            id="c1",
            section_id="s1",
            title="MFA",
            body="The system shall require multi-factor authentication for admins.",
            order=0,
        )
    ]

    service.embed_document_sections([section], document_id="DOC-1")
    service.embed_document_clauses(
        clauses,
        section_titles={"s1": section.title},
        document_id="DOC-1",
    )

    result = service.retrieve(
        "multi-factor authentication for administrators",
        top_k=3,
        source_types=(SourceType.DOCUMENT_CLAUSE,),
    )
    assert result.hits
    assert result.hits[0].record_id == "c1"
    assert result.hits[0].metadata["document_id"] == "DOC-1"


def test_service_cache_skips_duplicate_embedder_calls() -> None:
    service, embedder, cache = _service()
    texts = ["alpha", "beta", "alpha"]

    service.embed_texts(texts)
    assert len(cache) == 2  # alpha + beta cached once each

    call_counter = {"count": 0}
    original = embedder.embed_texts

    def counting(batch):
        call_counter["count"] += len(list(batch))
        return original(list(batch))

    embedder.embed_texts = counting  # type: ignore[method-assign]
    service.embed_texts(["alpha", "beta", "gamma"])
    assert call_counter["count"] == 1  # only "gamma" was uncached


def test_retrieve_with_empty_query_returns_no_hits() -> None:
    service, _embedder, _cache = _service()
    result = service.retrieve("   ", top_k=5)
    assert result.hits == ()
    assert result.query == ""


def test_retrieve_respects_filters_by_standard() -> None:
    service, _embedder, _cache = _service()
    requirements = [
        _make_requirement(
            "r1",
            "Password Rotation",
            "Passwords shall be rotated every 90 days.",
            standard_code="ITSAR",
        ),
        _make_requirement(
            "r2",
            "Password Rotation",
            "Passwords shall be rotated every 90 days.",
            standard_code="IEC62443",
        ),
    ]
    service.embed_requirements(requirements)

    result = service.retrieve(
        "password rotation",
        top_k=5,
        filters={"standard_code": "ITSAR"},
    )
    assert [hit.record_id for hit in result.hits] == ["r1"]
