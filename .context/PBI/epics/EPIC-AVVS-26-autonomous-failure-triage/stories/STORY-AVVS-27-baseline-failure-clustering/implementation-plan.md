# Implementation Plan: AVVS-27 - Cluster failing evaluation cases against Last Known Good Build into root-cause buckets

## Overview

Implement **cluster failing evaluation cases against last known good build into root-cause buckets** as a contract-first, testable capability aligned with `FR-017`.

**Acceptance Criteria**
- **Scenario 1:** Given a Last Known Good Build where all 40 cases passed and a current `EvalRun` with 3 `retrieval_miss`, 2 `prompt_drift`, and 1 `tool_timeout`; When the baseline clustering engine runs; Then it produces 3 `TriageCluster` entries with exact `case_count` (`3`, `2`, `1`), affected `case_ids`, and metric deltas vs. baseline
- **Scenario 2:** Given a failing `EvalRun` when no prior Last Known Good Build JSON exists yet; When triage clustering is invoked with `baseline_run = None`; Then it clusters all current failing cases standalone without crashing and marks baseline comparison as `initial_run`
- **Scenario 3:** Given an `EvalRun` where `100%` of cases passed; When triage clustering executes; Then `triage_clusters` is an empty list `[]` with zero false-positive alerts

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
- Baseline comparator identifying newly regressed `case_id`s vs. persistent failures and recovered cases.
- Deterministic clustering into `retrieval_miss`, `prompt_drift`, `schema_violation`, `security_bypass`, and `tool_timeout` producing `TriageCluster` objects.
- Graceful fallback when no prior baseline artifact exists or optional MCP servers are unconfigured.

**Core implementation hint**
`src/avvs/reporting/triage.py`, `tests/test_failure_triage.py`.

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

Story source: `.context/PBI/epics/EPIC-AVVS-26-autonomous-failure-triage/stories/STORY-AVVS-27-baseline-failure-clustering/story.md`

## Test Case Traceability

Acceptance test plan: `.context/PBI/epics/EPIC-AVVS-26-autonomous-failure-triage/stories/STORY-AVVS-27-baseline-failure-clustering/acceptance-test-plan.md`

Mapped test outlines:
- Should partition mixed failing run into severity-ordered TriageClusters with exact baseline regression deltas
- Should infer fallback bucket when failure_bucket is None and handle missing baseline without crashing
- Should return empty cluster list on 100 percent passing EvalRun

## Implementation Verification
- Targeted pytest suite passes.
- Negative and boundary fixtures produce exact errors/buckets.
- External provider calls are mocked or skipped in PR/unit execution.
- JSON artifacts validate against Pydantic/OpenAPI contracts.
- CLI/GitHub output is written before a non-zero exit.
- Gitleaks reports no credential or secret exposure.
