from pathlib import Path

import pytest

from app.parsing.adapters.itsar_adapter import (
    ItsarAdapter,
    ItsarAdapterError,
    ItsarAdapterInput,
    REFERENCE_PATTERN,
    build_itsar_artifacts,
)
from app.schemas import NodeType, RequirementType

FIXTURES_DIR = Path(__file__).resolve().parent.parent / "fixtures" / "itsar"


def _load_fixture(name: str) -> str:
    return (FIXTURES_DIR / name).read_text(encoding="utf-8")


def test_itsar_adapter_parses_realistic_sample() -> None:
    adapter = ItsarAdapter()
    result = adapter.parse(
        ItsarAdapterInput(
            standard_name="Indian Telecom Security Assurance Requirements - IP Router",
            version="2.0.0",
            source_path="tests/fixtures/itsar/itsar_router_sample.md",
            source_text=_load_fixture("itsar_router_sample.md"),
            product_name="IP Router",
        )
    )

    clause_ids = [requirement.clause_id for requirement in result.requirements]
    section_ids = [node.identifier for node in result.nodes if node.node_type is NodeType.SECTION]

    assert "2.1.1" in clause_ids
    assert "3.2.4" in clause_ids
    assert "2.1" in section_ids
    assert "3.2" in section_ids
    assert result.statistics["requirement_count"] == 5
    assert any(item.requirement_type is RequirementType.SPECIFIC for item in result.requirements)
    assert clause_ids == ["2.1.1", "2.1.2", "2.1.3", "2.2.1", "3.2.4"]


def test_itsar_adapter_preserves_multi_page_ranges() -> None:
    adapter = ItsarAdapter()
    result = adapter.parse(
        ItsarAdapterInput(
            standard_name="Indian Telecom Security Assurance Requirements - IP Router",
            version="2.0.0",
            source_path="tests/fixtures/itsar/itsar_multi_page_clause.md",
            source_text=_load_fixture("itsar_multi_page_clause.md"),
            product_name="IP Router",
        )
    )

    requirement = result.requirements[0]
    assert requirement.page_start == 21
    assert requirement.page_end == 22


def test_itsar_adapter_reports_missing_references_in_statistics() -> None:
    adapter = ItsarAdapter()
    result = adapter.parse(
        ItsarAdapterInput(
            standard_name="Indian Telecom Security Assurance Requirements - IP Router",
            version="2.0.0",
            source_path="tests/fixtures/itsar/itsar_missing_reference.md",
            source_text=_load_fixture("itsar_missing_reference.md"),
            product_name="IP Router",
        )
    )

    assert result.statistics["missing_references_count"] == 1
    assert result.requirements[0].references == ()


def test_itsar_adapter_requires_page_markers() -> None:
    adapter = ItsarAdapter()
    with pytest.raises(ItsarAdapterError):
        adapter.parse(
            ItsarAdapterInput(
                standard_name="Indian Telecom Security Assurance Requirements - IP Router",
                version="2.0.0",
                source_path="inline",
                source_text="Chapter 2: Common Security Requirements",
                product_name="IP Router",
            )
        )


def test_build_itsar_artifacts_returns_repository_shapes() -> None:
    adapter = ItsarAdapter()
    parsed = adapter.parse(
        ItsarAdapterInput(
            standard_name="Indian Telecom Security Assurance Requirements - IP Router",
            version="2.0.0",
            source_path="tests/fixtures/itsar/itsar_router_sample.md",
            source_text=_load_fixture("itsar_router_sample.md"),
            product_name="IP Router",
        )
    )

    artifacts = build_itsar_artifacts(parsed)

    assert "standard" in artifacts.standard_payload
    assert len(artifacts.nodes_payload) > 0
    assert len(artifacts.requirements_payload) == parsed.statistics["requirement_count"]
    # derived fields are present on parsed Requirement objects
    first = parsed.requirements[0]
    assert first.embedding_text is not None
    assert first.requirement_text is not None


def test_itsar_adapter_cleans_requirement_body_noise() -> None:
    adapter = ItsarAdapter()
    raw_body = (
        "ITSAR No: ITSAR310062512\n"
        "\n"
        "Page 16 of 79\n"
        "\n"
        "The various user and machine accounts on a system shall be protected from misuse. To\n"
        "this end, an authentication attribute shall be used, which, when combined with the\n"
        "username, shall enable unambiguous authentication and identification of the authorized\n"
        "user. Authentication attributes include.\n"
        "* Cryptographic keys\n"
        "* Token\n"
        "* Passwords\n"
        "Requirement:\n"
        "\n"
        "Users shall be identified unambiguously by the L2 and (or) L3 LAN Switch."
    )

    cleaned = adapter._clean_requirement_body(raw_body)

    assert "ITSAR No" not in cleaned
    assert "Page 16 of 79" not in cleaned
    assert "Requirement:" not in cleaned
    assert "The various user and machine accounts on a system shall be protected from misuse." in cleaned
    assert "Users shall be identified unambiguously by the L2 and (or) L3 LAN Switch." in cleaned
    assert "\n\n" in cleaned


def test_itsar_adapter_removes_multiline_reference_markers() -> None:
    adapter = ItsarAdapter()
    raw_body = (
        "The switch shall support secure firmware updates.\n"
        "[Ref: NIST SP 800-53 Rev. 5\n"
        "https://nvlpubs.nist.gov/nistpubs/SpecialPublications/NIST.SP.800-53r5.pdf"
    )

    cleaned_body = adapter._clean_requirement_body(raw_body)
    normalized_body = adapter._strip_reference_markers(cleaned_body)

    assert "[Ref:" not in normalized_body
    assert "https://nvlpubs.nist.gov" not in normalized_body
