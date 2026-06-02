"""Unit tests for PRS parser."""

import pytest

from app.parsing.prs_parser import PRSParser
from app.schemas.extraction import DocumentSection, DocumentClause


class TestPRSParser:
    """Tests for PRS markdown parser."""

    def test_parser_extracts_sections_and_clauses(self) -> None:
        """Verify basic section and clause extraction."""
        markdown = (
            "# Authentication\n\n"
            "## Multi-Factor Authentication\n\n"
            "The system shall support MFA with at least two factors.\n\n"
            "## Password Policy\n\n"
            "Passwords shall be at least 12 characters long."
        )

        parser = PRSParser()
        sections, clauses = parser.parse(markdown)

        # Should have 1 top-level section
        assert len(sections) == 1
        assert sections[0].title == "Authentication"
        assert sections[0].heading_level == 1

        # Should have 2 clauses under the section
        assert len(clauses) == 2
        assert clauses[0].title == "Multi-Factor Authentication"
        assert clauses[0].body == "The system shall support MFA with at least two factors."
        assert clauses[1].title == "Password Policy"
        assert clauses[1].body == "Passwords shall be at least 12 characters long."

    def test_parser_preserves_context_without_sentence_splitting(self) -> None:
        """Verify that context blocks are preserved (not split into sentences)."""
        markdown = (
            "# Security Requirements\n\n"
            "## Data Protection\n\n"
            "Data shall be encrypted. Users must authenticate. "
            "Systems shall log all access. Integrity checks are mandatory."
        )

        parser = PRSParser()
        sections, clauses = parser.parse(markdown)

        # Clause body should contain the entire block
        clause_body = clauses[0].body
        assert "Data shall be encrypted" in clause_body
        assert "Users must authenticate" in clause_body
        assert "Systems shall log all access" in clause_body
        assert "Integrity checks are mandatory" in clause_body
        # Verify it's one continuous block (not split)
        assert clause_body.count("\n") == 0 or clause_body.count("\n") <= 1

    def test_parser_handles_multi_level_headings(self) -> None:
        """Verify parser handles multiple heading levels correctly."""
        markdown = (
            "# Chapter 1: Authentication\n\n"
            "Overview text.\n\n"
            "## Section 1.1: Passwords\n\n"
            "Password requirements here.\n\n"
            "### Subsection 1.1.1: Complexity\n\n"
            "Complexity rules here.\n\n"
            "## Section 1.2: Biometrics\n\n"
            "Biometric requirements here."
        )

        parser = PRSParser()
        sections, clauses = parser.parse(markdown)

        # Should have 1 section (level 1)
        assert len(sections) == 1
        assert sections[0].title == "Chapter 1: Authentication"

        # Should have 3 clauses (2 level-2 + 1 level-3)
        assert len(clauses) == 3

    def test_parser_removes_page_markers(self) -> None:
        """Verify page markers are removed from body text."""
        markdown = (
            "# Section A\n\n"
            "<<<PAGE:1>>>\n"
            "## Clause 1\n\n"
            "This is clause content on page 1.\n\n"
            "<<<PAGE:2>>>\n"
            "More content on page 2."
        )

        parser = PRSParser()
        sections, clauses = parser.parse(markdown)

        # Verify page markers are stripped from bodies
        for clause in clauses:
            assert "<<<PAGE:" not in clause.body

    def test_parser_assigns_ids_correctly(self) -> None:
        """Verify IDs are assigned in correct hierarchical format."""
        markdown = (
            "# Main\n\n"
            "## Sub1\n\n"
            "Content 1.\n\n"
            "## Sub2\n\n"
            "Content 2."
        )

        parser = PRSParser()
        sections, clauses = parser.parse(markdown, document_id="PRS-DOC-001")

        # Verify section ID format
        assert sections[0].id.startswith("PRS-DOC-001-section-")

        # Verify clause ID format
        for clause in clauses:
            assert clause.id.startswith("PRS-DOC-001-clause-")
            assert clause.section_id == sections[0].id

    def test_parser_preserves_lists(self) -> None:
        """Verify bullet and numbered lists are preserved in body."""
        markdown = (
            "# Requirements\n\n"
            "## Authentication Methods\n\n"
            "Supported methods:\n"
            "* Password\n"
            "* Token\n"
            "* Biometric\n\n"
            "Priority order:\n"
            "1. Password + MFA\n"
            "2. Token\n"
            "3. Biometric"
        )

        parser = PRSParser()
        sections, clauses = parser.parse(markdown)

        body = clauses[0].body
        assert "* Password" in body
        assert "* Token" in body
        assert "1. Password + MFA" in body
        assert "2. Token" in body

    def test_parser_handles_empty_sections(self) -> None:
        """Verify parser handles sections without clauses gracefully."""
        markdown = (
            "# Main Section\n\n"
            "Overview content here.\n\n"
            "## Clause 1\n\n"
            "Clause body."
        )

        parser = PRSParser()
        sections, clauses = parser.parse(markdown)

        # Main section has content but no subsections
        assert len(sections) == 1
        assert len(clauses) == 1

    def test_parser_end_to_end_realistic_document(self) -> None:
        """Test parser on realistic PRS-like document."""
        markdown = (
            "<<<PAGE:1>>>\n"
            "# Chapter 1: Access Control\n\n"
            "This chapter defines requirements for access control.\n\n"
            "## Authentication\n\n"
            "Users shall be authenticated before access. "
            "Multi-factor authentication is mandatory. "
            "Session timeouts must be enforced.\n\n"
            "## Authorization\n\n"
            "Role-based access control shall be implemented. "
            "Users shall have least privilege. "
            "Access reviews must be conducted quarterly.\n\n"
            "<<<PAGE:2>>>\n"
            "# Chapter 2: Encryption\n\n"
            "## Data at Rest\n\n"
            "All sensitive data shall be encrypted using AES-256. "
            "Key management must follow NIST guidelines.\n\n"
            "## Data in Transit\n\n"
            "TLS 1.3 or higher shall be used. "
            "Certificate pinning is recommended."
        )

        parser = PRSParser()
        sections, clauses = parser.parse(markdown, document_id="PRS")

        # Should have 2 sections (chapters)
        assert len(sections) == 2
        assert sections[0].title == "Chapter 1: Access Control"
        assert sections[1].title == "Chapter 2: Encryption"

        # Should have 4 clauses
        assert len(clauses) == 4
        assert clauses[0].title == "Authentication"
        assert clauses[1].title == "Authorization"
        assert clauses[2].title == "Data at Rest"
        assert clauses[3].title == "Data in Transit"

        # Verify each clause has body content
        for clause in clauses:
            assert len(clause.body) > 0
            assert "<<<PAGE:" not in clause.body

        # Verify clause relationships
        assert clauses[0].section_id == sections[0].id
        assert clauses[1].section_id == sections[0].id
        assert clauses[2].section_id == sections[1].id
        assert clauses[3].section_id == sections[1].id
