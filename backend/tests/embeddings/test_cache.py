"""Tests for embedding caches."""

from __future__ import annotations

from pathlib import Path

import numpy as np

from app.embeddings.cache import (
    InMemoryEmbeddingCache,
    JsonlEmbeddingCache,
    cache_key,
)


def test_cache_key_is_stable_and_model_scoped() -> None:
    key_a = cache_key("modelA", "hello")
    key_b = cache_key("modelA", "hello")
    key_c = cache_key("modelB", "hello")
    key_d = cache_key("modelA", "different text")

    assert key_a == key_b
    assert key_a != key_c
    assert key_a != key_d


def test_in_memory_cache_round_trip() -> None:
    cache = InMemoryEmbeddingCache()
    vector = np.array([0.1, 0.2, 0.3], dtype=np.float32)

    assert cache.get("model:1:3", "text") is None
    cache.put("model:1:3", "text", vector)
    cached = cache.get("model:1:3", "text")

    assert cached is not None
    assert np.allclose(cached, vector)
    assert len(cache) == 1


def test_in_memory_cache_returns_copies() -> None:
    cache = InMemoryEmbeddingCache()
    vector = np.array([1.0, 2.0], dtype=np.float32)
    cache.put("m", "t", vector)

    cached = cache.get("m", "t")
    assert cached is not None
    cached[0] = 999.0

    refetched = cache.get("m", "t")
    assert refetched is not None
    assert float(refetched[0]) == 1.0


def test_get_many_reports_misses_in_order() -> None:
    cache = InMemoryEmbeddingCache()
    cache.put("m", "alpha", np.array([1.0, 0.0], dtype=np.float32))
    cache.put("m", "gamma", np.array([0.0, 1.0], dtype=np.float32))

    cached, misses = cache.get_many("m", ["alpha", "beta", "gamma", "delta"])

    assert cached[0] is not None
    assert cached[1] is None
    assert cached[2] is not None
    assert cached[3] is None
    assert misses == [1, 3]


def test_jsonl_cache_persists_across_instances(tmp_path: Path) -> None:
    path = tmp_path / "cache.jsonl"
    cache = JsonlEmbeddingCache(path)
    vector = np.array([0.5, 0.5, 0.5, 0.5], dtype=np.float32)
    cache.put("m:test:4", "policy", vector)
    cache.put("m:test:4", "rotation", np.array([0.1, 0.2, 0.3, 0.4], dtype=np.float32))

    reloaded = JsonlEmbeddingCache(path)
    cached = reloaded.get("m:test:4", "policy")
    assert cached is not None
    assert np.allclose(cached, vector)
    assert len(reloaded) == 2


def test_jsonl_cache_skips_malformed_lines(tmp_path: Path) -> None:
    path = tmp_path / "cache.jsonl"
    path.write_text("not-json\n\n", encoding="utf-8")

    cache = JsonlEmbeddingCache(path)
    assert len(cache) == 0
    assert cache.get("m", "anything") is None
