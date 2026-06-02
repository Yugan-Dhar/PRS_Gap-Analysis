"""Content-hash embedding cache.

The cache is keyed by ``(model_id, sha256(text))`` so swapping or upgrading the
embedder never reuses a stale vector. Persistent backends use JSONL so the cache
is human-inspectable and survives process restarts.
"""

from __future__ import annotations

import hashlib
import json
import threading
from abc import ABC, abstractmethod
from pathlib import Path

import numpy as np


def _hash_text(text: str) -> str:
    return hashlib.sha256(text.encode("utf-8")).hexdigest()


def cache_key(model_id: str, text: str) -> str:
    """Stable cache key for a (model, text) pair."""

    return f"{model_id}::{_hash_text(text)}"


class EmbeddingCache(ABC):
    """Abstract embedding cache."""

    @abstractmethod
    def get(self, model_id: str, text: str) -> np.ndarray | None:
        """Return a cached vector or None on miss."""

    @abstractmethod
    def put(self, model_id: str, text: str, vector: np.ndarray) -> None:
        """Persist a vector for future calls."""

    def get_many(
        self,
        model_id: str,
        texts: list[str],
    ) -> tuple[list[np.ndarray | None], list[int]]:
        """Return cached vectors and the positions that missed the cache."""

        vectors: list[np.ndarray | None] = []
        misses: list[int] = []
        for index, text in enumerate(texts):
            cached = self.get(model_id, text)
            vectors.append(cached)
            if cached is None:
                misses.append(index)
        return vectors, misses


class InMemoryEmbeddingCache(EmbeddingCache):
    """Process-local cache. Safe for single-process pipelines and tests."""

    def __init__(self) -> None:
        self._store: dict[str, np.ndarray] = {}
        self._lock = threading.Lock()

    def get(self, model_id: str, text: str) -> np.ndarray | None:
        with self._lock:
            cached = self._store.get(cache_key(model_id, text))
        return None if cached is None else cached.copy()

    def put(self, model_id: str, text: str, vector: np.ndarray) -> None:
        with self._lock:
            self._store[cache_key(model_id, text)] = vector.astype(np.float32, copy=True)

    def __len__(self) -> int:
        with self._lock:
            return len(self._store)


class JsonlEmbeddingCache(EmbeddingCache):
    """Append-only JSONL cache that also keeps an in-memory mirror.

    Each line stores ``{"key": <cache_key>, "vector": [..]}``. Re-loading on
    construction rebuilds the mirror from disk. The latest entry for any given
    key wins on conflict.
    """

    def __init__(self, path: Path) -> None:
        self._path = Path(path)
        self._mirror: dict[str, np.ndarray] = {}
        self._lock = threading.Lock()
        self._load()

    def _load(self) -> None:
        if not self._path.exists():
            return
        with self._path.open("r", encoding="utf-8") as handle:
            for line in handle:
                line = line.strip()
                if not line:
                    continue
                try:
                    entry = json.loads(line)
                except json.JSONDecodeError:
                    continue
                key = entry.get("key")
                vector = entry.get("vector")
                if not isinstance(key, str) or not isinstance(vector, list):
                    continue
                self._mirror[key] = np.asarray(vector, dtype=np.float32)

    def get(self, model_id: str, text: str) -> np.ndarray | None:
        with self._lock:
            cached = self._mirror.get(cache_key(model_id, text))
        return None if cached is None else cached.copy()

    def put(self, model_id: str, text: str, vector: np.ndarray) -> None:
        key = cache_key(model_id, text)
        record = {"key": key, "vector": vector.astype(float).tolist()}
        with self._lock:
            self._mirror[key] = vector.astype(np.float32, copy=True)
            self._path.parent.mkdir(parents=True, exist_ok=True)
            with self._path.open("a", encoding="utf-8") as handle:
                handle.write(json.dumps(record) + "\n")

    def __len__(self) -> int:
        with self._lock:
            return len(self._mirror)
