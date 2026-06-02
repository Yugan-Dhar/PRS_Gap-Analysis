"""Tests for the embedder layer."""

from __future__ import annotations

import math

import numpy as np
import pytest

from app.embeddings.embedder import HashEmbedder, l2_normalize


def test_hash_embedder_produces_normalized_vectors() -> None:
    embedder = HashEmbedder(dim=64)
    matrix = embedder.embed_texts(["hello world", "another sentence"])

    assert matrix.shape == (2, 64)
    assert matrix.dtype == np.float32
    for row in matrix:
        assert math.isclose(float(np.linalg.norm(row)), 1.0, abs_tol=1e-5)


def test_hash_embedder_is_deterministic() -> None:
    embedder = HashEmbedder(dim=64)
    first = embedder.embed_texts(["password must be rotated every 90 days"])
    second = embedder.embed_texts(["password must be rotated every 90 days"])

    assert np.allclose(first, second)


def test_hash_embedder_distinguishes_semantically_different_texts() -> None:
    embedder = HashEmbedder(dim=128)
    matrix = embedder.embed_texts(
        [
            "password rotation policy",
            "password rotation policy",
            "tls certificate management",
        ]
    )

    same_score = float(matrix[0] @ matrix[1])
    diff_score = float(matrix[0] @ matrix[2])

    assert math.isclose(same_score, 1.0, abs_tol=1e-5)
    assert diff_score < same_score


def test_hash_embedder_handles_empty_input() -> None:
    embedder = HashEmbedder(dim=32)
    matrix = embedder.embed_texts([])
    assert matrix.shape == (0, 32)


def test_hash_embedder_handles_empty_string_row() -> None:
    embedder = HashEmbedder(dim=32)
    matrix = embedder.embed_texts(["", "non-empty"])
    assert matrix.shape == (2, 32)
    assert float(np.linalg.norm(matrix[0])) == 0.0
    assert math.isclose(float(np.linalg.norm(matrix[1])), 1.0, abs_tol=1e-5)


def test_hash_embedder_rejects_small_dim() -> None:
    with pytest.raises(ValueError):
        HashEmbedder(dim=4)


def test_l2_normalize_matrix_and_vector() -> None:
    matrix = np.array([[3.0, 4.0], [0.0, 0.0], [1.0, 0.0]], dtype=np.float32)
    normalized = l2_normalize(matrix)

    assert math.isclose(float(np.linalg.norm(normalized[0])), 1.0, abs_tol=1e-5)
    assert float(np.linalg.norm(normalized[1])) == 0.0
    assert math.isclose(float(np.linalg.norm(normalized[2])), 1.0, abs_tol=1e-5)

    vector = np.array([0.0, 5.0, 0.0], dtype=np.float32)
    assert math.isclose(float(np.linalg.norm(l2_normalize(vector))), 1.0, abs_tol=1e-5)


def test_hash_embedder_model_info_identity() -> None:
    embedder = HashEmbedder(dim=128, name="hash-test")
    info = embedder.model_info

    assert info.provider == "hash"
    assert info.name == "hash-test"
    assert info.dim == 128
    assert info.normalized is True
    assert info.model_id == "hash:hash-test:128"
