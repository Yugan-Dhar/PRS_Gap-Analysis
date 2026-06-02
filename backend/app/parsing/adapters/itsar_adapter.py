"""ITSAR adapter that normalizes extracted text into repository artifacts."""

from __future__ import annotations

import re
from dataclasses import dataclass
from datetime import date
from pathlib import Path

from pydantic import Field

from app.schemas.base import StrictSchemaModel
from app.schemas.standards import (
    NodeType,
    ReferenceType,
    Requirement,
    RequirementReference,
    RequirementType,
    Standard,
    StandardNode,
    StandardVersion,
)

PAGE_MARKER_PATTERN = re.compile(r"(?m)^<<<PAGE:(?P<page>\d+)>>>\s*$")
CHAPTER_PATTERN = re.compile(r"(?im)^chapter\s+(?P<identifier>\d+)\s*:\s*(?P<title>.+)$")
SECTION_PATTERN = re.compile(r"(?im)^section\s+(?P<identifier>\d+\.\d+)\s*:\s*(?P<title>.+)$")
CLAUSE_PATTERN = re.compile(
    r"(?im)^(?P<identifier>\d+\.\d+\.\d+)\s+(?P<title>.+?)\s*$\n+\s*requirement\s*:\s*$"
)
REFERENCE_PATTERN = re.compile(r"\[(?P<label>Ref|Refs?)\s*:\s*(?P<body>[\s\S]+?)\]", re.IGNORECASE)


class ItsarAdapterError(ValueError):
    """Raised when ITSAR content cannot be normalized safely."""


class ItsarAdapterInput(StrictSchemaModel):
    """Input contract for ITSAR text normalization."""

    standard_code: str = Field(default="ITSAR", min_length=1)
    standard_name: str = Field(min_length=1)
    standard_family: str = Field(default="telecom", min_length=1)
    version: str = Field(min_length=1)
    source_path: str = Field(min_length=1)
    source_text: str = Field(min_length=1)
    source_format: str = Field(default="markdown", min_length=1)
    release_date: date | None = None
    product_name: str = Field(min_length=1)


class ItsarAdapterResult(StrictSchemaModel):
    """Normalized ITSAR repository payload before persistence."""

    standard: Standard
    version: StandardVersion
    nodes: tuple[StandardNode, ...]
    requirements: tuple[Requirement, ...]
    statistics: dict[str, int]


class ItsarBuildArtifacts(StrictSchemaModel):
    """Repository JSON artifacts produced by the builder."""

    standard_payload: dict[str, object]
    nodes_payload: tuple[dict[str, object], ...]
    requirements_payload: tuple[dict[str, object], ...]
    statistics: dict[str, int]


@dataclass(frozen=True)
class _ClauseMatch:
    identifier: str
    title: str
    body: str
    page_start: int
    page_end: int


