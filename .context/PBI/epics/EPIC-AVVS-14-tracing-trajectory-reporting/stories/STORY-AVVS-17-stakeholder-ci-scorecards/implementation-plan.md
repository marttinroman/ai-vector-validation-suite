# Implementation Plan: AVVS-17 - Generate Markdown, HTML, and JSON stakeholder scorecards per evaluation run

## Overview

Implement **generate markdown, html, and json stakeholder scorecards per evaluation run** as a contract-first, testable capability aligned with `FR-010`.

**Acceptance Criteria**
- **Scenario 1:** Given a completed `EvalRun` containing deterministic, IR, semantic, and trajectory `CaseResult`s; When the scorecard generator runs; Then `scorecard.json`, `scorecard.md`, and `scorecard.html` are written with identical KPI values and explicit pass/fail gate badges
- **Scenario 2:** Given a `pr_gate` run where adversarial red-team delta tests were not executed (`asr_delta = None`); When Markdown and HTML scorecards are rendered; Then the Guardrail ASR Delta column renders `N/A (PR Gate)` rather than crashing or dropping the KPI row
- **Scenario 3:** Given an `EvalRun` with zero `CaseResult` entries; When scorecard aggregation is invoked; Then it raises a clear validation error refusing to report a false `100%` pass rate on zero executed tests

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
- Aggregator computing `Scorecard` KPIs (`grounded_pass_rate`, `hallucination_rate`, `trajectory_accuracy`, `p95_latency_ms`, `cost_per_task_usd`, `asr_delta`) from `EvalRun`.
- Renderers outputting `scorecard.json`, `scorecard.md` (GitHub Step Summary compatible), and standalone semantic `scorecard.html`.
- Accessibility compliance on `scorecard.html` (WCAG AA contrast `>= 4.5:1`, explicit `PASS`/`FAIL`/`N/A` text labels, keyboard-focusable tables).

**Core implementation hint**
`src/avvs/reporting/scorecard.py`, `tests/test_scorecard_reporting.py`.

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

Story source: `.context/PBI/epics/EPIC-AVVS-14-tracing-trajectory-reporting/stories/STORY-AVVS-17-stakeholder-ci-scorecards/story.md`

## Test Case Traceability

Acceptance test plan: `.context/PBI/epics/EPIC-AVVS-14-tracing-trajectory-reporting/stories/STORY-AVVS-17-stakeholder-ci-scorecards/acceptance-test-plan.md`

Mapped test outlines:
- Should emit synchronized JSON, Markdown, and accessible HTML scorecards for a completed EvalRun
- Should reject empty EvalRun results rather than reporting a false 100 percent pass rate
- Should HTML-escape adversarial script payloads inside scorecard.html

## Implementation Verification
- Targeted pytest suite passes.
- Negative and boundary fixtures produce exact errors/buckets.
- External provider calls are mocked or skipped in PR/unit execution.
- JSON artifacts validate against Pydantic/OpenAPI contracts.
- CLI/GitHub output is written before a non-zero exit.
- Gitleaks reports no credential or secret exposure.
