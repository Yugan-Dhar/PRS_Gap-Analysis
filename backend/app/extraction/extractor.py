"""Extraction logic: convert PDF to page-marked markdown."""

from __future__ import annotations

from pathlib import Path

try:
    import pymupdf4llm
except ImportError:
    pymupdf4llm = None  # Optional dependency


def extract_pdf_to_markdown(pdf_path: Path | str) -> str:
    """
    Extract PDF to markdown using PyMuPDF4LLM.

    Args:
        pdf_path: Path to input PDF file.

    Returns:
        Page-marked markdown text.

    Raises:
        ImportError: if pymupdf4llm is not installed.
        FileNotFoundError: if PDF does not exist.
    """
    if pymupdf4llm is None:
        raise ImportError("pymupdf4llm is required for PDF extraction. Install via: pip install pymupdf4llm")

    pdf_path = Path(pdf_path)
    if not pdf_path.exists():
        raise FileNotFoundError(f"PDF file not found: {pdf_path}")

    # Extract using pymupdf4llm's markdown writer
    markdown_text = pymupdf4llm.to_markdown(str(pdf_path))

    # Add page markers to maintain page boundaries
    return _add_page_markers(markdown_text, pdf_path)


def _add_page_markers(text: str, pdf_path: Path) -> str:
    """
    Add <<<PAGE:N>>> markers to track page boundaries in extracted text.

    For now, return text as-is. In production, use fitz to track page breaks.
    """
    # Placeholder: pymupdf4llm doesn't track pages natively
    # In production, use PyMuPDF (fitz) directly to track page boundaries
    return text


def extract_metadata(pdf_path: Path | str) -> dict[str, object]:
    """
    Extract metadata from PDF (title, author, creation date, page count).

    Args:
        pdf_path: Path to input PDF file.

    Returns:
        Dictionary with keys: title, author, created, page_count, file_size_bytes.
    """
    pdf_path = Path(pdf_path)

    if not pdf_path.exists():
        raise FileNotFoundError(f"PDF file not found: {pdf_path}")

    metadata: dict[str, object] = {
        "file_name": pdf_path.name,
        "file_size_bytes": pdf_path.stat().st_size,
    }

    try:
        import fitz

        doc = fitz.open(pdf_path)
        metadata["page_count"] = doc.page_count
        pdf_meta = doc.metadata or {}
        metadata["title"] = pdf_meta.get("title", pdf_path.stem)
        metadata["author"] = pdf_meta.get("author")
        metadata["created"] = pdf_meta.get("creationDate")
        doc.close()
    except ImportError:
        # Fallback: at least get page count using pymupdf4llm if available
        if pymupdf4llm is not None:
            try:
                import fitz

                doc = fitz.open(pdf_path)
                metadata["page_count"] = doc.page_count
                doc.close()
            except Exception:
                metadata["page_count"] = None

    return metadata
