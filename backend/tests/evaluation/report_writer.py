"""Markdown report writer for the retrieval quality evaluation."""

from __future__ import annotations

from datetime import datetime, timezone
from pathlib import Path


def _format_score(score: float | None) -> str:
    if score is None:
        return "-"
    return f"{score:.4f}"


def _hits_summary(hits: list[tuple[str, float]], limit: int = 5) -> str:
    parts = [f"{record_id} ({score:.3f})" for record_id, score in hits[:limit]]
    return ", ".join(parts) if parts else "-"


def write_report(
    rows: list[dict],
    selection_payload: dict,
    report_path: Path,
    model_name: str,
    model_dim: int,
    top_k: int,
) -> None:
    with_expected = [row for row in rows if row["expected"] is not None]
    gap_rows = [row for row in rows if row["expected"] is None]
    total_with_expected = len(with_expected)

    def rate(predicate) -> tuple[int, float]:
        hits = sum(1 for row in with_expected if predicate(row))
        pct = (hits / total_with_expected * 100.0) if total_with_expected else 0.0
        return hits, pct

    top1_hits, top1_pct = rate(lambda r: r["rank"] == 1)
    top3_hits, top3_pct = rate(lambda r: r["rank"] is not None and r["rank"] <= 3)
    top5_hits, top5_pct = rate(lambda r: r["rank"] is not None and r["rank"] <= 5)
    miss_count = sum(1 for r in with_expected if r["rank"] is None)

    timestamp = datetime.now(timezone.utc).strftime("%Y-%m-%d %H:%M:%S UTC")
    lines: list[str] = []
    lines.append("# Validation B — Retrieval Quality Test\n")
    lines.append(f"*Generated: {timestamp}*\n")
    lines.append("## Configuration\n")
    lines.append(f"- **Embedding model:** `{model_name}` (dim={model_dim})")
    lines.append(f"- **Top-K retrieved per query:** {top_k}")
    lines.append(f"- **PRS corpus:** `{selection_payload['_prs_corpus']}`")
    lines.append(f"- **ITSAR corpus:** `{selection_payload['_itsar_corpus']}`")
    lines.append(
        f"- **Queries:** {len(rows)} total "
        f"({total_with_expected} with expected match, {len(gap_rows)} gap-test)\n"
    )

    lines.append("## Methodology\n")
    lines.append(
        "Each selected ITSAR requirement is embedded as a free-text query "
        "(`title\\n\\nbody`) and retrieved against the 6 PRS demo clauses. The "
        "`expected_prs_clause_id` field in `selected_requirements.json` was "
        "assigned by a human reviewer based on topical match. Gap-test cases "
        "have `expected_prs_clause_id = null`: there is no good match in the "
        "PRS corpus, so the highest-scoring hit is reported for review but not "
        "counted in the success rates.\n"
    )

    lines.append("## Summary Metrics\n")
    lines.append("| Metric | Hits | Rate |")
    lines.append("|---|---|---|")
    lines.append(f"| Top-1 success | {top1_hits} / {total_with_expected} | {top1_pct:.1f}% |")
    lines.append(f"| Top-3 success | {top3_hits} / {total_with_expected} | {top3_pct:.1f}% |")
    lines.append(f"| Top-5 success | {top5_hits} / {total_with_expected} | {top5_pct:.1f}% |")
    lines.append(
        f"| Misses (expected not in top {top_k}) | {miss_count} / {total_with_expected} | "
        f"{(miss_count/total_with_expected*100.0) if total_with_expected else 0.0:.1f}% |"
    )
    lines.append("")

    lines.append("## Per-query Results\n")
    lines.append(
        "| # | ITSAR clause | Domain | Expected PRS | Top-1 PRS | Top-1 score | "
        "Expected rank | Verdict |"
    )
    lines.append("|---|---|---|---|---|---|---|---|")
    for index, row in enumerate(rows, start=1):
        rank_str = str(row["rank"]) if row["rank"] is not None else (
            "n/a" if row["expected"] is None else "miss"
        )
        lines.append(
            f"| {index} | {row['clause_id']} | {row['domain']} | "
            f"{row['expected'] or '_(none)_'} | {row['top_id'] or '-'} | "
            f"{_format_score(row['top_score'])} | {rank_str} | {row['verdict']} |"
        )
    lines.append("")

    lines.append("## Top-5 Hits per Query\n")
    lines.append("| # | ITSAR clause | Title | Top-5 (id, score) |")
    lines.append("|---|---|---|---|")
    for index, row in enumerate(rows, start=1):
        title_short = row["title"].replace("|", "/")
        if len(title_short) > 70:
            title_short = title_short[:67] + "..."
        lines.append(
            f"| {index} | {row['clause_id']} | {title_short} | "
            f"{_hits_summary(row['hits'])} |"
        )
    lines.append("")

    if gap_rows:
        lines.append("## Gap-Test Cases\n")
        lines.append(
            "These ITSAR clauses have no expected PRS match. The retriever's "
            "top hit and score are recorded for review; high scores here would "
            "indicate over-confident matching that may warrant a confidence "
            "threshold in downstream gap-detection logic.\n"
        )
        lines.append("| ITSAR clause | Domain | Top-1 PRS | Top-1 score |")
        lines.append("|---|---|---|---|")
        for row in gap_rows:
            lines.append(
                f"| {row['clause_id']} | {row['domain']} | "
                f"{row['top_id'] or '-'} | {_format_score(row['top_score'])} |"
            )
        lines.append("")

    report_path.write_text("\n".join(lines), encoding="utf-8")
