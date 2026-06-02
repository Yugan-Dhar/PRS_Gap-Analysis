"""Embedding client abstraction with pluggable backends.

All embedders return L2-normalized float32 vectors as numpy arrays so that
cosine similarity reduces to a single dot product downstream.
"""

from __future__ import annotations

import hashlib
import math
from abc import ABC, abstractmethod
from typing import Iterable

import numpy as np

from app.embeddings.models import EmbeddingModelInfo


def l2_normalize(matrix: np.ndarray) -> np.ndarray:
    """L2-normalize each row. Zero-rows are left as zero vectors."""

    if matrix.ndim == 1:
        norm = float(np.linalg.norm(matrix))
        if norm == 0.0:
            return matrix.astype(np.float32, copy=False)
        return (matrix / norm).astype(np.float32, copy=False)
    norms = np.linalg.norm(matrix, axis=1, keepdims=True)
    norms = np.where(norms == 0.0, 1.0, norms)
    return (matrix / norms).astype(np.float32, copy=False)


class Embedder(ABC):
    """Abstract embedder. Implementations must be deterministic given the same input."""

    @property
    @abstractmethod
    def model_info(self) -> EmbeddingModelInfo:
        """Identity metadata for caching and persistence keying."""

    @abstractmethod
    def embed_texts(self, texts: Iterable[str]) -> np.ndarray:
        """Return a (n, dim) float32 matrix. Normalized iff model_info.normalized."""

    def embed_text(self, text: str) -> np.ndarray:
        """Convenience wrapper returning a single 1D vector."""

        matrix = self.embed_texts([text])
        return matrix[0]


class HashEmbedder(Embedder):
    """Deterministic, dependency-free embedder for tests and offline pipelines.

    Uses sha256-derived pseudo-random projections per token. Not suitable for
    production retrieval quality; it exists so unit tests can run without
    downloading any model and still produce stable similarity scores.
    """

    def __init__(self, dim: int = 384, *, name: str = "hash-embedder") -> None:
        if dim < 8:
            raise ValueError("HashEmbedder dim must be >= 8.")
        self._dim = dim
        self._name = name

    @property
    def model_info(self) -> EmbeddingModelInfo:
        return EmbeddingModelInfo(
            provider="hash",
            name=self._name,
            dim=self._dim,
            normalized=True,
        )

    def embed_texts(self, texts: Iterable[str]) -> np.ndarray:
        texts_list = list(texts)
        if not texts_list:
            return np.zeros((0, self._dim), dtype=np.float32)
        matrix = np.zeros((len(texts_list), self._dim), dtype=np.float32)
        for row_index, text in enumerate(texts_list):
            tokens = text.lower().split()
            if not tokens:
                continue
            for token in tokens:
                digest = hashlib.sha256(token.encode("utf-8")).digest()
                for offset in range(self._dim):
                    byte = digest[offset % len(digest)]
                    matrix[row_index, offset] += (byte / 255.0) - 0.5
            matrix[row_index] /= math.sqrt(len(tokens))
        return l2_normalize(matrix)


class SentenceTransformerEmbedder(Embedder):
    """High-accuracy local embedder backed by sentence-transformers.

    Default model is all-MiniLM-L6-v2 (384-dim, fast, strong baseline). The
    sentence_transformers package is imported lazily so test environments and
    the import graph stay light.
    """

    def __init__(
        self,
        model_name: str = "sentence-transformers/all-MiniLM-L6-v2",
        *,
        dim: int = 384,
        device: str | None = None,
        batch_size: int = 32,
    ) -> None:
        self._model_name = model_name
        self._dim = dim
        self._batch_size = batch_size
        try:
            from sentence_transformers import SentenceTransformer
        except ImportError as exc:  # pragma: no cover - exercised only when dep missing
            raise ImportError(
                "sentence-transformers is required for SentenceTransformerEmbedder. "
                "Install it with: pip install sentence-transformers"
            ) from exc
        self._model = SentenceTransformer(model_name, device=device)

    @property
    def model_info(self) -> EmbeddingModelInfo:
        return EmbeddingModelInfo(
            provider="sentence_transformer",
            name=self._model_name,
            dim=self._dim,
            normalized=True,
        )

    def embed_texts(self, texts: Iterable[str]) -> np.ndarray:
        texts_list = list(texts)
        if not texts_list:
            return np.zeros((0, self._dim), dtype=np.float32)
        matrix = self._model.encode(
            texts_list,
            batch_size=self._batch_size,
            convert_to_numpy=True,
            normalize_embeddings=True,
            show_progress_bar=False,
        )
        return matrix.astype(np.float32, copy=False)


class OpenAIEmbedder(Embedder):
    """OpenAI-hosted embedder. Lazy-imported; requires OPENAI_API_KEY env var."""

    def __init__(
        self,
        model_name: str = "text-embedding-3-large",
        *,
        dim: int = 3072,
        batch_size: int = 128,
    ) -> None:
        self._model_name = model_name
        self._dim = dim
        self._batch_size = batch_size
        try:
            from openai import OpenAI
        except ImportError as exc:  # pragma: no cover - exercised only when dep missing
            raise ImportError(
                "openai is required for OpenAIEmbedder. Install with: pip install openai"
            ) from exc
        self._client = OpenAI()

    @property
    def model_info(self) -> EmbeddingModelInfo:
        return EmbeddingModelInfo(
            provider="openai",
            name=self._model_name,
            dim=self._dim,
            normalized=True,
        )

    def embed_texts(self, texts: Iterable[str]) -> np.ndarray:
        texts_list = list(texts)
        if not texts_list:
            return np.zeros((0, self._dim), dtype=np.float32)
        rows: list[list[float]] = []
        for start in range(0, len(texts_list), self._batch_size):
            chunk = texts_list[start : start + self._batch_size]
            response = self._client.embeddings.create(model=self._model_name, input=chunk)
            for item in response.data:
                rows.append(item.embedding)
        matrix = np.asarray(rows, dtype=np.float32)
        return l2_normalize(matrix)
