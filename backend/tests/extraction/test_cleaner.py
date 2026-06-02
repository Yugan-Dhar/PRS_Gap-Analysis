"""Unit tests for extraction layer (cleaner and extractor)."""

import pytest

from app.extraction.cleaner import clean_extracted_text


class TestExtractedTextCleaner:
    """Tests for the document cleaning pipeline."""

    def test_cleaner_removes_page_markers(self) -> None:
        """Verify <<<PAGE:N>>> markers are removed."""
        raw = "<<<PAGE:1>>>\nContent here.\n<<<PAGE:2>>>\nMore content."
        cleaned = clean_extracted_text(raw)

        assert "<<<PAGE:" not in cleaned
        assert "Content here" in cleaned
        assert "More content" in cleaned

    def test_cleaner_removes_page_numbers(self) -> None:
        """Verify page number patterns are removed."""
        raw = "Section 1\n\nPage 1 of 10\n\nContent here."
        cleaned = clean_extracted_text(raw)

        assert "Page 1 of 10" not in cleaned
        assert "Section 1" in cleaned
        assert "Content here" in cleaned

    def test_cleaner_removes_headers_footers(self) -> None:
        """Verify headers/footers with copyright and confidentiality are removed."""
        raw = "© 2025 Company Inc.\nConfidential - Internal Use Only\n\nThe main content here."
        cleaned = clean_extracted_text(raw)

        assert "©" not in cleaned
        assert "Confidential" not in cleaned
        assert "The main content here" in cleaned

    def test_cleaner_joins_hyphenated_words(self) -> None:
        """Verify words broken by hyphens are rejoined."""
        raw = "This is a long-\nrunning example of text that spans lines."
        cleaned = clean_extracted_text(raw)

        assert "long-\n" not in cleaned
        assert "long" in cleaned and "running" in cleaned

    def test_cleaner_preserves_paragraphs(self) -> None:
        """Verify paragraph breaks are preserved."""
        raw = "First paragraph here.\n\nSecond paragraph here.\n\nThird paragraph here."
        cleaned = clean_extracted_text(raw)

        assert cleaned.count("\n\n") >= 2  # At least 2 paragraph breaks

    def test_cleaner_collapses_multiple_spaces(self) -> None:
        """Verify multiple consecutive spaces are collapsed."""
        raw = "Word1    Word2     Word3      Word4"
        cleaned = clean_extracted_text(raw)

        assert "    " not in cleaned
        assert "Word1 Word2 Word3 Word4" in cleaned

    def test_cleaner_preserves_lists(self) -> None:
        """Verify bullet lists are not collapsed into paragraphs."""
        raw = "Main point.\n\n* Item 1\n* Item 2\n* Item 3\n\nFollowing text."
        cleaned = clean_extracted_text(raw)

        assert "* Item 1" in cleaned
        assert "* Item 2" in cleaned
        assert "Main point" in cleaned

    def test_cleaner_normalizes_line_breaks(self) -> None:
        """Verify excessive line breaks are normalized."""
        raw = "Line 1\n\n\n\nLine 2\n\n\n\n\nLine 3"
        cleaned = clean_extracted_text(raw)

        assert "\n\n\n" not in cleaned
        assert "Line 1" in cleaned
        assert "Line 2" in cleaned
        assert "Line 3" in cleaned

    def test_cleaner_end_to_end_with_realistic_extraction(self) -> None:
        """Test cleaner on realistic extracted document."""
        raw = (
            "<<<PAGE:1>>>\n"
            "© 2025 Security Standards Inc.\n"
            "Confidential - Internal Only\n"
            "\n"
            "Page 1 of 50\n"
            "\n"
            "Chapter 1: Authentication\n"
            "\n"
            "The system shall sup-\n"
            "port multi-factor au-\n"
            "thentication.\n"
            "\n"
            "Benefits:\n"
            "* Strong security\n"
            "* User-friendly\n"
            "* Industry standard\n"
            "\n"
            "<<<PAGE:2>>>\n"
            "Chapter 2: Encryption\n"
            "\n"
            "Data shall be encrypt-\n"
            "ed at rest and in transit."
        )

        cleaned = clean_extracted_text(raw)

        # Verify noise is removed
        assert "©" not in cleaned
        assert "Confidential" not in cleaned
        assert "Page 1 of 50" not in cleaned
        assert "<<<PAGE:" not in cleaned

        # Verify content is preserved
        assert "Chapter 1: Authentication" in cleaned
        assert "Chapter 2: Encryption" in cleaned

        # Verify hyphenated words are joined (at least partially)
        assert "support" in cleaned
        assert "authentication" in cleaned
        assert "encrypted" in cleaned

        # Verify lists are preserved
        assert "* Strong security" in cleaned or "Strong security" in cleaned
