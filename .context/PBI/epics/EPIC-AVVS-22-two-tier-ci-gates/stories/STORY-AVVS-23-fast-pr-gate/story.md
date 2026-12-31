# Wire fast PR Merge Gate (< 5 min) with 30-50 golden cases and Step Summary scorecard

**Tracker Key:** AVVS-23 ([GitHub Issue #23](https://github.com/marttinroman/ai-vector-validation-suite/issues/23))
**Epic:** EPIC-AVVS-22-two-tier-ci-gates (Two-Tier CI/CD Quality Gates & Repo Hygiene — [#22](https://github.com/marttinroman/ai-vector-validation-suite/issues/22))
**Related FR:** `FR-014`
**Priority:** High
**Story Points:** 3
**Status:** To Do
**Assignee:** null

---

## User Story

**As a** Senior Agentic SDET (Mateo Silva)
**I want to** a fast PR Merge Gate workflow in GitHub Actions executing deterministic schema/IR checks plus a 30–50 case golden regression set in `< 5 minutes` with automatic Step Summary scorecards
**So that** every Pull Request receives fast, cost-controlled regression blocking and human-readable KPIs

---

## Scope

### In Scope

- Curated 30–50 case golden PR dataset (`datasets/golden_pr_gate_v1.json`).
- Update `pr-merge-gate` job in `.github/workflows/eval.yml` to run Stage-1 deterministic + IR + golden semantic suite, upload `artifacts/scorecard.*`, and publish `scorecard.md` to `$GITHUB_STEP_SUMMARY`.
- Fail-fast short-circuit mode skipping judge calls on deterministic gate failure.

### Out of Scope

- Heavy multi-turn adaptive PyRIT red-team attacks (kept in Nightly Sweep US 5.2).

---

## Acceptance Criteria (Gherkin format)

### Scenario 1: Clean PR passes 30-50 golden cases under 5 minutes and posts Step Summary

- **Given:** a Pull Request targeting `main` with passing deterministic, IR, and 30–50 golden cases
- **When:** the `pr-merge-gate` GitHub Actions job executes
- **Then:** the job succeeds in `< 5 minutes`, uploads `scorecard.{json,md,html}` artifacts, and renders the Markdown scorecard in `$GITHUB_STEP_SUMMARY`

### Scenario 2: Deterministic IR regression fails PR fast without judge spend

- **Given:** a Pull Request that breaks chunk retrieval below `Recall@5` threshold with `AVVS_FAIL_FAST_ON_DETERMINISTIC=true`
- **When:** `pr-merge-gate` runs Stage 1
- **Then:** the job exits `1` in `< 1 minute`, skips Stage-2 judge invocations, and publishes the failing retrieval scorecard

### Scenario 3: Golden dataset exceeding PR cap is flagged or bounded

- **Given:** `AVVS_PR_GOLDEN_MAX_CASES=50` and a PR dataset accidentally containing 250 cases
- **When:** the PR gate loader validates dataset size
- **Then:** it enforces or warns on the `pr_golden_max_cases` budget so PR runtime and cost cannot silently explode

---

## Business Rules

- End-to-end `pr-merge-gate` execution must complete in `< 5 minutes`.
- PR golden regression dataset must contain between `30` and `50` curated cases.

---

## Workflow

1. PR triggers `secret-scan` -> `pr-merge-gate`.
2. Execute Stage-1 deterministic + IR gates -> Stage-2 golden set.
3. Generate scorecard, write `$GITHUB_STEP_SUMMARY`, and upload CI artifacts.

---

## Mockups / Artifacts

- CLI terminal output + structured JSON/Markdown/HTML artifacts (`scorecard.md`, `scorecard.html`, `scorecard.json`, `triage-summary.md`) aligned with `.context/SRS/api-contracts.yaml`.

---

## Technical Notes

### Reporting / CLI Surface

GitHub Actions Step Summary Markdown + uploaded `scorecard.html` artifact.

### Core Harness / Backend

`.github/workflows/eval.yml`, `datasets/golden_pr_gate_v1.json`, CLI entrypoint `python -m avvs.cli run --tier pr_gate`.

### Datasets / Vector & Storage

`datasets/golden_pr_gate_v1.json` (30–50 cases).

---

## Dependencies

### Blocked By

- **AVVS-6** ([#6](https://github.com/marttinroman/ai-vector-validation-suite/issues/6) — Run pytest-native semantic and RAG faithfulness evaluations), **AVVS-7** ([#7](https://github.com/marttinroman/ai-vector-validation-suite/issues/7) — Execute declarative Promptfoo YAML prompt and model matrices), **AVVS-8** ([#8](https://github.com/marttinroman/ai-vector-validation-suite/issues/8) — Enforce deterministic pre-judge schema, citation, and budget gates), **AVVS-11** ([#11](https://github.com/marttinroman/ai-vector-validation-suite/issues/11) — Compute deterministic offline IR metrics (Recall@K, Precision@K, MRR, NDCG@K)), **AVVS-17** ([#17](https://github.com/marttinroman/ai-vector-validation-suite/issues/17) — Generate Markdown, HTML, and JSON stakeholder scorecards per evaluation run)

### Blocks

- **AVVS-27** ([#27](https://github.com/marttinroman/ai-vector-validation-suite/issues/27) — Cluster failing evaluation cases against Last Known Good Build into root-cause buckets)

### Related Stories

- **AVVS-24** ([#24](https://github.com/marttinroman/ai-vector-validation-suite/issues/24) — Wire scheduled Nightly / Pre-Release Sweep for pass^k and adversarial suites)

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

See: `.context/PBI/epics/EPIC-AVVS-22-two-tier-ci-gates/stories/STORY-AVVS-23-fast-pr-gate/acceptance-test-plan.md` (created in Fase 5)

**Test Cases Expected:** Detailed test cases covering happy path, validation/error handling, boundary/edge cases, and secret/security hygiene.

---

## Related Documentation

- **Epic:** `.context/PBI/epics/EPIC-AVVS-22-two-tier-ci-gates/epic.md`
- **PRD:** `.context/PRD/user-journeys.md`, `.context/PRD/mvp-scope.md`
- **SRS:** `.context/SRS/functional-specs.md` (`FR-014`)
- **API Contracts:** `.context/SRS/api-contracts.yaml`
