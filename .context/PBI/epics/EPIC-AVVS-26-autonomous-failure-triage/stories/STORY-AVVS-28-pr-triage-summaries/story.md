# Emit structured root-cause triage Markdown summaries for PR comments and Step Summaries

**Tracker Key:** AVVS-28 ([GitHub Issue #28](https://github.com/marttinroman/ai-vector-validation-suite/issues/28))
**Epic:** EPIC-AVVS-26-autonomous-failure-triage (Autonomous Failure Triage & MCP Integration — [#26](https://github.com/marttinroman/ai-vector-validation-suite/issues/26))
**Related FR:** `FR-018`
**Priority:** Medium
**Story Points:** 3
**Status:** To Do
**Assignee:** null

---

## User Story

**As a** Senior Agentic SDET (Mateo Silva)
**I want to** structured root-cause Markdown summaries generated from `TriageCluster` results for GitHub Step Summaries and optional PR comments
**So that** reviewers can remediate regressions directly from the PR page without digging through raw pytest logs

---

## Scope

### In Scope

- Markdown renderer (`triage-summary.md`) presenting each `TriageCluster` with bucket badge, regressed case IDs, metric delta vs. baseline, and concrete remediation playbook hint.
- Explicit visual separation between infrastructure timeouts (`tool_timeout`) and functional/security regressions.
- Optional CLI flag to append to `$GITHUB_STEP_SUMMARY` or post/update a PR comment via `gh pr comment` when authorized.

### Out of Scope

- Auto-creating external Jira/ServiceNow tickets.

---

## Acceptance Criteria (Gherkin format)

### Scenario 1: Failing clusters render actionable Markdown remediation summary

- **Given:** two `TriageCluster` records (`retrieval_miss` on 3 cases and `tool_timeout` on 1 case)
- **When:** the triage Markdown formatter executes
- **Then:** `triage-summary.md` separates functional regressions from infrastructure timeouts, lists affected `case_ids`, and includes remediation guidance per bucket

### Scenario 2: Missing GitHub PR comment token falls back cleanly to local artifact and Step Summary

- **Given:** a CI or local run where PR write permissions are unavailable
- **When:** triage summary emission runs
- **Then:** `triage-summary.md` is written to disk (and `$GITHUB_STEP_SUMMARY` if set) with exit code `0` and a gentle info notice

### Scenario 3: Clean run emits concise zero-regression banner

- **Given:** an `EvalRun` with zero `TriageCluster` items
- **When:** the triage summary formatter runs
- **Then:** `triage-summary.md` outputs a single-line `No regressions detected against baseline` confirmation

---

## Business Rules

- Infrastructure timeouts must be visually isolated from functional and security regressions.
- Formatter output must remain valid GitHub Flavored Markdown under `64 KB` Step Summary limits.

---

## Workflow

1. Read `TriageCluster` list from `FR-017`.
2. Render GFM summary with remediation hints per bucket.
3. Write `triage-summary.md`, append to `$GITHUB_STEP_SUMMARY` if present, and optionally post PR comment.

---

## Mockups / Artifacts

- CLI terminal output + structured JSON/Markdown/HTML artifacts (`scorecard.md`, `scorecard.html`, `scorecard.json`, `triage-summary.md`) aligned with `.context/SRS/api-contracts.yaml`.

---

## Technical Notes

### Reporting / CLI Surface

GitHub Step Summary & PR Comment Markdown (`triage-summary.md`).

### Core Harness / Backend

`src/avvs/reporting/triage.py`, `tests/test_triage_summary.py`.

### Datasets / Vector & Storage

`artifacts/triage-summary.md`.

---

## Dependencies

### Blocked By

- **AVVS-17** ([#17](https://github.com/marttinroman/ai-vector-validation-suite/issues/17) — Generate Markdown, HTML, and JSON stakeholder scorecards per evaluation run), **AVVS-27** ([#27](https://github.com/marttinroman/ai-vector-validation-suite/issues/27) — Cluster failing evaluation cases against Last Known Good Build into root-cause buckets)

### Blocks

- None

### Related Stories

- **AVVS-23** ([#23](https://github.com/marttinroman/ai-vector-validation-suite/issues/23) — Wire fast PR Merge Gate (< 5 min) with 30-50 golden cases and Step Summary scorecard)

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

See: `.context/PBI/epics/EPIC-AVVS-26-autonomous-failure-triage/stories/STORY-AVVS-28-pr-triage-summaries/acceptance-test-plan.md` (created in Fase 5)

**Test Cases Expected:** Detailed test cases covering happy path, validation/error handling, boundary/edge cases, and secret/security hygiene.

---

## Related Documentation

- **Epic:** `.context/PBI/epics/EPIC-AVVS-26-autonomous-failure-triage/epic.md`
- **PRD:** `.context/PRD/user-journeys.md`, `.context/PRD/mvp-scope.md`
- **SRS:** `.context/SRS/functional-specs.md` (`FR-018`)
- **API Contracts:** `.context/SRS/api-contracts.yaml`
