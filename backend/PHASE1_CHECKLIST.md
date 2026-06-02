# Phase 1 Checklist

## Goal

Build a stable backend foundation that is standard-agnostic, strongly typed, and test-backed before starting ITSAR-specific parsing.

## Guardrails

- Keep shared models generic, not ITSAR-specific.
- Use Pydantic v2 strict validation for all schema boundaries.
- Preserve clear separation between schemas, repository contracts, configuration, and parsing logic.
- Add or update tests with every behavioral change.
- Do not introduce matching or coverage heuristics until repository contracts are stable.

## Phase 1A: Core Foundation

### Checklist

- [x] Create a shared strict schema base model.
- [x] Define document schemas:
  - [x] `Document`
  - [x] `DocumentSection`
  - [x] `DocumentClause`
- [x] Define standards schemas:
  - [x] `Standard`
  - [x] `StandardVersion`
  - [x] `StandardNode`
  - [x] `Requirement`
  - [x] `RequirementReference`
- [x] Define assessment/result schemas:
  - [x] `ApplicabilityDecision`
  - [x] `MatchCandidate`
  - [x] `MatchResult`
  - [x] `CoverageResult`
  - [x] `EvidenceItem`
  - [x] `AssessmentReport`
- [x] Export schema contracts from `app/schemas/__init__.py`.
- [x] Add schema validation and serialization tests.

### Exit Criteria

- [x] All core models validate strict inputs correctly.
- [x] Invalid payloads fail with predictable validation errors.
- [x] `model_dump()` output is stable for nested objects.

## Phase 1B: Configuration Layer

### Checklist

- [x] Create environment-aware settings using `pydantic-settings`.
- [x] Support:
  - [x] `development`
  - [x] `test`
  - [x] `production`
- [x] Add required environment variables:
  - [x] `APP_ENV`
  - [x] `DATA_DIR`
  - [x] `UPLOAD_DIR`
  - [x] `STANDARDS_DIR`
  - [x] `EMBEDDING_MODEL`
  - [x] `LOG_LEVEL`
- [x] Add useful derived directories for future phases.
- [x] Add tests for defaults and environment overrides.

### Exit Criteria

- [x] Settings load without runtime import errors.
- [x] Environment overrides work in tests.
- [x] Directory paths are normalized consistently.

## Phase 1C: Repository Contracts

### Checklist

- [x] Create `StandardRepository` abstract base class.
- [x] Define methods:
  - [x] `load_standard()`
  - [x] `load_version()`
  - [x] `load_requirement()`
  - [x] `load_requirements()`
  - [x] `load_node()`
- [x] Create a file-based repository implementation.
- [x] Keep implementation fully standard-agnostic.
- [x] Add dependency injection helpers for services and API usage.
- [x] Add repository tests using sample JSON payloads.

### Exit Criteria

- [x] Repository can load standard metadata, versions, nodes, and requirements.
- [x] Missing records raise clear domain errors.
- [x] Contracts do not depend on ITSAR-specific file formats beyond generic JSON structure.

## Continuous Validation

- [x] Run schema tests after schema implementation.
- [x] Run config tests after settings implementation.
- [x] Run repository tests after repository implementation.
- [x] Run the full backend test subset for Phase 1 before moving to Phase 2.

## Ready for Phase 2 When

- [x] Core contracts are stable.
- [x] Repositories can load normalized standard artifacts.
- [x] Settings support local development and test execution cleanly.
- [x] Tests are passing consistently.
