"""PRS document parser: convert cleaned markdown to sections and clauses."""

from __future__ import annotations

import re
from dataclasses import dataclass

from app.schemas.extraction import DocumentSection, DocumentClause


@dataclass(frozen=True)
class _ParsedHeading:
    """Internal representation of a parsed heading."""

    level: int
    title: str
    body: str
    page_number: int | None


class PRSParser:
    """Parse cleaned markdown into structured document hierarchy."""

    def __init__(self) -> None:
        """Initialize parser."""
        self.page_pattern = re.compile(r"<<<PAGE:(\d+)>>>")

    def parse(
        self,
        markdown_text: str,
        document_id: str = "DOC-001",
    ) -> tuple[list[DocumentSection], list[DocumentClause]]:
        """
        Parse markdown into sections and clauses.

        Args:
            markdown_text: Cleaned markdown text.
            document_id: Base ID for sections/clauses.

        Returns:
            Tuple of (sections, clauses) lists.
        """
        # Extract page boundaries
        page_map = self._extract_page_map(markdown_text)

        # Split into blocks (heading + body)
        blocks = self._parse_blocks(markdown_text, page_map)

        # Organize into sections and clauses
        sections = []
        clauses = []
        current_section: DocumentSection | None = None
        section_order = 0
        clause_order = 0

        for block in blocks:
            if block.level == 1:
                # Top-level section
                section_id = f"{document_id}-section-{section_order + 1}"
                current_section = DocumentSection(
                    id=section_id,
                    title=block.title,
                    heading_level=block.level,
                    page_start=block.page_number,
                    page_end=block.page_number,
                    order=section_order,
                )
                sections.append(current_section)
                section_order += 1
                clause_order = 0
            else:
                # Clause-level (level 2 or deeper)
                # Only add as clause if it has a body (skip empty subsection headers)
                if not block.body:
                    continue

                if not current_section:
                    # Create a default "General" section if no section exists
                    section_id = f"{document_id}-section-0"
                    current_section = DocumentSection(
                        id=section_id,
                        title="General",
                        heading_level=1,
                        page_start=block.page_number,
                        page_end=block.page_number,
                        order=0,
                    )
                    sections.insert(0, current_section)

                clause_id = f"{document_id}-clause-{current_section.id.split('-')[-1]}-{clause_order + 1}"
                clause = DocumentClause(
                    id=clause_id,
                    section_id=current_section.id,
                    title=block.title,
                    body=block.body.strip(),
                    page_start=block.page_number,
                    page_end=block.page_number,
                    order=clause_order,
                )
                clauses.append(clause)
                clause_order += 1

        return sections, clauses

    def _extract_page_map(self, text: str) -> dict[int, int]:
        """
        Map character positions to page numbers.

        Returns:
            Dictionary mapping character offset to page number.
        """
        page_map = {}
        current_page = 1
        for match in self.page_pattern.finditer(text):
            page_map[match.start()] = int(match.group(1))
            current_page = int(match.group(1))
        return page_map

    def _get_page_for_offset(
        self,
        offset: int,
        page_map: dict[int, int],
    ) -> int | None:
        """Get page number for a given character offset."""
        current_page = None
        for pos, page in sorted(page_map.items()):
            if pos > offset:
                break
            current_page = page
        return current_page

    def _parse_blocks(
        self,
        text: str,
        page_map: dict[int, int],
    ) -> list[_ParsedHeading]:
        """
        Split markdown into heading + body blocks.

        Preserves context blocks without splitting sentences.
        """
        blocks = []
        current_page = None

        # Markdown heading pattern: # Title, ## Title, etc.
        heading_pattern = re.compile(r"^(#{1,6})\s+(.+?)$", re.MULTILINE)

        # Find all headings
        matches = list(heading_pattern.finditer(text))

        for idx, match in enumerate(matches):
            level = len(match.group(1))  # Count # symbols
            title = match.group(2).strip()

            # Body is from end of this heading to start of next heading
            body_start = match.end()
            body_end = matches[idx + 1].start() if idx + 1 < len(matches) else len(text)

            body = text[body_start:body_end].strip()

            # Remove any trailing page markers
            body = self.page_pattern.sub("", body).strip()

            # Get page number for this heading
            current_page = self._get_page_for_offset(match.start(), page_map) or current_page

            # Include heading even if body is empty (sections are containers)
            if title:
                blocks.append(
                    _ParsedHeading(
                        level=level,
                        title=title,
                        body=body,
                        page_number=current_page,
                    )
                )

        return blocks
