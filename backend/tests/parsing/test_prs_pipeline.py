"""End-to-end tests for PRS repository pipeline."""

from pathlib import Path
import json
import tempfile
import shutil

import pytest

from app.extraction import clean_extracted_text
from app.parsing.prs_parser import PRSParser


FIXTURES_DIR = Path(__file__).resolve().parent.parent / "fixtures"


def _load_fixture(name: str) -> str:
    return (FIXTURES_DIR / name).read_text(encoding="utf-8")


class TestPRSPipeline:
    """Integration tests for extraction → parsing → repository."""

    def test_full_pipeline_extraction_to_parsing(self) -> None:
        """Test end-to-end: extraction → parsing → validation."""
        raw_markdown = _load_fixture("prs_sample.md")

        # Step 1: Clean
        cleaned = clean_extracted_text(raw_markdown)

        # Verify cleaning worked
        assert "<<<PAGE:" not in cleaned
        assert "Chapter 1: Access Control" in cleaned
        assert "Users shall be authenticated" in cleaned

        # Step 2: Parse
        parser = PRSParser()
        sections, clauses = parser.parse(cleaned, document_id="PRS")

        # Verify sections (should have title + 3 chapters)
        assert len(sections) >= 3, f"Expected at least 3 sections, got {len(sections)}"
        # Find Chapter 1 (might not be first if there's a title)
        chapter_titles = [s.title for s in sections]
        assert any("Chapter 1" in t for t in chapter_titles), f"Chapter 1 not found in {chapter_titles}"

        # Verify clauses
        assert len(clauses) >= 6, f"Expected at least 6 clauses, got {len(clauses)}"
        assert any("Authentication" in c.title for c in clauses)
        assert any("Encryption" in c.title for c in clauses)

        # Verify clause content
        for clause in clauses:
            assert clause.body, f"Clause {clause.id} has empty body"
            assert len(clause.body) > 20, f"Clause {clause.id} body too short"

    def test_pipeline_respects_section_hierarchy(self) -> None:
        """Verify that sections and clauses maintain correct hierarchy."""
        raw_markdown = _load_fixture("prs_sample.md")
        cleaned = clean_extracted_text(raw_markdown)
        parser = PRSParser()
        sections, clauses = parser.parse(cleaned, document_id="PRS")

        # Each clause should reference an existing section
        section_ids = {s.id for s in sections}
        for clause in clauses:
            assert clause.section_id in section_ids, \
                f"Clause {clause.id} references non-existent section {clause.section_id}"

    def test_pipeline_preserves_context_blocks(self) -> None:
        """Verify that multi-sentence requirements are preserved as blocks."""
        raw_markdown = _load_fixture("prs_sample.md")
        cleaned = clean_extracted_text(raw_markdown)
        parser = PRSParser()
        sections, clauses = parser.parse(cleaned, document_id="PRS")

        # Find a clause that should have multiple sentences
        auth_clauses = [c for c in clauses if "authenticated" in c.body.lower()]
        assert len(auth_clauses) > 0, "No authentication clause found"

        auth_clause = auth_clauses[0]
        # Should contain multiple related sentences without splitting
        assert "multi-factor authentication" in auth_clause.body.lower()
        assert "timeout" in auth_clause.body.lower() or "30 minutes" in auth_clause.body.lower()

    def test_pipeline_generates_valid_json_output(self) -> None:
        """Verify that generated JSON is serializable and valid."""
        raw_markdown = _load_fixture("prs_sample.md")
        cleaned = clean_extracted_text(raw_markdown)
        parser = PRSParser()
        sections, clauses = parser.parse(cleaned, document_id="PRS")

        # Serialize sections
        sections_dict = [s.model_dump(mode="json") for s in sections]
        sections_json = json.dumps(sections_dict)
        parsed_sections = json.loads(sections_json)
        assert len(parsed_sections) == len(sections)

        # Serialize clauses
        clauses_dict = [c.model_dump(mode="json") for c in clauses]
        clauses_json = json.dumps(clauses_dict)
        parsed_clauses = json.loads(clauses_json)
        assert len(parsed_clauses) == len(clauses)

    def test_pipeline_assigns_unique_ids(self) -> None:
        """Verify that all sections and clauses have unique IDs."""
        raw_markdown = _load_fixture("prs_sample.md")
        cleaned = clean_extracted_text(raw_markdown)
        parser = PRSParser()
        sections, clauses = parser.parse(cleaned, document_id="PRS")

        section_ids = [s.id for s in sections]
        assert len(section_ids) == len(set(section_ids)), "Duplicate section IDs found"

        clause_ids = [c.id for c in clauses]
        assert len(clause_ids) == len(set(clause_ids)), "Duplicate clause IDs found"

        # Verify no overlap between section and clause IDs
        all_ids = set(section_ids) | set(clause_ids)
        assert len(all_ids) == len(section_ids) + len(clause_ids), "ID collision between sections and clauses"
