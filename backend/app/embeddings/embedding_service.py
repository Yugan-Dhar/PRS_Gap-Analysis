"""High-level orchestration of embedding generation and retrieval."""

from __future__ import annotations

from typing import Iterable, Sequence

import numpy as np

from app.embeddings.cache import EmbeddingCache
from app.embeddings.embedder import Embedder
from app.embeddings.embedding_text_builder import (
    build_document_clause_text,
    build_document_section_text,
    build_query_text,
    build_requirement_text,
)
from app.embeddings.models import (
    EmbeddingModelInfo,
    EmbeddingVector,
    RetrievalHit,
    RetrievalResult,
    SourceType,
    VectorRecord,
)
from app.embeddings.vector_store import VectorStore
from app.schemas.extraction import DocumentClause, DocumentSection
from app.schemas.standards import Requirement


class EmbeddingService:
    """Wires embedder + cache + store + text builders into one pipeline."""

    def __init__(
        self,
        embedder: Embedder,
        store: VectorStore,
        *,
        cache: EmbeddingCache | None = None,
    ) -> None:
        if embedder.model_info.model_id != store.model_info.model_id:
            raise ValueError(
                "Embedder and store must agree on model_info; got "
                f"'{embedder.model_info.model_id}' vs '{store.model_info.model_id}'."
            )
        self._embedder = embedder
        self._store = store
        self._cache = cache

    @property
    def model_info(self) -> EmbeddingModelInfo:
        return self._embedder.model_info

    @property
    def store(self) -> VectorStore:
        return self._store

    def embed_texts(self, texts: Sequence[str]) -> np.ndarray:
        """Embed raw strings, using the cache when available.

        Returns a (n, dim) float32 matrix aligned with ``texts``.
        """

        model_id = self._embedder.model_info.model_id
        dim = self._embedder.model_info.dim
        results: list[np.ndarray | None] = [None] * len(texts)
        misses: list[int] = []
        if self._cache is not None:
            cached, misses = self._cache.get_many(model_id, list(texts))
            for index, vector in enumerate(cached):
                results[index] = vector
        else:
            misses = list(range(len(texts)))
        if misses:
            miss_texts = [texts[index] for index in misses]
            fresh = self._embedder.embed_texts(miss_texts)
            for offset, index in enumerate(misses):
                vector = fresh[offset]
                results[index] = vector
                if self._cache is not None:
                    self._cache.put(model_id, texts[index], vector)
        matrix = np.zeros((len(texts), dim), dtype=np.float32)
        for index, vector in enumerate(results):
            if vector is None:  # pragma: no cover - defensive
                continue
            matrix[index] = vector
        return matrix

    def embed_requirements(
        self,
        requirements: Iterable[Requirement],
    ) -> list[VectorRecord]:
        """Embed standard requirements and index them in the vector store."""

        items = list(requirements)
        texts = [build_requirement_text(req) for req in items]
        matrix = self.embed_texts(texts)
        records = [
            self._build_record(
                record_id=req.id,
                source_type=SourceType.REQUIREMENT,
                text=text,
                vector_row=matrix[idx],
                metadata={
                    "standard_code": req.standard_code,
                    "standard_version": req.standard_version,
                    "node_id": req.node_id,
                    "clause_id": req.clause_id,
                    "requirement_type": req.requirement_type.value,
                },
            )
            for idx, (req, text) in enumerate(zip(items, texts))
        ]
        self._store.add(records)
        return records

    def embed_document_clauses(
        self,
        clauses: Iterable[DocumentClause],
        *,
        section_titles: dict[str, str] | None = None,
        document_id: str | None = None,
    ) -> list[VectorRecord]:
        """Embed parsed PRS clauses and index them in the vector store."""

        items = list(clauses)
        section_titles = section_titles or {}
        texts = [
            build_document_clause_text(c, section_title=section_titles.get(c.section_id))
            for c in items
        ]
        matrix = self.embed_texts(texts)
        records = [
            self._build_record(
                record_id=clause.id,
                source_type=SourceType.DOCUMENT_CLAUSE,
                text=text,
                vector_row=matrix[idx],
                metadata=self._clause_metadata(clause, document_id),
            )
            for idx, (clause, text) in enumerate(zip(items, texts))
        ]
        self._store.add(records)
        return records

    def embed_document_sections(
        self,
        sections: Iterable[DocumentSection],
        *,
        document_id: str | None = None,
    ) -> list[VectorRecord]:
        items = list(sections)
        texts = [build_document_section_text(s) for s in items]
        matrix = self.embed_texts(texts)
        records = [
            self._build_record(
                record_id=section.id,
                source_type=SourceType.DOCUMENT_SECTION,
                text=text,
                vector_row=matrix[idx],
                metadata=self._section_metadata(section, document_id),
            )
            for idx, (section, text) in enumerate(zip(items, texts))
        ]
        self._store.add(records)
        return records

    def retrieve(
        self,
        query: str,
        *,
        top_k: int = 10,
        filters: dict[str, str] | None = None,
        source_types: tuple[SourceType, ...] | None = None,
    ) -> RetrievalResult:
        """Embed a query and return ranked hits from the vector store."""

        normalized = build_query_text(query)
        if not normalized:
            return RetrievalResult(query=query, hits=(), model_info=self.model_info)
        query_vec = self.embed_texts([normalized])[0]
        hits = self._store.search(
            query_vec,
            top_k=top_k,
            filters=filters,
            source_types=source_types,
        )
        return RetrievalResult(query=query, hits=tuple(hits), model_info=self.model_info)

    def _build_record(
        self,
        *,
        record_id: str,
        source_type: SourceType,
        text: str,
        vector_row: np.ndarray,
        metadata: dict[str, str],
    ) -> VectorRecord:
        return VectorRecord(
            id=record_id,
            source_type=source_type,
            text=text,
            vector=EmbeddingVector(
                values=tuple(float(v) for v in vector_row.tolist()),
                model_info=self.model_info,
            ),
            metadata=metadata,
        )

    @staticmethod
    def _clause_metadata(
        clause: DocumentClause,
        document_id: str | None,
    ) -> dict[str, str]:
        meta: dict[str, str] = {"section_id": clause.section_id}
        if document_id:
            meta["document_id"] = document_id
        if clause.page_start is not None:
            meta["page_start"] = str(clause.page_start)
        return meta

    @staticmethod
    def _section_metadata(
        section: DocumentSection,
        document_id: str | None,
    ) -> dict[str, str]:
        meta: dict[str, str] = {"heading_level": str(section.heading_level)}
        if document_id:
            meta["document_id"] = document_id
        return meta
