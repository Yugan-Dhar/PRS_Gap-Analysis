"""Embedding generation, vector storage, and retrieval evaluation."""

from app.embeddings.cache import (
    EmbeddingCache,
    InMemoryEmbeddingCache,
    JsonlEmbeddingCache,
    cache_key,
)
from app.embeddings.embedder import (
    Embedder,
    HashEmbedder,
    OpenAIEmbedder,
    SentenceTransformerEmbedder,
    l2_normalize,
)
from app.embeddings.embedding_service import EmbeddingService
from app.embeddings.embedding_text_builder import (
    build_document_clause_text,
    build_document_section_text,
    build_query_text,
    build_requirement_text,
    normalize_embedding_text,
)
from app.embeddings.evaluation import (
    EvaluationReport,
    LabeledQuery,
    QueryEvaluation,
    evaluate_service,
)
from app.embeddings.models import (
    EmbeddingModelInfo,
    EmbeddingVector,
    RetrievalHit,
    RetrievalResult,
    SourceType,
    VectorRecord,
)
from app.embeddings.vector_store import (
    InMemoryVectorStore,
    VectorStore,
    VectorStoreError,
)

__all__ = [
    "Embedder",
    "EmbeddingCache",
    "EmbeddingModelInfo",
    "EmbeddingService",
    "EmbeddingVector",
    "EvaluationReport",
    "HashEmbedder",
    "InMemoryEmbeddingCache",
    "InMemoryVectorStore",
    "JsonlEmbeddingCache",
    "LabeledQuery",
    "OpenAIEmbedder",
    "QueryEvaluation",
    "RetrievalHit",
    "RetrievalResult",
    "SentenceTransformerEmbedder",
    "SourceType",
    "VectorRecord",
    "VectorStore",
    "VectorStoreError",
    "build_document_clause_text",
    "build_document_section_text",
    "build_query_text",
    "build_requirement_text",
    "cache_key",
    "evaluate_service",
    "l2_normalize",
    "normalize_embedding_text",
]
