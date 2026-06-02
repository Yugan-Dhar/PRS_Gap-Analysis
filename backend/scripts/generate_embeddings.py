"""Generate and persist embeddings for parsed content.

Embeds the requirements of a standard repository version and persists the
resulting vector store under ``<embeddings_dir>/<standard_code>/<version>/``.
Default embedder is ``HashEmbedder`` so the script runs offline; switch to
``sentence_transformer`` (all-MiniLM-L6-v2 by default) for accurate retrieval.
"""

from __future__ import annotations

import argparse
import json
import sys
from pathlib import Path

ROOT_DIR = Path(__file__).resolve().parent.parent
if str(ROOT_DIR) not in sys.path:
    sys.path.insert(0, str(ROOT_DIR))

from app.core.config import EmbeddingProvider, get_settings
from app.embeddings.cache import JsonlEmbeddingCache
from app.embeddings.embedder import (
    Embedder,
    HashEmbedder,
    OpenAIEmbedder,
    SentenceTransformerEmbedder,
)
from app.embeddings.embedding_service import EmbeddingService
from app.embeddings.vector_store import InMemoryVectorStore
from app.standards.repository import FileStandardRepository


def _build_embedder(provider: EmbeddingProvider, model_name: str, dim: int) -> Embedder:
    if provider is EmbeddingProvider.HASH:
        return HashEmbedder(dim=dim, name=model_name)
    if provider is EmbeddingProvider.SENTENCE_TRANSFORMER:
        return SentenceTransformerEmbedder(model_name=model_name, dim=dim)
    if provider is EmbeddingProvider.OPENAI:
        return OpenAIEmbedder(model_name=model_name, dim=dim)
    raise ValueError(f"Unsupported embedding provider: {provider}")


def generate_standard_embeddings(
    standard_code: str,
    version: str,
    *,
    output_dir: Path,
    provider: EmbeddingProvider,
    model_name: str,
    dim: int,
    standards_dir: Path,
    cache_path: Path | None,
) -> dict[str, object]:
    repository = FileStandardRepository(standards_dir)
    requirements = repository.load_requirements(standard_code, version)
    if not requirements:
        raise ValueError(
            f"No requirements found for '{standard_code}' version '{version}'."
        )

    embedder = _build_embedder(provider, model_name, dim)
    store = InMemoryVectorStore(embedder.model_info)
    cache = JsonlEmbeddingCache(cache_path) if cache_path else None
    service = EmbeddingService(embedder, store, cache=cache)

    records = service.embed_requirements(requirements)
    store.save(output_dir)

    return {
        "standard_code": standard_code,
        "standard_version": version,
        "model_id": embedder.model_info.model_id,
        "record_count": len(records),
        "output_dir": str(output_dir),
    }


def parse_args() -> argparse.Namespace:
    settings = get_settings()
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--standard-code", required=True)
    parser.add_argument("--version", required=True)
    parser.add_argument(
        "--provider",
        type=EmbeddingProvider,
        default=settings.embedding_provider,
        choices=list(EmbeddingProvider),
    )
    parser.add_argument("--model-name", default=settings.embedding_model)
    parser.add_argument("--dim", type=int, default=settings.embedding_dim)
    parser.add_argument("--standards-dir", type=Path, default=settings.standards_dir)
    parser.add_argument(
        "--output-dir",
        type=Path,
        default=None,
        help="Defaults to <embeddings_dir>/<standard_code>/<version>/.",
    )
    parser.add_argument(
        "--cache-path",
        type=Path,
        default=settings.embedding_cache_path,
        help="JSONL embedding cache path. Pass empty string to disable.",
    )
    return parser.parse_args()


def main() -> int:
    settings = get_settings()
    args = parse_args()
    output_dir = args.output_dir or (
        settings.embeddings_dir / args.standard_code.lower() / args.version
    )
    cache_path = args.cache_path if str(args.cache_path) else None
    statistics = generate_standard_embeddings(
        args.standard_code,
        args.version,
        output_dir=output_dir,
        provider=args.provider,
        model_name=args.model_name,
        dim=args.dim,
        standards_dir=args.standards_dir,
        cache_path=cache_path,
    )
    print(json.dumps(statistics, indent=2))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
