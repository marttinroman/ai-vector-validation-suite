# Generate Markdown, HTML, and JSON stakeholder scorecards per evaluation run

**Tracker Key:** AVVS-17 ([GitHub Issue #17](https://github.com/marttinroman/ai-vector-validation-suite/issues/17))
**Epic:** EPIC-AVVS-14-tracing-trajectory-reporting (Tracing, Trajectory Grading & Stakeholder Reporting — [#14](https://github.com/marttinroman/ai-vector-validation-suite/issues/14))
**Related FR:** `FR-010`
**Priority:** High
**Story Points:** 3
**Status:** To Do
**Assignee:** null

---

## User Story

**As a** Director of Engineering (Elena Vance)
**I want to** every evaluation run to generate structured Markdown, HTML, and JSON stakeholder scorecards reporting grounded pass rate, hallucination rate, trajectory accuracy, p95 latency, cost per task, and guardrail ASR delta
**So that** release readiness is auditable on one page without reading raw CI logs

---

## Scope

### In Scope

- Aggregator computing `Scorecard` KPIs (`grounded_pass_rate`, `hallucination_rate`, `trajectory_accuracy`, `p95_latency_ms`, `cost_per_task_usd`, `asr_delta`) from `EvalRun`.
- Renderers outputting `scorecard.json`, `scorecard.md` (GitHub Step Summary compatible), and standalone semantic `scorecard.html`.
- Accessibility compliance on `scorecard.html` (WCAG AA contrast `>= 4.5:1`, explicit `PASS`/`FAIL`/`N/A` text labels, keyboard-focusable tables).

### Out of Scope

- Multi-user database-backed web analytics portal.

---

## Acceptance Criteria (Gherkin format)

### Scenario 1: Full evaluation run produces synchronized JSON, Markdown, and HTML scorecards

- **Given:** a completed `EvalRun` containing deterministic, IR, semantic, and trajectory `CaseResult`s
- **When:** the scorecard generator runs
- **Then:** `scorecard.json`, `scorecard.md`, and `scorecard.html` are written with identical KPI values and explicit pass/fail gate badges

### Scenario 2: Skipped nightly security tier renders explicit N/A instead of omitting fields

- **Given:** a `pr_gate` run where adversarial red-team delta tests were not executed (`asr_delta = None`)
- **When:** Markdown and HTML scorecards are rendered
- **Then:** the Guardrail ASR Delta column renders `N/A (PR Gate)` rather than crashing or dropping the KPI row

### Scenario 3: Empty results list fails scorecard generation with clear diagnostic

- **Given:** an `EvalRun` with zero `CaseResult` entries
- **When:** scorecard aggregation is invoked
- **Then:** it raises a clear validation error refusing to report a false `100%` pass rate on zero executed tests

---

## Business Rules

- Zero-test runs must never report a passing scorecard.
- HTML reports must never rely on color alone to convey pass/fail status.

---

## Workflow

1. Collect `EvalRun` results, latencies, token costs, and optional red-team deltas.
2. Compute p95 latency and aggregate pass/hallucination rates.
3. Write `scorecard.json`, `scorecard.md`, and `scorecard.html` to output directory.

---

## Mockups / Artifacts

- CLI terminal output + structured JSON/Markdown/HTML artifacts (`scorecard.md`, `scorecard.html`, `scorecard.json`, `triage-summary.md`) aligned with `.context/SRS/api-contracts.yaml`.

---

## Technical Notes

### Reporting / CLI Surface

Standalone semantic HTML5/CSS scorecard (`scorecard.html`) + GFM (`scorecard.md`).

### Core Harness / Backend

`src/avvs/reporting/scorecard.py`, `tests/test_scorecard_reporting.py`.

### Datasets / Vector & Storage

`Scorecard` & `EvalRun` models in `src/avvs/schemas.py`.

---

## Dependencies

### Blocked By

- **AVVS-6** ([#6](https://github.com/marttinroman/ai-vector-validation-suite/issues/6) — Run pytest-native semantic and RAG faithfulness evaluations), **AVVS-16** ([#16](https://github.com/marttinroman/ai-vector-validation-suite/issues/16) — Grade multi-step agent tool-call trajectories for accuracy, schemas, and loops)

### Blocks

- **AVVS-23** ([#23](https://github.com/marttinroman/ai-vector-validation-suite/issues/23) — Wire fast PR Merge Gate (< 5 min) with 30-50 golden cases and Step Summary scorecard), **AVVS-28** ([#28](https://github.com/marttinroman/ai-vector-validation-suite/issues/28) — Emit structured root-cause triage Markdown summaries for PR comments and Step Summaries)

### Related Stories

- **AVVS-21** ([#21](https://github.com/marttinroman/ai-vector-validation-suite/issues/21) — Measure NeMo Guardrails Attack Success Rate (ASR) reduction vs. latency delta)

---

## Definition of Done

- [ ] Implementation complete and aligned with Pydantic v2 / TypeScript strict contracts
- [ ] Unit tests passing with `> 80%` coverage on deterministic logic
- [ ] Integration / golden fixture benchmark passing via `pytest` / Promptfoo
- [ ] Zero leaked secrets verified by Gitleaks (`.gitleaks.toml`)
- [ ] Pull Request reviewed and CI `pr-merge-gate` green
- [ ] Documentation and GitHub Project #3 status updated
- [ ] All Gherkin acceptance criteria scenarios verified

---

## Testing Strategy

See: `.context/PBI/epics/EPIC-AVVS-14-tracing-trajectory-reporting/stories/STORY-AVVS-17-stakeholder-ci-scorecards/acceptance-test-plan.md` (created in Fase 5)

**Test Cases Expected:** Detailed test cases covering happy path, validation/error handling, boundary/edge cases, and secret/security hygiene.

---

## Related Documentation

- **Epic:** `.context/PBI/epics/EPIC-AVVS-14-tracing-trajectory-reporting/epic.md`
- **PRD:** `.context/PRD/user-journeys.md`, `.context/PRD/mvp-scope.md`
- **SRS:** `.context/SRS/functional-specs.md` (`FR-010`)
- **API Contracts:** `.context/SRS/api-contracts.yaml`
