"""Tests for the vector store."""

from __future__ import annotations

import math
from pathlib import Path

import numpy as np
import pytest

from app.embeddings.embedder import HashEmbedder
from app.embeddings.models import (
    EmbeddingVector,
    SourceType,
    VectorRecord,
)
from app.embeddings.vector_store import (
    InMemoryVectorStore,
    VectorStoreError,
)


def _record(
    embedder: HashEmbedder,
    *,
    record_id: str,
    text: str,
    source_type: SourceType = SourceType.REQUIREMENT,
    metadata: dict[str, str] | None = None,
) -> VectorRecord:
    vector_row = embedder.embed_text(text)
    return VectorRecord(
        id=record_id,
        source_type=source_type,
        text=text,
        vector=EmbeddingVector(
            values=tuple(float(v) for v in vector_row.tolist()),
            model_info=embedder.model_info,
        ),
        metadata=metadata or {},
    )


def test_store_add_and_search_returns_self_with_score_one() -> None:
    embedder = HashEmbedder(dim=64)
    store = InMemoryVectorStore(embedder.model_info)
    store.add(
        [
            _record(embedder, record_id="r1", text="password rotation policy"),
            _record(embedder, record_id="r2", text="tls certificate management"),
        ]
    )

    query_vec = embedder.embed_text("password rotation policy")
    hits = store.search(query_vec, top_k=2)

    assert len(hits) == 2
    assert hits[0].record_id == "r1"
    assert math.isclose(hits[0].score, 1.0, abs_tol=1e-5)
    assert hits[0].rank == 1
    assert hits[1].rank == 2


def test_store_rejects_duplicate_id() -> None:
    embedder = HashEmbedder(dim=32)
    store = InMemoryVectorStore(embedder.model_info)
    store.add([_record(embedder, record_id="r1", text="alpha")])

    with pytest.raises(VectorStoreError):
        store.add([_record(embedder, record_id="r1", text="alpha")])


def test_store_rejects_mismatched_model_or_dim() -> None:
    embedder = HashEmbedder(dim=32)
    other = HashEmbedder(dim=32, name="different")
    store = InMemoryVectorStore(embedder.model_info)

    bad_record = _record(other, record_id="r1", text="alpha")
    with pytest.raises(VectorStoreError):
        store.add([bad_record])


def test_store_filters_by_metadata_and_source_type() -> None:
    embedder = HashEmbedder(dim=64)
    store = InMemoryVectorStore(embedder.model_info)
    store.add(
        [
            _record(
                embedder,
                record_id="req-1",
                text="password rotation",
                source_type=SourceType.REQUIREMENT,
                metadata={"standard_code": "ITSAR"},
            ),
            _record(
                embedder,
                record_id="req-2",
                text="password rotation",
                source_type=SourceType.REQUIREMENT,
                metadata={"standard_code": "IEC62443"},
            ),
            _record(
                embedder,
                record_id="clause-1",
                text="password rotation",
                source_type=SourceType.DOCUMENT_CLAUSE,
                metadata={"standard_code": "ITSAR"},
            ),
        ]
    )

    query_vec = embedder.embed_text("password rotation")

    filtered = store.search(
        query_vec,
        top_k=5,
        filters={"standard_code": "ITSAR"},
        source_types=(SourceType.REQUIREMENT,),
    )
    assert [hit.record_id for hit in filtered] == ["req-1"]

    by_type = store.search(query_vec, top_k=5, source_types=(SourceType.DOCUMENT_CLAUSE,))
    assert [hit.record_id for hit in by_type] == ["clause-1"]


def test_store_empty_returns_no_hits() -> None:
    embedder = HashEmbedder(dim=32)
    store = InMemoryVectorStore(embedder.model_info)
    hits = store.search(embedder.embed_text("anything"), top_k=5)
    assert hits == []


def test_store_save_and_load_round_trip(tmp_path: Path) -> None:
    embedder = HashEmbedder(dim=48)
    store = InMemoryVectorStore(embedder.model_info)
    store.add(
        [
            _record(embedder, record_id="r1", text="alpha policy"),
            _record(
                embedder,
                record_id="r2",
                text="beta enforcement",
                metadata={"standard_code": "ITSAR"},
            ),
        ]
    )
    out_dir = tmp_path / "store"
    store.save(out_dir)

    assert (out_dir / "vectors.npy").exists()
    assert (out_dir / "metadata.jsonl").exists()
    assert (out_dir / "model_info.json").exists()

    reloaded = InMemoryVectorStore.load(out_dir)
    assert len(reloaded) == 2
    query_vec = embedder.embed_text("alpha policy")
    hits = reloaded.search(query_vec, top_k=1)
    assert hits[0].record_id == "r1"
    assert math.isclose(hits[0].score, 1.0, abs_tol=1e-4)


def test_store_rejects_wrong_query_dim() -> None:
    embedder = HashEmbedder(dim=32)
    store = InMemoryVectorStore(embedder.model_info)
    store.add([_record(embedder, record_id="r1", text="alpha")])

    with pytest.raises(VectorStoreError):
        store.search(np.zeros(16, dtype=np.float32), top_k=1)