class ItsarAdapter:
    """Normalize cleaned ITSAR text into standard repository records."""

    def parse(self, payload: ItsarAdapterInput) -> ItsarAdapterResult:
        text = self._normalize_text(payload.source_text)
        pages = self._extract_pages(text)
        clause_matches = self._extract_clause_matches(pages)

        if not clause_matches:
            raise ItsarAdapterError("No ITSAR requirement clauses were detected in the source text.")

        first_requirement_page = min(item.page_start for item in clause_matches)
        content_pages = [(page, body) for page, body in pages if page >= first_requirement_page]
        chapter_nodes = self._extract_chapter_nodes(payload, content_pages)
        section_nodes = self._extract_section_nodes(payload, content_pages, chapter_nodes)

        nodes = [*chapter_nodes, *section_nodes]
        requirements = [
            self._build_requirement(payload, match)
            for match in clause_matches
        ]

        requirement_nodes = [
            self._build_requirement_node(payload, requirement, section_nodes)
            for requirement in requirements
        ]
        nodes.extend(requirement_nodes)

        statistics = {
            "chapter_count": len(chapter_nodes),
            "section_count": len(section_nodes),
            "requirement_count": len(requirements),
            "requirement_with_references_count": sum(1 for item in requirements if item.references),
            "missing_references_count": sum(1 for item in requirements if not item.references),
        }

        return ItsarAdapterResult(
            standard=Standard(
                code=payload.standard_code,
                name=payload.standard_name,
                family=payload.standard_family,
                description=f"Normalized ITSAR repository for {payload.product_name}",
            ),
            version=StandardVersion(
                standard_code=payload.standard_code,
                version=payload.version,
                source_format=payload.source_format,
                source_path=payload.source_path,
                release_date=payload.release_date,
                is_active=True,
            ),
            nodes=tuple(nodes),
            requirements=tuple(requirements),
            statistics=statistics,
        )

    @staticmethod
    def _normalize_text(source_text: str) -> str:
        return source_text.replace("\r\n", "\n").replace("\r", "\n")

    def _extract_pages(self, text: str) -> list[tuple[int, str]]:
        matches = list(PAGE_MARKER_PATTERN.finditer(text))
        if not matches:
            raise ItsarAdapterError("ITSAR source text must include page markers like <<<PAGE:18>>>.")

        pages: list[tuple[int, str]] = []
        for index, match in enumerate(matches):
            start = match.end()
            end = matches[index + 1].start() if index + 1 < len(matches) else len(text)
            pages.append((int(match.group("page")), text[start:end].strip()))
        return pages

    def _extract_chapter_nodes(
        self,
        payload: ItsarAdapterInput,
        pages: list[tuple[int, str]],
    ) -> list[StandardNode]:
        matches = self._extract_heading_matches(pages, CHAPTER_PATTERN)
        return [
            StandardNode(
                id=f"{payload.standard_code.lower()}-{payload.version}-chapter-{item['identifier']}",
                standard_code=payload.standard_code,
                standard_version=payload.version,
                node_type=NodeType.CHAPTER,
                identifier=item["identifier"],
                title=item["title"],
                order=order,
                page_start=item["page"],
                page_end=item["page"],
            )
            for order, item in enumerate(matches, start=1)
        ]

    def _extract_section_nodes(
        self,
        payload: ItsarAdapterInput,
        pages: list[tuple[int, str]],
        chapter_nodes: list[StandardNode],
    ) -> list[StandardNode]:
        chapter_lookup = {node.identifier: node.id for node in chapter_nodes}
        matches = self._extract_heading_matches(pages, SECTION_PATTERN)
        return [
            StandardNode(
                id=f"{payload.standard_code.lower()}-{payload.version}-section-{item['identifier'].replace('.', '-')}",
                standard_code=payload.standard_code,
                standard_version=payload.version,
                node_type=NodeType.SECTION,
                identifier=item["identifier"],
                title=item["title"],
                parent_id=chapter_lookup.get(item["identifier"].split(".")[0]),
                order=order,
                page_start=item["page"],
                page_end=item["page"],
            )
            for order, item in enumerate(matches, start=1)
        ]

    def _extract_heading_matches(
        self,
        pages: list[tuple[int, str]],
        pattern: re.Pattern[str],
    ) -> list[dict[str, str | int]]:
        matches: list[dict[str, str | int]] = []
        seen: set[str] = set()
        for page_number, content in pages:
            for match in pattern.finditer(content):
                identifier = match.group("identifier").strip()
                if identifier in seen:
                    continue
                seen.add(identifier)
                matches.append(
                    {
                        "identifier": identifier,
                        "title": self._clean_title(match.group("title")),
                        "page": page_number,
                    }
                )
        return matches

    def _extract_clause_matches(self, pages: list[tuple[int, str]]) -> list[_ClauseMatch]:
        whole_text = "\n\n".join(f"<<<PAGE:{page}>>>\n{content}" for page, content in pages)
        page_positions = [(match.start(), int(match.group("page"))) for match in PAGE_MARKER_PATTERN.finditer(whole_text)]
        clause_matches = list(CLAUSE_PATTERN.finditer(whole_text))
        parsed: list[_ClauseMatch] = []

        for index, match in enumerate(clause_matches):
            body_start = match.end()
            body_end = clause_matches[index + 1].start() if index + 1 < len(clause_matches) else len(whole_text)
            clause_body = whole_text[body_start:body_end].strip()
            clause_body = PAGE_MARKER_PATTERN.sub("", clause_body)
            clause_body = self._strip_trailing_heading_noise(clause_body)
            clause_body = self._clean_requirement_body(clause_body)
            page_start = self._page_for_offset(page_positions, match.start())
            page_end = self._page_for_offset(page_positions, body_end - 1)
            parsed.append(
                _ClauseMatch(
                    identifier=match.group("identifier").strip(),
                    title=self._clean_title(match.group("title")),
                    body=re.sub(r"\n{3,}", "\n\n", clause_body).strip(),
                    page_start=page_start,
                    page_end=page_end,
                )
            )
        return parsed

    @staticmethod
    def _page_for_offset(page_positions: list[tuple[int, int]], offset: int) -> int:
        current_page = page_positions[0][1]
        for position, page in page_positions:
            if position > offset:
                break
            current_page = page
        return current_page

    @staticmethod
    def _strip_trailing_heading_noise(text: str) -> str:
        text = re.sub(r"(?im)^section\s+\d+\.\d+\s*:.*$", "", text).strip()
        text = re.sub(r"(?im)^chapter\s+\d+\s*:.*$", "", text).strip()
        return text

    @staticmethod
    def _clean_requirement_body(text: str) -> str:
        text = re.sub(
            r"(?m)^[ \t]*(?:ITSAR\s+No[:\-\s]*\S+|Page\s+\d+(?:\s+of\s+\d+)?|Requirement\s*:?)\s*$",
            "",
            text,
        )
        text = re.sub(r"(?m)^[ \t]*(?:section|chapter)\s+\d+(?:\.\d+)*\s*[:\-].*$", "", text)
        text = re.sub(r"(?m)^[ \t]*\d+\.\d+\.\d+\s+.+$", "", text)
        text = re.sub(r"-\n[ \t]*", "", text)
        text = re.sub(r"\n{2,}", "\n\n", text)
        paragraphs = [
            re.sub(r"(?<=\S)\n(?=\S)", " ", paragraph).strip()
            for paragraph in text.split("\n\n")
            if paragraph.strip()
        ]
        text = "\n\n".join(paragraphs)
        text = re.sub(r"[ \t]{2,}", " ", text)
        return text.strip()

    @staticmethod
    def _clean_title(title: str) -> str:
        return re.sub(r"\s+", " ", title).strip()

    @staticmethod
    def _strip_reference_markers(text: str) -> str:
        text = REFERENCE_PATTERN.sub("", text)
        text = re.sub(r"(?is)\[(?:Ref|Refs?)\s*:[^\]]*(?:\]|$)", "", text)
        return text.strip()

    def _build_requirement(
        self,
        payload: ItsarAdapterInput,
        match: _ClauseMatch,
    ) -> Requirement:
        cleaned_body = self._clean_requirement_body(match.body)
        references = tuple(self._extract_references(cleaned_body))
        normalized_body = self._strip_reference_markers(cleaned_body)
        requirement_type = (
            RequirementType.COMMON
            if match.identifier.startswith("2.")
            else RequirementType.SPECIFIC
        )
        # Derived fields for embeddings and analytics
        obligation = self._extract_obligation(normalized_body)
        domain = self._derive_domain(match.title, normalized_body)
        requirement_text = f"{match.title}. {normalized_body}".strip()
        embedding_text = f"{domain}. {match.title}. {normalized_body}".strip()
        return Requirement(
            id=f"{payload.standard_code.lower()}-{payload.version}-{match.identifier.replace('.', '-')}",
            standard_code=payload.standard_code,
            standard_version=payload.version,
            node_id=f"{payload.standard_code.lower()}-{payload.version}-section-{'.'.join(match.identifier.split('.')[:2]).replace('.', '-')}",
            clause_id=match.identifier,
            title=match.title,
            body=normalized_body,
            requirement_type=requirement_type,
            applicability_tags=(payload.product_name.lower().replace(" ", "-"),),
            references=references,
            page_start=match.page_start,
            page_end=match.page_end,
            domain=domain,
            obligation=obligation,
            requirement_text=requirement_text,
            embedding_text=embedding_text,
        )

    @staticmethod
    def _extract_obligation(text: str) -> str | None:
        """Detect obligation keywords in requirement text."""
        m = re.search(r"\b(shall|must|should|may)\b", text, re.IGNORECASE)
        return m.group(1).lower() if m else None

    @staticmethod
    def _derive_domain(title: str, body: str) -> str:
        """Heuristic domain derivation from title/body keywords."""
        combined = f"{title}. {body}".lower()
        mapping = [
            ("authentication", ["authentic", "authentication", "identif"]),
            ("cryptography", ["cryptograph", "crypto", "encryption", "key"]),
            ("logging", ["log", "audit", "monitoring", "siem"]),
            ("access control", ["access control", "access", "acl", "authorization"]),
            ("network", ["tcp", "udp", "ip", "network", "routing", "switch"]),
            ("firmware", ["firmware", "update", "upgrade"]),
            ("configuration", ["configur", "configuration", "setting", "parameter"]),
            ("availability", ["availability", "redundan", "failover"]),
            ("integrity", ["integrit", "checksum", "hash"]),
        ]
        for name, keys in mapping:
            for key in keys:
                if key in combined:
                    return name.capitalize()
        return "General"

    def _build_requirement_node(
        self,
        payload: ItsarAdapterInput,
        requirement: Requirement,
        section_nodes: list[StandardNode],
    ) -> StandardNode:
        section_lookup = {node.identifier: node.id for node in section_nodes}
        section_identifier = ".".join(requirement.clause_id.split(".")[:2])
        return StandardNode(
            id=f"{requirement.id}-node",
            standard_code=payload.standard_code,
            standard_version=payload.version,
            node_type=NodeType.REQUIREMENT,
            identifier=requirement.clause_id,
            title=requirement.title,
            parent_id=section_lookup.get(section_identifier),
            order=self._clause_order(requirement.clause_id),
            page_start=requirement.page_start,
            page_end=requirement.page_end,
        )

    @staticmethod
    def _clause_order(clause_id: str) -> int:
        parts = [int(item) for item in clause_id.split(".")]
        return (parts[0] * 10_000) + (parts[1] * 100) + parts[2]

    def _extract_references(self, body: str) -> list[RequirementReference]:
        references: list[RequirementReference] = []
        for match in REFERENCE_PATTERN.finditer(body):
            locator = match.group("body").strip()
            reference_type = ReferenceType.URL if locator.lower().startswith("http") else ReferenceType.STANDARD
            references.append(
                RequirementReference(
                    type=reference_type,
                    label=match.group("label"),
                    locator=locator,
                )
            )
        return references


