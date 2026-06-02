"""Tests for the retrieval evaluation framework."""

from __future__ import annotations

import math

from app.embeddings.cache import InMemoryEmbeddingCache
from app.embeddings.embedder import HashEmbedder
from app.embeddings.embedding_service import EmbeddingService
from app.embeddings.evaluation import LabeledQuery, evaluate_service
from app.embeddings.vector_store import InMemoryVectorStore
from app.schemas.standards import Requirement, RequirementType


def _make_requirement(req_id: str, title: str, body: str) -> Requirement:
    return Requirement(
        id=req_id,
        standard_code="ITSAR",
        standard_version="2.0.0",
        node_id="node-1",
        clause_id="2.1.1",
        title=title,
        body=body,
        requirement_type=RequirementType.COMMON,
    )


def _build_service() -> EmbeddingService:
    embedder = HashEmbedder(dim=256)
    store = InMemoryVectorStore(embedder.model_info)
    service = EmbeddingService(embedder, store, cache=InMemoryEmbeddingCache())
    requirements = [
        _make_requirement(
            "r1",
            "Password Rotation Policy",
            "Passwords shall be rotated every 90 days for all privileged accounts.",
        ),
        _make_requirement(
            "r2",
            "TLS Configuration",
            "TLS 1.2 or higher shall be enforced for all encrypted channels.",
        ),
        _make_requirement(
            "r3",
            "Audit Logging",
            "All administrative actions shall be logged with tamper-evident storage.",
        ),
    ]
    service.embed_requirements(requirements)
    return service


def test_evaluate_reports_aggregate_metrics() -> None:
    service = _build_service()
    queries = [
        LabeledQuery(
            query_id="q1",
            query="Passwords shall be rotated every 90 days for all privileged accounts.",
            relevant_ids=("r1",),
        ),
        LabeledQuery(
            query_id="q2",
            query="TLS 1.2 or higher shall be enforced for all encrypted channels.",
            relevant_ids=("r2",),
        ),
    ]

    report = evaluate_service(service, queries, k=3)

    assert report.num_queries == 2
    assert math.isclose(report.recall_at_k, 1.0, abs_tol=1e-5)
    assert math.isclose(report.mrr_at_k, 1.0, abs_tol=1e-5)
    assert math.isclose(report.ndcg_at_k, 1.0, abs_tol=1e-5)
    assert report.model_id == service.model_info.model_id
    assert len(report.per_query) == 2


def test_evaluate_handles_missing_relevant_items() -> None:
    service = _build_service()
    queries = [
        LabeledQuery(
            query_id="q1",
            query="completely unrelated random text xyzzy",
            relevant_ids=("r1",),
        ),
    ]

    report = evaluate_service(service, queries, k=1)
    pq = report.per_query[0]

    # The miss may or may not occur (HashEmbedder is not semantic),
    # but the metric must be in [0, 1] and consistent across each other.
    assert 0.0 <= pq.recall_at_k <= 1.0
    assert 0.0 <= pq.mrr_at_k <= 1.0
    assert 0.0 <= pq.ndcg_at_k <= 1.0
    if pq.retrieved_ids and pq.retrieved_ids[0] == "r1":
        assert pq.recall_at_k == 1.0
        assert pq.mrr_at_k == 1.0


def test_evaluate_empty_query_set_returns_zero_metrics() -> None:
    service = _build_service()
    report = evaluate_service(service, [], k=5)

    assert report.num_queries == 0
    assert report.recall_at_k == 0.0
    assert report.mrr_at_k == 0.0
    assert report.ndcg_at_k == 0.0
    assert report.per_query == ()
