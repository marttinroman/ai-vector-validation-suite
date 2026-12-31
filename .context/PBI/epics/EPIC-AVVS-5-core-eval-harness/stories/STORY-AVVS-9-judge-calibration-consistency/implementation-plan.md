# Implementation Plan: AVVS-9 - Validate LLM judge calibration agreement and pass@k / pass^k stability

## Overview

Implement **validate llm judge calibration agreement and pass@k / pass^k stability** as a contract-first, testable capability aligned with `FR-004`.

**Acceptance Criteria**
- **Scenario 1:** Given a 25-case human-labeled calibration dataset where the configured judge agrees on 23 cases (`92%`); When the calibration benchmark executes; Then `agreement_rate` is `0.92`, no drift warning is emitted, and the calibration check passes
- **Scenario 2:** Given a judge configuration that agrees with human labels on only 18 of 25 calibration cases (`72%`); When the calibration benchmark evaluates `agreement_rate < 0.85`; Then the report emits an explicit judge-drift warning with confusion counts and fails strict calibration mode
- **Scenario 3:** Given a non-deterministic case executed `k = 3` times that passes twice and fails once; When consistency metrics are computed; Then `pass@3` equals `1.0` while `pass^3` equals `0.0`, exposing instability for nightly review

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
- Human-labeled golden calibration fixture (`datasets/calibration_v1.json`) with binary/ordinal ground-truth labels.
- Agreement calculator computing exact match / Cohen-style agreement rate and confusion summary against `judge_agreement_min = 0.85`.
- Multi-run consistency calculator computing both `pass@k` (at least 1 of `k` passes) and `pass^k` (all `k` runs pass, default `k = 3`).

**Core implementation hint**
`src/avvs/evaluators/calibration.py`, `tests/test_calibration_consistency.py`.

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

Story source: `.context/PBI/epics/EPIC-AVVS-5-core-eval-harness/stories/STORY-AVVS-9-judge-calibration-consistency/story.md`

## Test Case Traceability

Acceptance test plan: `.context/PBI/epics/EPIC-AVVS-5-core-eval-harness/stories/STORY-AVVS-9-judge-calibration-consistency/acceptance-test-plan.md`

Mapped test outlines:
- Should pass calibration without warning when judge agreement reaches or exceeds 85 percent
- Should emit drift warning and fail strict gate when judge agreement drops below 85 percent
- Should compute divergent pass@k and pass^k scores across flaky multi-run trials

## Implementation Verification
- Targeted pytest suite passes.
- Negative and boundary fixtures produce exact errors/buckets.
- External provider calls are mocked or skipped in PR/unit execution.
- JSON artifacts validate against Pydantic/OpenAPI contracts.
- CLI/GitHub output is written before a non-zero exit.
- Gitleaks reports no credential or secret exposure.
