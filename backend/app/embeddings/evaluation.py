"""Retrieval evaluation framework.

Computes Recall@k, MRR@k, and nDCG@k against a labeled set of
``(query, relevant_ids)`` pairs. The same harness drives benchmarking when we
need to compare embedders (e.g. all-MiniLM-L6-v2 vs BGE-Large) on the same
corpus and queries.
"""

from __future__ import annotations

import math
from typing import Sequence

from pydantic import Field

from app.embeddings.embedding_service import EmbeddingService
from app.embeddings.models import SourceType
from app.schemas.base import StrictSchemaModel


class LabeledQuery(StrictSchemaModel):
    """A single evaluation query with its ground-truth relevant record ids."""

    query_id: str = Field(min_length=1)
    query: str = Field(min_length=1)
    relevant_ids: tuple[str, ...]
    description: str | None = None


class QueryEvaluation(StrictSchemaModel):
    """Per-query metrics produced by the evaluator."""

    query_id: str
    query: str
    relevant_ids: tuple[str, ...]
    retrieved_ids: tuple[str, ...]
    recall_at_k: float = Field(ge=0.0, le=1.0)
    mrr_at_k: float = Field(ge=0.0, le=1.0)
    ndcg_at_k: float = Field(ge=0.0, le=1.0)


class EvaluationReport(StrictSchemaModel):
    """Aggregated evaluation report across all queries."""

    model_id: str
    k: int = Field(ge=1)
    num_queries: int = Field(ge=0)
    recall_at_k: float = Field(ge=0.0, le=1.0)
    mrr_at_k: float = Field(ge=0.0, le=1.0)
    ndcg_at_k: float = Field(ge=0.0, le=1.0)
    per_query: tuple[QueryEvaluation, ...] = ()


def _recall_at_k(relevant: set[str], retrieved: Sequence[str], k: int) -> float:
    if not relevant:
        return 0.0
    top_k = retrieved[:k]
    hits = sum(1 for record_id in top_k if record_id in relevant)
    return hits / len(relevant)


def _mrr_at_k(relevant: set[str], retrieved: Sequence[str], k: int) -> float:
    for index, record_id in enumerate(retrieved[:k], start=1):
        if record_id in relevant:
            return 1.0 / index
    return 0.0


def _dcg(gains: Sequence[float]) -> float:
    return sum(gain / math.log2(index + 2) for index, gain in enumerate(gains))


def _ndcg_at_k(relevant: set[str], retrieved: Sequence[str], k: int) -> float:
    if not relevant:
        return 0.0
    gains = [1.0 if record_id in relevant else 0.0 for record_id in retrieved[:k]]
    dcg = _dcg(gains)
    ideal_hits = min(len(relevant), k)
    ideal_gains = [1.0] * ideal_hits
    idcg = _dcg(ideal_gains)
    return 0.0 if idcg == 0.0 else dcg / idcg


def evaluate_service(
    service: EmbeddingService,
    queries: Sequence[LabeledQuery],
    *,
    k: int = 10,
    filters: dict[str, str] | None = None,
    source_types: tuple[SourceType, ...] | None = None,
) -> EvaluationReport:
    """Run all labeled queries through ``service`` and aggregate metrics."""

    if k < 1:
        raise ValueError("k must be >= 1.")
    per_query: list[QueryEvaluation] = []
    sum_recall = 0.0
    sum_mrr = 0.0
    sum_ndcg = 0.0
    for labeled in queries:
        result = service.retrieve(
            labeled.query,
            top_k=k,
            filters=filters,
            source_types=source_types,
        )
        retrieved_ids = tuple(hit.record_id for hit in result.hits)
        relevant = set(labeled.relevant_ids)
        recall = _recall_at_k(relevant, retrieved_ids, k)
        mrr = _mrr_at_k(relevant, retrieved_ids, k)
        ndcg = _ndcg_at_k(relevant, retrieved_ids, k)
        per_query.append(
            QueryEvaluation(
                query_id=labeled.query_id,
                query=labeled.query,
                relevant_ids=labeled.relevant_ids,
                retrieved_ids=retrieved_ids,
                recall_at_k=recall,
                mrr_at_k=mrr,
                ndcg_at_k=ndcg,
            )
        )
        sum_recall += recall
        sum_mrr += mrr
        sum_ndcg += ndcg
    n = len(per_query)
    return EvaluationReport(
        model_id=service.model_info.model_id,
        k=k,
        num_queries=n,
        recall_at_k=(sum_recall / n) if n else 0.0,
        mrr_at_k=(sum_mrr / n) if n else 0.0,
        ndcg_at_k=(sum_ndcg / n) if n else 0.0,
        per_query=tuple(per_query),
    )
