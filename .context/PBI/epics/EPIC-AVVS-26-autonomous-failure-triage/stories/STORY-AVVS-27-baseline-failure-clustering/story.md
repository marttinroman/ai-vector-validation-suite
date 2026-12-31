# Cluster failing evaluation cases against Last Known Good Build into root-cause buckets

**Tracker Key:** AVVS-27 ([GitHub Issue #27](https://github.com/marttinroman/ai-vector-validation-suite/issues/27))
**Epic:** EPIC-AVVS-26-autonomous-failure-triage (Autonomous Failure Triage & MCP Integration — [#26](https://github.com/marttinroman/ai-vector-validation-suite/issues/26))
**Related FR:** `FR-017`
**Priority:** Medium
**Story Points:** 5
**Status:** To Do
**Assignee:** null

---

## User Story

**As a** Senior Agentic SDET (Mateo Silva)
**I want to** an automated triage engine correlating failing `EvalRun` results against the Last Known Good Build baseline and grouping regressions into canonical `FailureBucket` clusters
**So that** engineers immediately see whether a broken build came from a retrieval miss, prompt drift, schema error, security bypass, or tool timeout

---

## Scope

### In Scope

- Baseline comparator identifying newly regressed `case_id`s vs. persistent failures and recovered cases.
- Deterministic clustering into `retrieval_miss`, `prompt_drift`, `schema_violation`, `security_bypass`, and `tool_timeout` producing `TriageCluster` objects.
- Graceful fallback when no prior baseline artifact exists or optional MCP servers are unconfigured.

### Out of Scope

- Formatting PR Markdown comments (covered in US 6.2).

---

## Acceptance Criteria (Gherkin format)

### Scenario 1: Mixed failing run is partitioned accurately against Last Known Good Build

- **Given:** a Last Known Good Build where all 40 cases passed and a current `EvalRun` with 3 `retrieval_miss`, 2 `prompt_drift`, and 1 `tool_timeout`
- **When:** the baseline clustering engine runs
- **Then:** it produces 3 `TriageCluster` entries with exact `case_count` (`3`, `2`, `1`), affected `case_ids`, and metric deltas vs. baseline

### Scenario 2: First run without baseline artifact degrades gracefully

- **Given:** a failing `EvalRun` when no prior Last Known Good Build JSON exists yet
- **When:** triage clustering is invoked with `baseline_run = None`
- **Then:** it clusters all current failing cases standalone without crashing and marks baseline comparison as `initial_run`

### Scenario 3: All-passing run produces empty triage clusters cleanly

- **Given:** an `EvalRun` where `100%` of cases passed
- **When:** triage clustering executes
- **Then:** `triage_clusters` is an empty list `[]` with zero false-positive alerts

---

## Business Rules

- `tool_timeout` failures must never be merged into `prompt_drift` or `security_bypass` clusters.
- Absence of optional external MCP credentials must never raise an unhandled exception.

---

## Workflow

1. Load current `EvalRun` JSON and optional baseline `EvalRun` JSON.
2. Compute per-case regressions and group failing `CaseResult`s by `failure_bucket`.
3. Populate `EvalRun.triage_clusters` and persist `triage.json`.

---

## Mockups / Artifacts

- CLI terminal output + structured JSON/Markdown/HTML artifacts (`scorecard.md`, `scorecard.html`, `scorecard.json`, `triage-summary.md`) aligned with `.context/SRS/api-contracts.yaml`.

---

## Technical Notes

### Reporting / CLI Surface

N/A

### Core Harness / Backend

`src/avvs/reporting/triage.py`, `tests/test_failure_triage.py`.

### Datasets / Vector & Storage

`TriageCluster` and `EvalRun` in `src/avvs/schemas.py`.

---

## Dependencies

### Blocked By

- **AVVS-11** ([#11](https://github.com/marttinroman/ai-vector-validation-suite/issues/11) — Compute deterministic offline IR metrics (Recall@K, Precision@K, MRR, NDCG@K)), **AVVS-23** ([#23](https://github.com/marttinroman/ai-vector-validation-suite/issues/23) — Wire fast PR Merge Gate (< 5 min) with 30-50 golden cases and Step Summary scorecard)

### Blocks

- **AVVS-28** ([#28](https://github.com/marttinroman/ai-vector-validation-suite/issues/28) — Emit structured root-cause triage Markdown summaries for PR comments and Step Summaries)

### Related Stories

- **AVVS-17** ([#17](https://github.com/marttinroman/ai-vector-validation-suite/issues/17) — Generate Markdown, HTML, and JSON stakeholder scorecards per evaluation run)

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

See: `.context/PBI/epics/EPIC-AVVS-26-autonomous-failure-triage/stories/STORY-AVVS-27-baseline-failure-clustering/acceptance-test-plan.md` (created in Fase 5)

**Test Cases Expected:** Detailed test cases covering happy path, validation/error handling, boundary/edge cases, and secret/security hygiene.

---

## Related Documentation

- **Epic:** `.context/PBI/epics/EPIC-AVVS-26-autonomous-failure-triage/epic.md`
- **PRD:** `.context/PRD/user-journeys.md`, `.context/PRD/mvp-scope.md`
- **SRS:** `.context/SRS/functional-specs.md` (`FR-017`)
- **API Contracts:** `.context/SRS/api-contracts.yaml`
