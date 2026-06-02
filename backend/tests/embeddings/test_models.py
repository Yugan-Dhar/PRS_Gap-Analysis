"""Tests for embedding pydantic schemas."""

from __future__ import annotations

import pytest
from pydantic import ValidationError

from app.embeddings.models import (
    EmbeddingModelInfo,
    EmbeddingVector,
    RetrievalHit,
    SourceType,
    VectorRecord,
)


def _info(dim: int = 4) -> EmbeddingModelInfo:
    return EmbeddingModelInfo(provider="hash", name="test", dim=dim, normalized=True)


def test_model_info_model_id_is_composite() -> None:
    info = EmbeddingModelInfo(provider="openai", name="text-embed-3", dim=1024)
    assert info.model_id == "openai:text-embed-3:1024"


def test_vector_check_dim_passes_when_aligned() -> None:
    info = _info(3)
    vector = EmbeddingVector(values=(0.1, 0.2, 0.3), model_info=info)
    vector.check_dim()  # should not raise


def test_vector_check_dim_raises_when_mismatched() -> None:
    info = _info(3)
    vector = EmbeddingVector(values=(0.1, 0.2), model_info=info)
    with pytest.raises(ValueError):
        vector.check_dim()


def test_vector_coerces_list_to_tuple() -> None:
    info = _info(2)
    vector = EmbeddingVector(values=[0.5, 0.5], model_info=info)
    assert isinstance(vector.values, tuple)


def test_vector_record_validates_source_type_from_string() -> None:
    info = _info(2)
    record = VectorRecord(
        id="r1",
        source_type="requirement",
        text="x",
        vector=EmbeddingVector(values=(0.1, 0.2), model_info=info),
    )
    assert record.source_type is SourceType.REQUIREMENT


def test_vector_record_rejects_empty_id() -> None:
    info = _info(2)
    with pytest.raises(ValidationError):
        VectorRecord(
            id="",
            source_type=SourceType.REQUIREMENT,
            text="x",
            vector=EmbeddingVector(values=(0.1, 0.2), model_info=info),
        )


def test_retrieval_hit_score_must_be_in_unit_range() -> None:
    with pytest.raises(ValidationError):
        RetrievalHit(
            record_id="r1",
            source_type=SourceType.REQUIREMENT,
            text="x",
            score=2.0,
            rank=1,
        )
