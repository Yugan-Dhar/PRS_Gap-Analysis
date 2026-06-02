"""Vector storage abstraction with exact-cosine retrieval.

Storage layout for persistence is ``vectors.npy`` (float32 matrix) plus
``metadata.jsonl`` (one record per row, preserving insertion order). This keeps
the corpus introspectable and avoids opaque binary formats.
"""

from __future__ import annotations

import json
from abc import ABC, abstractmethod
from pathlib import Path

import numpy as np

from app.embeddings.embedder import l2_normalize
from app.embeddings.models import (
    EmbeddingModelInfo,
    RetrievalHit,
    SourceType,
    VectorRecord,
)


class VectorStoreError(ValueError):
    """Raised when a vector store operation violates invariants."""


class VectorStore(ABC):
    """Abstract vector store contract."""

    @property
    @abstractmethod
    def model_info(self) -> EmbeddingModelInfo: ...

    @abstractmethod
    def add(self, records: list[VectorRecord]) -> None: ...

    @abstractmethod
    def search(
        self,
        query_vector: np.ndarray,
        *,
        top_k: int = 10,
        filters: dict[str, str] | None = None,
        source_types: tuple[SourceType, ...] | None = None,
    ) -> list[RetrievalHit]: ...

    @abstractmethod
    def __len__(self) -> int: ...


class InMemoryVectorStore(VectorStore):
    """Exact-cosine vector store backed by a numpy matrix.

    Vectors are assumed L2-normalized; cosine similarity is computed as a single
    matrix-vector dot product. Filters are applied with a boolean mask so
    relevance ordering remains exact.
    """

    def __init__(self, model_info: EmbeddingModelInfo) -> None:
        self._model_info = model_info
        self._matrix: np.ndarray = np.zeros((0, model_info.dim), dtype=np.float32)
        self._records: list[VectorRecord] = []
        self._id_index: dict[str, int] = {}

    @property
    def model_info(self) -> EmbeddingModelInfo:
        return self._model_info

    def add(self, records: list[VectorRecord]) -> None:
        if not records:
            return
        new_rows: list[np.ndarray] = []
        for record in records:
            if record.vector.model_info.model_id != self._model_info.model_id:
                raise VectorStoreError(
                    f"Record '{record.id}' uses model "
                    f"'{record.vector.model_info.model_id}' but store is "
                    f"'{self._model_info.model_id}'."
                )
            if len(record.vector.values) != self._model_info.dim:
                raise VectorStoreError(
                    f"Record '{record.id}' has dim {len(record.vector.values)} "
                    f"but store dim is {self._model_info.dim}."
                )
            if record.id in self._id_index:
                raise VectorStoreError(f"Duplicate record id: {record.id}")
            self._id_index[record.id] = len(self._records)
            self._records.append(record)
            new_rows.append(np.asarray(record.vector.values, dtype=np.float32))
        appended = np.vstack(new_rows)
        if self._model_info.normalized:
            appended = l2_normalize(appended)
        self._matrix = (
            appended if self._matrix.shape[0] == 0 else np.vstack([self._matrix, appended])
        )

    def search(
        self,
        query_vector: np.ndarray,
        *,
        top_k: int = 10,
        filters: dict[str, str] | None = None,
        source_types: tuple[SourceType, ...] | None = None,
    ) -> list[RetrievalHit]:
        if self._matrix.shape[0] == 0 or top_k <= 0:
            return []
        if query_vector.shape[-1] != self._model_info.dim:
            raise VectorStoreError(
                f"Query dim {query_vector.shape[-1]} != store dim {self._model_info.dim}."
            )
        query = query_vector.astype(np.float32, copy=False)
        if self._model_info.normalized:
            query = l2_normalize(query)
        scores = self._matrix @ query
        mask = self._build_mask(filters, source_types)
        if mask is not None:
            scores = np.where(mask, scores, -np.inf)
        eligible = int(np.sum(mask)) if mask is not None else len(self._records)
        if eligible == 0:
            return []
        k = min(top_k, eligible)
        top_idx = np.argpartition(-scores, k - 1)[:k]
        top_idx = top_idx[np.argsort(-scores[top_idx])]
        hits: list[RetrievalHit] = []
        for rank, row in enumerate(top_idx, start=1):
            record = self._records[int(row)]
            raw_score = float(scores[int(row)])
            clamped = max(-1.0, min(1.0, raw_score))
            hits.append(
                RetrievalHit(
                    record_id=record.id,
                    source_type=record.source_type,
                    text=record.text,
                    score=clamped,
                    rank=rank,
                    metadata=dict(record.metadata),
                )
            )
        return hits

    def _build_mask(
        self,
        filters: dict[str, str] | None,
        source_types: tuple[SourceType, ...] | None,
    ) -> np.ndarray | None:
        if not filters and not source_types:
            return None
        mask = np.ones(len(self._records), dtype=bool)
        if source_types:
            allowed = {st.value for st in source_types}
            for index, record in enumerate(self._records):
                if record.source_type.value not in allowed:
                    mask[index] = False
        if filters:
            for index, record in enumerate(self._records):
                if not mask[index]:
                    continue
                for key, value in filters.items():
                    if record.metadata.get(key) != value:
                        mask[index] = False
                        break
        return mask

    def __len__(self) -> int:
        return len(self._records)

    def save(self, directory: Path) -> None:
        """Persist matrix + metadata to ``directory``."""

        directory = Path(directory)
        directory.mkdir(parents=True, exist_ok=True)
        np.save(directory / "vectors.npy", self._matrix)
        with (directory / "metadata.jsonl").open("w", encoding="utf-8") as handle:
            for record in self._records:
                payload = {
                    "id": record.id,
                    "source_type": record.source_type.value,
                    "text": record.text,
                    "metadata": dict(record.metadata),
                }
                handle.write(json.dumps(payload) + "\n")
        with (directory / "model_info.json").open("w", encoding="utf-8") as handle:
            json.dump(self._model_info.model_dump(mode="json"), handle, indent=2)

    @classmethod
    def load(cls, directory: Path) -> "InMemoryVectorStore":
        """Reload a persisted store. Vectors are bound to the saved model info."""

        directory = Path(directory)
        with (directory / "model_info.json").open("r", encoding="utf-8") as handle:
            model_info = EmbeddingModelInfo.model_validate(json.load(handle))
        store = cls(model_info)
        matrix = np.load(directory / "vectors.npy").astype(np.float32, copy=False)
        records: list[VectorRecord] = []
        with (directory / "metadata.jsonl").open("r", encoding="utf-8") as handle:
            for line, row in zip(handle, matrix):
                payload = json.loads(line)
                from app.embeddings.models import EmbeddingVector

                records.append(
                    VectorRecord(
                        id=payload["id"],
                        source_type=payload["source_type"],
                        text=payload["text"],
                        vector=EmbeddingVector(
                            values=tuple(float(v) for v in row.tolist()),
                            model_info=model_info,
                        ),
                        metadata=dict(payload.get("metadata", {})),
                    )
                )
        store._records = records
        store._id_index = {record.id: index for index, record in enumerate(records)}
        store._matrix = matrix
        return store
