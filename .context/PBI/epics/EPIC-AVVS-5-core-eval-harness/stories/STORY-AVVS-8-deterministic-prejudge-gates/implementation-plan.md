# Implementation Plan: AVVS-8 - Enforce deterministic pre-judge schema, citation, and budget gates

## Overview

Implement **enforce deterministic pre-judge schema, citation, and budget gates** as a contract-first, testable capability aligned with `FR-003`.

**Acceptance Criteria**
- **Scenario 1:** Given an LLM output conforming to the Pydantic schema, citing only retrieved `chunk_id`s, matching zero forbidden regexes, and within token/latency budgets; When the Stage-1 deterministic gate executes; Then Stage 1 passes in `< 2s` for a 50-case batch with `judge_skipped = False`
- **Scenario 2:** Given an LLM response citing `chunk_999` which is absent from the retrieved `context_chunks` and `fail_fast_on_deterministic = True`; When the Stage-1 deterministic gate evaluates citation integrity; Then the case fails immediately with `judge_skipped = True`, `failure_bucket = "schema_violation"`, and zero LLM-as-a-Judge calls are made for that case
- **Scenario 3:** Given a case configured with `max_latency_ms = 2000` whose recorded response latency is `2001` ms; When budget assertions execute; Then the budget metric records `passed = False` with exact actual (`2001`) vs threshold (`2000`) values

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
- Stage-1 deterministic validator checking output JSON/object schemas (Pydantic v2), allowed retrieved chunk IDs/URLs, forbidden policy regex patterns, `max_tokens`, and `max_latency_ms`.
- Short-circuit flag (`judge_skipped = True`, `failure_bucket = "schema_violation"`) when `fail_fast_on_deterministic` is enabled.
- Unit tests achieving `> 80%` coverage on all deterministic validators.

**Core implementation hint**
Python 3.11+, `src/avvs/evaluators/deterministic.py`, Pydantic v2 validators, `tests/test_deterministic_gates.py`.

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

Story source: `.context/PBI/epics/EPIC-AVVS-5-core-eval-harness/stories/STORY-AVVS-8-deterministic-prejudge-gates/story.md`

## Test Case Traceability

Acceptance test plan: `.context/PBI/epics/EPIC-AVVS-5-core-eval-harness/stories/STORY-AVVS-8-deterministic-prejudge-gates/acceptance-test-plan.md`

Mapped test outlines:
- Should pass 50 valid cases in under 2 seconds with judge_skipped set to False
- Should short-circuit paid judge invocation when response cites unretrieved chunk ID
- Should enforce inclusive ceiling at exact token and latency budget boundaries

## Implementation Verification
- Targeted pytest suite passes.
- Negative and boundary fixtures produce exact errors/buckets.
- External provider calls are mocked or skipped in PR/unit execution.
- JSON artifacts validate against Pydantic/OpenAPI contracts.
- CLI/GitHub output is written before a non-zero exit.
- Gitleaks reports no credential or secret exposure.
