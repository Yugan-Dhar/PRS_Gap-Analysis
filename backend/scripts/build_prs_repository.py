"""Build PRS repository JSON artifacts from source documents."""

from __future__ import annotations

import argparse
import json
import sys
from pathlib import Path

ROOT_DIR = Path(__file__).resolve().parent.parent
if str(ROOT_DIR) not in sys.path:
    sys.path.insert(0, str(ROOT_DIR))

from app.extraction import clean_extracted_text, extract_metadata, extract_pdf_to_markdown
from app.parsing.prs_parser import PRSParser
from app.schemas.extraction import DocumentClause, DocumentSection


class PRSRepositoryBuildError(ValueError):
    """Raised when repository artifacts fail validation."""


def build_prs_repository_from_markdown(
    input_path: Path,
    output_dir: Path,
    *,
    document_name: str,
    document_id: str = "PRS",
) -> dict[str, object]:
    """
    Build and persist PRS repository artifacts from markdown input.

    Args:
        input_path: Path to cleaned markdown file.
        output_dir: Directory where artifacts will be written.
        document_name: Display name of the document.
        document_id: Normalized document ID prefix.

    Returns:
        Statistics dictionary.
    """
    # Read markdown
    markdown_text = input_path.read_text(encoding="utf-8")

    # Clean extracted text
    cleaned_text = clean_extracted_text(markdown_text)

    # Parse into sections and clauses
    parser = PRSParser()
    sections, clauses = parser.parse(cleaned_text, document_id=document_id)

    # Validate artifacts
    _validate_prs_artifacts(sections, clauses)

    # Write artifacts
    output_dir.mkdir(parents=True, exist_ok=True)

    # Serialize to JSON
    sections_payload = [s.model_dump(mode="json") for s in sections]
    clauses_payload = [c.model_dump(mode="json") for c in clauses]

    (output_dir / "sections.json").write_text(
        json.dumps(sections_payload, indent=2, ensure_ascii=True),
        encoding="utf-8",
    )
    (output_dir / "clauses.json").write_text(
        json.dumps(clauses_payload, indent=2, ensure_ascii=True),
        encoding="utf-8",
    )

    statistics = {
        "document_name": document_name,
        "document_id": document_id,
        "section_count": len(sections),
        "clause_count": len(clauses),
        "total_items": len(sections) + len(clauses),
    }

    (output_dir / "statistics.json").write_text(
        json.dumps(statistics, indent=2, ensure_ascii=True),
        encoding="utf-8",
    )

    return statistics


def _validate_prs_artifacts(
    sections: list[DocumentSection],
    clauses: list[DocumentClause],
) -> None:
    """Validate repository payload integrity before persistence."""

    # Check for duplicate section IDs
    section_ids = [s.id for s in sections]
    if len(section_ids) != len(set(section_ids)):
        raise PRSRepositoryBuildError("Duplicate section IDs detected.")

    # Check for duplicate clause IDs
    clause_ids = [c.id for c in clauses]
    if len(clause_ids) != len(set(clause_ids)):
        raise PRSRepositoryBuildError("Duplicate clause IDs detected.")

    # Check for empty clauses
    for clause in clauses:
        if not clause.body or not clause.body.strip():
            raise PRSRepositoryBuildError(f"Empty clause body detected in {clause.id}.")

    # Check that all clauses reference existing sections
    valid_section_ids = set(section_ids)
    for clause in clauses:
        if clause.section_id not in valid_section_ids:
            raise PRSRepositoryBuildError(
                f"Clause '{clause.id}' references missing section '{clause.section_id}'."
            )

    # Check page consistency
    for section in sections:
        if section.page_start is not None and section.page_end is not None:
            if section.page_start > section.page_end:
                raise PRSRepositoryBuildError(
                    f"Section '{section.id}' has invalid page range: {section.page_start} > {section.page_end}."
                )

    for clause in clauses:
        if clause.page_start is not None and clause.page_end is not None:
            if clause.page_start > clause.page_end:
                raise PRSRepositoryBuildError(
                    f"Clause '{clause.id}' has invalid page range: {clause.page_start} > {clause.page_end}."
                )


def parse_args() -> argparse.Namespace:
    """Parse command-line arguments."""

    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("input_path", type=Path, help="Path to cleaned PRS markdown input.")
    parser.add_argument(
        "--output-dir",
        type=Path,
        default=Path("backend/data/documents/prs"),
        help="Directory where repository artifacts will be written.",
    )
    parser.add_argument("--document-name", required=True, help="Display name of the document.")
    parser.add_argument("--document-id", default="PRS", help="Normalized document ID prefix.")
    return parser.parse_args()


def main() -> int:
    """Command-line entrypoint for repository generation."""

    args = parse_args()
    statistics = build_prs_repository_from_markdown(
        args.input_path,
        args.output_dir,
        document_name=args.document_name,
        document_id=args.document_id,
    )
    print(
        json.dumps(
            {
                "output_dir": str(args.output_dir),
                "statistics": statistics,
            },
            indent=2,
        )
    )
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
