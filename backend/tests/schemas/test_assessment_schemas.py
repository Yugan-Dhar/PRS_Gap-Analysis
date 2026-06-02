from datetime import UTC, datetime

from pydantic import ValidationError

from app.schemas import (
    ApplicabilityDecision,
    ApplicabilityStatus,
    AssessmentReport,
    CoverageResult,
    CoverageStatus,
    EvidenceItem,
    MatchCandidate,
    MatchResult,
    MatchStatus,
)


def test_assessment_models_validate_and_serialize() -> None:
    applicability = ApplicabilityDecision(
        requirement_id="req-1",
        project_id="project-1",
        status=ApplicabilityStatus.APPLICABLE,
        reason="Router deployment with external management plane.",
        matched_tags=("router",),
    )
    candidate = MatchCandidate(
        requirement_id="req-1",
        document_clause_id="clause-1",
        retrieval_score=0.82,
        lexical_score=0.71,
        semantic_score=0.88,
    )
    result = MatchResult(
        requirement_id="req-1",
        document_clause_id="clause-1",
        status=MatchStatus.MATCHED,
        confidence=0.91,
        rationale="The PRS clause explicitly mandates mutual authentication.",
    )
    coverage = CoverageResult(
        requirement_id="req-1",
        status=CoverageStatus.COVERED,
        confidence=0.89,
        matched_clause_ids=("clause-1",),
        summary="Requirement is fully addressed by the uploaded PRS.",
    )
    evidence = EvidenceItem(
        id="evidence-1",
        requirement_id="req-1",
        document_clause_id="clause-1",
        excerpt="The product shall use mutual authentication for OAM.",
        page_number=7,
        explanation="This sentence directly satisfies the ITSAR requirement.",
        confidence=0.9,
    )
    report = AssessmentReport(
        id="report-1",
        project_id="project-1",
        standard_code="ITSAR",
        standard_version="2.0.0",
        generated_at=datetime(2026, 6, 1, 10, 0, tzinfo=UTC),
        coverage_summary={"covered": 1},
        result_ids=("req-1",),
        evidence_ids=("evidence-1",),
    )

    assert applicability.status is ApplicabilityStatus.APPLICABLE
    assert candidate.model_dump()["retrieval_score"] == 0.82
    assert result.status is MatchStatus.MATCHED
    assert coverage.status is CoverageStatus.COVERED
    assert evidence.page_number == 7
    assert report.model_dump()["standard_code"] == "ITSAR"


def test_match_candidate_rejects_out_of_range_scores() -> None:
    try:
        MatchCandidate(
            requirement_id="req-1",
            document_clause_id="clause-1",
            retrieval_score=1.1,
        )
    except ValidationError as exc:
        assert "retrieval_score" in str(exc)
    else:
        raise AssertionError("ValidationError was expected")
