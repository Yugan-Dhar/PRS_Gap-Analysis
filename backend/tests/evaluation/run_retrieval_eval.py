"""Validation B - Retrieval Quality Testing.

Embeds the PRS demo clauses with all-MiniLM-L6-v2, runs retrieval for each of
the 20 curated ITSAR requirements listed in ``selected_requirements.json``, and
emits ``manual_retrieval_test.md`` with a results table plus Top-1/3/5 success
metrics. Designed to be re-runnable so changes to the embedder, text builder,
or PRS corpus can be benchmarked the same way.
"""

from __future__ import annotations

import json
import sys
from pathlib import Path

ROOT_DIR = Path(__file__).resolve().parents[2]
if str(ROOT_DIR) not in sys.path:
    sys.path.insert(0, str(ROOT_DIR))

from app.embeddings.embedder import SentenceTransformerEmbedder
from app.embeddings.embedding_service import EmbeddingService
from app.embeddings.models import SourceType
from app.embeddings.vector_store import InMemoryVectorStore
from app.schemas.extraction import DocumentClause, DocumentSection

EVAL_DIR = Path(__file__).resolve().parent
PRS_DIR = ROOT_DIR / "data" / "documents" / "prs_demo"
ITSAR_REQ_PATH = (
    ROOT_DIR / "data" / "standards" / "itsar" / "itsar_ip_router" / "requirements.json"
)
SELECTION_PATH = EVAL_DIR / "selected_requirements.json"
REPORT_PATH = EVAL_DIR / "manual_retrieval_test.md"

TOP_K = 10
MODEL_NAME = "sentence-transformers/all-MiniLM-L6-v2"
MODEL_DIM = 384


def _load_json(path: Path) -> list | dict:
    with path.open("r", encoding="utf-8") as handle:
        return json.load(handle)


def _build_query(requirement: dict) -> str:
    title = (requirement.get("title") or "").strip()
    body = (requirement.get("body") or "").strip()
    if title and body:
        return f"{title}\n\n{body}"
    return title or body


def _rank_of_expected(hits, expected_id: str | None) -> int | None:
    if not expected_id:
        return None
    for hit in hits:
        if hit.record_id == expected_id:
            return hit.rank
    return None


def _verdict(rank: int | None, expected_id: str | None) -> str:
    if expected_id is None:
        return "GAP (no expected match)"
    if rank is None:
        return f"MISS (expected {expected_id} not in top {TOP_K})"
    if rank == 1:
        return "PASS@1"
    if rank <= 3:
        return f"PASS@3 (rank {rank})"
    if rank <= 5:
        return f"PASS@5 (rank {rank})"
    return f"WEAK (rank {rank})"


def main() -> int:
    selection_payload = _load_json(SELECTION_PATH)
    selections = selection_payload["selections"]

    sections_raw = _load_json(PRS_DIR / "sections.json")
    clauses_raw = _load_json(PRS_DIR / "clauses.json")
    sections = [DocumentSection.model_validate(item) for item in sections_raw]
    clauses = [DocumentClause.model_validate(item) for item in clauses_raw]
    section_titles = {section.id: section.title for section in sections}

    requirements_raw = _load_json(ITSAR_REQ_PATH)
    by_clause_id = {req["clause_id"]: req for req in requirements_raw}

    missing = [s["clause_id"] for s in selections if s["clause_id"] not in by_clause_id]
    if missing:
        raise SystemExit(f"Selected clause_ids not found in ITSAR corpus: {missing}")

    print(f"Loading embedder: {MODEL_NAME} (dim={MODEL_DIM})", flush=True)
    embedder = SentenceTransformerEmbedder(model_name=MODEL_NAME, dim=MODEL_DIM)
    store = InMemoryVectorStore(embedder.model_info)
    service = EmbeddingService(embedder, store)
    service.embed_document_clauses(
        clauses,
        section_titles=section_titles,
        document_id="PRS-DEMO",
    )
    print(f"Indexed {len(store)} PRS clauses.", flush=True)

    rows: list[dict] = []
    for selection in selections:
        clause_id = selection["clause_id"]
        expected = selection.get("expected_prs_clause_id")
        requirement = by_clause_id[clause_id]
        query = _build_query(requirement)
        result = service.retrieve(query, top_k=TOP_K)
        hits = list(result.hits)
        top_hit = hits[0] if hits else None
        rank = _rank_of_expected(hits, expected)
        rows.append(
            {
                "clause_id": clause_id,
                "domain": selection["domain"],
                "title": requirement.get("title", ""),
                "expected": expected,
                "top_id": top_hit.record_id if top_hit else None,
                "top_score": float(top_hit.score) if top_hit else None,
                "rank": rank,
                "verdict": _verdict(rank, expected),
                "hits": [(h.record_id, float(h.score)) for h in hits],
            }
        )

    _write_report(rows, selection_payload)
    print(f"Wrote {REPORT_PATH}")
    return 0


def _write_report(rows: list[dict], selection_payload: dict) -> None:
    from tests.evaluation.report_writer import write_report

    write_report(rows, selection_payload, REPORT_PATH, MODEL_NAME, MODEL_DIM, TOP_K)


if __name__ == "__main__":
    raise SystemExit(main())
