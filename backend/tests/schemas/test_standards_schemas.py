from datetime import date

from pydantic import ValidationError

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


def test_standard_family_models_validate() -> None:
    standard = Standard(code="ITSAR", name="Indian Telecom Security Assurance Requirements", family="telecom")
    version = StandardVersion(
        standard_code="ITSAR",
        version="2.0.0",
        source_format="json",
        source_path="data/standards/itsar",
        release_date=date(2025, 12, 1),
    )
    node = StandardNode(
        id="node-1",
        standard_code="ITSAR",
        standard_version="2.0.0",
        node_type=NodeType.SECTION,
        identifier="2.1",
        title="Access and Authorization",
        order=1,
        page_start=18,
        page_end=24,
    )

    assert standard.code == "ITSAR"
    assert version.model_dump()["version"] == "2.0.0"
    assert node.node_type is NodeType.SECTION


def test_requirement_serialization_preserves_nested_references() -> None:
    requirement = Requirement(
        id="req-1",
        standard_code="ITSAR",
        standard_version="2.0.0",
        node_id="node-1",
        clause_id="2.1.1",
        title="Authentication for Product Management and Maintenance interfaces",
        body="The router shall support mutual authentication.",
        requirement_type=RequirementType.COMMON,
        applicability_tags=("router", "api"),
        references=(
            RequirementReference(
                type=ReferenceType.STANDARD,
                label="TSDSI STD T1.3GPP 33.117",
                locator="Section 4.2.3.4.4.1",
            ),
        ),
        page_start=18,
        page_end=18,
    )

    dumped = requirement.model_dump()

    assert dumped["references"][0]["type"] == ReferenceType.STANDARD
    assert dumped["applicability_tags"] == ("router", "api")


def test_standard_node_rejects_invalid_order_type() -> None:
    try:
        StandardNode(
            id="node-1",
            standard_code="ITSAR",
            standard_version="2.0.0",
            node_type=NodeType.CHAPTER,
            identifier="2",
            title="Common Security Requirements",
            order="1",
        )
    except ValidationError as exc:
        assert "order" in str(exc)
    else:
        raise AssertionError("ValidationError was expected")
