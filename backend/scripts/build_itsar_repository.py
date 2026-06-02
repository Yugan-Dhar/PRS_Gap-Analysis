"""Build the ITSAR standards repository JSON artifacts."""

from __future__ import annotations

import argparse
import json
import sys
from datetime import date
from pathlib import Path

import fitz

ROOT_DIR = Path(__file__).resolve().parent.parent
if str(ROOT_DIR) not in sys.path:
    sys.path.insert(0, str(ROOT_DIR))

from app.parsing.adapters.itsar_adapter import (
    ItsarAdapter,
    ItsarAdapterInput,
    ItsarBuildArtifacts,
    build_itsar_artifacts,
    write_itsar_artifacts,
)


class ItsarRepositoryBuildError(ValueError):
    """Raised when repository artifacts fail validation."""


def extract_pdf_to_markdown(input_path: Path) -> str:
    """Extract page-marked markdown-like text from an ITSAR PDF."""

    doc = fitz.open(input_path)
    chunks: list[str] = []
    for page_index in range(doc.page_count):
        page_number = page_index + 1
        text = doc.load_page(page_index).get_text("text")
        normalized = text.replace("\r\n", "\n").replace("\r", "\n").strip()
        chunks.append(f"<<<PAGE:{page_number}>>>\n{normalized}")
    return "\n".join(chunks).strip() + "\n"


def build_repository_from_markdown(
    input_path: Path,
    output_dir: Path,
    *,
    standard_name: str,
    version: str,
    product_name: str,
    standard_code: str = "ITSAR",
    release_date: date | None = None,
) -> ItsarBuildArtifacts:
    """Build and persist ITSAR repository artifacts from markdown input."""

    if input_path.suffix.lower() == ".pdf":
        source_text = extract_pdf_to_markdown(input_path)
        source_format = "pdf"
    else:
        source_text = input_path.read_text(encoding="utf-8")
        source_format = "markdown"

    adapter = ItsarAdapter()
    parsed = adapter.parse(
        ItsarAdapterInput(
            standard_code=standard_code,
            standard_name=standard_name,
            version=version,
            source_path=str(input_path),
            source_text=source_text,
            source_format=source_format,
            release_date=release_date,
            product_name=product_name,
        )
    )
    artifacts = build_itsar_artifacts(parsed)
    validate_itsar_artifacts(artifacts)
    write_itsar_artifacts(artifacts, output_dir)
    return artifacts


def validate_itsar_artifacts(artifacts: ItsarBuildArtifacts) -> None:
    """Validate repository payload integrity before persistence."""

    requirement_clause_ids = [item["clause_id"] for item in artifacts.requirements_payload]
    if len(requirement_clause_ids) != len(set(requirement_clause_ids)):
        raise ItsarRepositoryBuildError("Duplicate clause IDs detected in requirements payload.")

    requirement_ids = [item["id"] for item in artifacts.requirements_payload]
    if len(requirement_ids) != len(set(requirement_ids)):
        raise ItsarRepositoryBuildError("Duplicate requirement IDs detected in requirements payload.")

    node_ids = [item["id"] for item in artifacts.nodes_payload]
    if len(node_ids) != len(set(node_ids)):
        raise ItsarRepositoryBuildError("Duplicate node IDs detected in nodes payload.")

    valid_node_ids = set(node_ids)
    for item in artifacts.requirements_payload:
        if item["node_id"] not in valid_node_ids:
            raise ItsarRepositoryBuildError(
                f"Requirement '{item['id']}' references missing node '{item['node_id']}'."
            )

    for node in artifacts.nodes_payload:
        parent_id = node.get("parent_id")
        if parent_id is not None and parent_id not in valid_node_ids:
            raise ItsarRepositoryBuildError(
                f"Node '{node['id']}' references missing parent '{parent_id}'."
            )

        if node["node_type"] == "requirement":
            corresponding_clause_ids = {
                item["clause_id"]
                for item in artifacts.requirements_payload
                if item["id"] == node["id"].removesuffix("-node")
            }
            if node["identifier"] not in corresponding_clause_ids:
                raise ItsarRepositoryBuildError(
                    f"Requirement node '{node['id']}' is missing a matching requirement payload."
                )


def parse_args() -> argparse.Namespace:
    """Parse command-line arguments."""

    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("input_path", type=Path, help="Path to cleaned ITSAR markdown input.")
    parser.add_argument(
        "--output-dir",
        type=Path,
        default=Path("backend/data/standards/itsar/itsar"),
        help="Directory where repository artifacts will be written.",
    )
    parser.add_argument("--standard-name", required=True, help="Display name of the ITSAR standard.")
    parser.add_argument("--version", required=True, help="Standard version string, e.g. 2.0.0.")
    parser.add_argument("--product-name", required=True, help="Product family name, e.g. IP Router.")
    parser.add_argument("--standard-code", default="ITSAR", help="Normalized standard code.")
    parser.add_argument(
        "--release-date",
        type=date.fromisoformat,
        default=None,
        help="Optional release date in ISO format, e.g. 2025-12-01.",
    )
    return parser.parse_args()


def main() -> int:
    """Command-line entrypoint for repository generation."""

    args = parse_args()
    artifacts = build_repository_from_markdown(
        args.input_path,
        args.output_dir,
        standard_name=args.standard_name,
        version=args.version,
        product_name=args.product_name,
        standard_code=args.standard_code,
        release_date=args.release_date,
    )
    print(
        json.dumps(
            {
                "output_dir": str(args.output_dir),
                "statistics": artifacts.statistics,
            },
            indent=2,
        )
    )
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
