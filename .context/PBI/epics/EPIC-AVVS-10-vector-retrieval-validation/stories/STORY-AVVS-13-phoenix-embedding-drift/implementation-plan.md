# Implementation Plan: AVVS-13 - Export embedding clusters and drift telemetry to Arize Phoenix

## Overview

Implement **export embedding clusters and drift telemetry to arize phoenix** as a contract-first, testable capability aligned with `FR-007`.

**Acceptance Criteria**
- **Scenario 1:** Given a batch of 384-dim query/chunk embeddings and a reachable `AVVS_PHOENIX_ENDPOINT`; When the Phoenix drift exporter runs; Then telemetry is exported with status `exported = True` and low-similarity cluster counts are returned
- **Scenario 2:** Given an embedding batch mixing 384-dim and 768-dim vectors; When batch validation executes; Then a dimensionality mismatch error is raised immediately
- **Scenario 3:** Given `AVVS_PHOENIX_ENDPOINT` is unset or unreachable during a local/CI `pytest` run; When the exporter attempts to publish embedding telemetry; Then it logs a non-fatal warning, writes local drift summary JSON, and allows the evaluation run to succeed

## Technical Approach

**Chosen approach**
- Implement story behavior in small, independently testable modules.
- Validate inputs with Pydantic v2 before network, provider, or database work.
- Return canonical `CaseResult`, `MetricScore`, `EvalRun`, or reporting structures.
- Preserve timeout, fail-fast, tier, and cost-control settings from `AVVSSettings`.

**Alternatives considered**
- Direct provider calls inside tests: rejected due to nondeterminism and transport coupling.
- Ad hoc JSON dictionaries: rejected because they duplicate canonical schemas.
- Separate models for CLI, HTTP, and reports: rejected because one canonical model should feed all surfaces.

**Why this approach**
- ✅ Deterministic unit and integration coverage.
- ✅ Clear stage ordering and short-circuit behavior.
- ✅ Stable JSON, OpenAPI, pytest, and report integration.
- ❌ Trade-off: Adapter and contract boilerplate is required, but prevents drift.

**Library verification**
- The project pins Pydantic v2, Pydantic Settings, pytest, and PyYAML.
- Context7 verification was unavailable in this environment. Verify chosen external APIs against the exact installed package versions before use.

## Scope & Technical Notes

**In scope**
- Embedding drift summary calculator (mean cosine similarity, low-similarity tail percentage, dimensionality check).
- OpenInference-compatible exporter targeting `AVVS_PHOENIX_ENDPOINT` (`http://localhost:6006` / `4317`).
- Graceful offline degradation when self-hosted Phoenix Docker container is not running.

**Core implementation hint**
`src/avvs/observability/phoenix_drift.py`, `tests/test_phoenix_drift.py`.

**Existing foundations**
- `src/avvs/schemas.py`
- `src/avvs/config.py`
- `.context/SRS/api-contracts.yaml`
- `pyproject.toml`
- `requirements.txt`

## UI/UX Design (if applicable)

No graphical UI is required for this story.

For CLI, GitHub Step Summary, Markdown, HTML, or PR output:
- Put status and blocking outcome first.
- Include affected case IDs and exact metric deltas.
- Separate functional, security, and infrastructure outcomes.
- Never print prompts, secrets, credentials, or raw token data.
- Flush artifacts before a non-zero process exit.

## Types & Type Safety
- Reuse existing Pydantic v2 models where applicable.
- Add fields only to canonical contracts that need them.
- Validate enum, range, identifier, and collection constraints at boundaries.
- Use timezone-aware UTC timestamps for run records.
- Serialize only `model_dump(mode="json")` output.

## Implementation Checklist
- [ ] Confirm inputs and acceptance scenarios from `story.md`.
- [ ] Add or update Pydantic settings/contracts and OpenAPI parity if required.
- [ ] Implement the smallest domain module for the behavior.
- [ ] Add adapter seams for external providers/databases/services.
- [ ] Implement deterministic validation and canonical failure classification.
- [ ] Add success, failure, boundary, timeout, and missing-dependency tests.
- [ ] Emit stable JSON/CLI/report artifacts.
- [ ] Verify secret redaction and no network calls in offline unit tests.
- [ ] Run targeted pytest tests, lint, and the smallest relevant CI validation.

## Files to Create or Modify
- `src/avvs/`: domain module and orchestration code for this story.
- `src/avvs/schemas.py`: only if the canonical contract needs fields.
- `src/avvs/config.py`: only if story-specific settings are required.
- `tests/`: unit and integration coverage.
- `datasets/`: only for versioned reproducible fixtures.
- `.context/SRS/api-contracts.yaml`: only for HTTP-facing changes.
- `artifacts/`: generated run/report output, not source implementation.

Story source: `.context/PBI/epics/EPIC-AVVS-10-vector-retrieval-validation/stories/STORY-AVVS-13-phoenix-embedding-drift/story.md`

## Test Case Traceability

Acceptance test plan: `.context/PBI/epics/EPIC-AVVS-10-vector-retrieval-validation/stories/STORY-AVVS-13-phoenix-embedding-drift/acceptance-test-plan.md`

Mapped test outlines:
- Should compute drift summary and export OpenInference payload when Phoenix endpoint is reachable
- Should degrade gracefully to local JSON artifact when Arize Phoenix is offline or unset
- Should reject batches with inconsistent vector dimensions or non-finite NaN/Inf coordinates

## Implementation Verification
- Targeted pytest suite passes.
- Negative and boundary fixtures produce exact errors/buckets.
- External provider calls are mocked or skipped in PR/unit execution.
- JSON artifacts validate against Pydantic/OpenAPI contracts.
- CLI/GitHub output is written before a non-zero exit.
- Gitleaks reports no credential or secret exposure.
