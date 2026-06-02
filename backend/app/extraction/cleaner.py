"""Document cleaning: remove noise, normalize text."""

from __future__ import annotations

import re


def clean_extracted_text(text: str) -> str:
    """
    Clean extracted markdown text by removing headers, footers, pagination, and noise.

    Args:
        text: Raw extracted markdown text.

    Returns:
        Cleaned markdown text.
    """
    text = _remove_page_markers(text)
    text = _remove_headers_footers(text)
    text = _normalize_whitespace(text)
    text = _collapse_hyphenated_breaks(text)
    text = _preserve_paragraphs(text)
    return text.strip()


def _remove_page_markers(text: str) -> str:
    """Remove <<<PAGE:N>>> markers."""
    return re.sub(r"(?m)^<<<PAGE:\d+>>>\s*$", "", text).strip()


def _remove_headers_footers(text: str) -> str:
    """Remove common headers, footers, page numbers, repeated titles."""
    # Remove page number patterns (e.g., "Page 1 of 10", "1")
    text = re.sub(r"(?m)^Page\s+\d+\s+(?:of\s+\d+)?$", "", text)
    text = re.sub(r"(?m)^\d+$", "", text)

    # Remove copyright/confidentiality headers
    text = re.sub(r"(?im)^[©®™].*$", "", text)
    text = re.sub(r"(?im)^(confidential|proprietary|internal|draft).*$", "", text)

    # Remove document title repetitions in footer
    text = re.sub(r"(?im)^(document|standard|specification).*$", "", text)

    return text


def _collapse_hyphenated_breaks(text: str) -> str:
    """Join words broken by hyphens across line breaks."""
    return re.sub(r"-\n\s*", "", text)


def _preserve_paragraphs(text: str) -> str:
    """Preserve paragraph breaks but normalize internal line breaks."""
    paragraphs = []
    for paragraph in text.split("\n\n"):
        if paragraph.strip():
            # Collapse multiple spaces
            p = re.sub(r" +", " ", paragraph)
            # Join lines within paragraph (except lists/tables)
            lines = p.split("\n")
            if not any(line.strip().startswith(("*", "-", "+", "•")) for line in lines):
                # Not a list; join lines into single paragraph
                p = " ".join(line.strip() for line in lines if line.strip())
            else:
                # Is a list; preserve line breaks
                p = "\n".join(line.rstrip() for line in lines)
            paragraphs.append(p.strip())

    return "\n\n".join(paragraphs)


def _normalize_whitespace(text: str) -> str:
    """Normalize tabs, multiple spaces, excessive line breaks."""
    text = text.replace("\t", " ")
    text = re.sub(r" +", " ", text)
    text = re.sub(r"\n{3,}", "\n\n", text)
    return text