def build_itsar_artifacts(parsed: ItsarAdapterResult) -> ItsarBuildArtifacts:
    """Build repository JSON payloads from normalized ITSAR records."""

    return ItsarBuildArtifacts(
        standard_payload={
            "standard": parsed.standard.model_dump(mode="json"),
            "versions": [parsed.version.model_dump(mode="json")],
        },
        nodes_payload=tuple(node.model_dump(mode="json") for node in parsed.nodes),
        requirements_payload=tuple(
            requirement.model_dump(mode="json")
            for requirement in parsed.requirements
        ),
        statistics=parsed.statistics,
    )


def write_itsar_artifacts(artifacts: ItsarBuildArtifacts, output_dir: Path) -> None:
    """Persist ITSAR repository artifacts to disk."""

    output_dir.mkdir(parents=True, exist_ok=True)
    (output_dir / "standard.json").write_text(
        _dump_json(artifacts.standard_payload),
        encoding="utf-8",
    )
    (output_dir / "nodes.json").write_text(
        _dump_json(list(artifacts.nodes_payload)),
        encoding="utf-8",
    )
    (output_dir / "requirements.json").write_text(
        _dump_json(list(artifacts.requirements_payload)),
        encoding="utf-8",
    )


def _dump_json(payload: object) -> str:
    import json

    return json.dumps(payload, indent=2, ensure_ascii=True)
