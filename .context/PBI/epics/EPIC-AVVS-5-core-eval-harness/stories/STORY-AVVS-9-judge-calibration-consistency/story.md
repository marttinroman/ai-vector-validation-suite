# Validate LLM judge calibration agreement and pass@k / pass^k stability

**Tracker Key:** AVVS-9 ([GitHub Issue #9](https://github.com/marttinroman/ai-vector-validation-suite/issues/9))
**Epic:** EPIC-AVVS-5-core-eval-harness (Core Offline LLM & RAG Evaluation Harness — [#5](https://github.com/marttinroman/ai-vector-validation-suite/issues/5))
**Related FR:** `FR-004`
**Priority:** Medium
**Story Points:** 5
**Status:** To Do
**Assignee:** null

---

## User Story

**As a** Senior Agentic SDET (Mateo Silva)
**I want to** a human-labeled golden calibration runner reporting judge agreement (`>= 85%`) alongside `pass@k` and `pass^k` multi-run consistency metrics
**So that** automated judge scores remain trustworthy and flaky non-deterministic regressions are exposed

---

## Scope

### In Scope

- Human-labeled golden calibration fixture (`datasets/calibration_v1.json`) with binary/ordinal ground-truth labels.
- Agreement calculator computing exact match / Cohen-style agreement rate and confusion summary against `judge_agreement_min = 0.85`.
- Multi-run consistency calculator computing both `pass@k` (at least 1 of `k` passes) and `pass^k` (all `k` runs pass, default `k = 3`).

### Out of Scope

- Web UI for human crowd-labeling (dataset is version-controlled JSON/YAML).

---

## Acceptance Criteria (Gherkin format)

### Scenario 1: Calibrated judge meets >= 85% human agreement floor

- **Given:** a 25-case human-labeled calibration dataset where the configured judge agrees on 23 cases (`92%`)
- **When:** the calibration benchmark executes
- **Then:** `agreement_rate` is `0.92`, no drift warning is emitted, and the calibration check passes

### Scenario 2: Judge drift below 85% emits trust warning and blocks strict gate

- **Given:** a judge configuration that agrees with human labels on only 18 of 25 calibration cases (`72%`)
- **When:** the calibration benchmark evaluates `agreement_rate < 0.85`
- **Then:** the report emits an explicit judge-drift warning with confusion counts and fails strict calibration mode

### Scenario 3: Flaky response diverges between pass@k and pass^k

- **Given:** a non-deterministic case executed `k = 3` times that passes twice and fails once
- **When:** consistency metrics are computed
- **Then:** `pass@3` equals `1.0` while `pass^3` equals `0.0`, exposing instability for nightly review

---

## Business Rules

- `k` must be an integer `>= 1` (default `3` via `AVVSSettings.consistency_k`).
- Any `agreement_rate < 0.85` must surface an explicit warning in the calibration output and scorecard.

---

## Workflow

1. Load `calibration_v1.json` and run judge evaluator across labeled items.
2. Compute agreement rate + confusion matrix (`TP`, `TN`, `FP`, `FN`).
3. For consistency runs, execute target pipeline `k` times per case and compute `pass@k` and `pass^k`.

---

## Mockups / Artifacts

- CLI terminal output + structured JSON/Markdown/HTML artifacts (`scorecard.md`, `scorecard.html`, `scorecard.json`, `triage-summary.md`) aligned with `.context/SRS/api-contracts.yaml`.

---

## Technical Notes

### Reporting / CLI Surface

N/A

### Core Harness / Backend

`src/avvs/evaluators/calibration.py`, `tests/test_calibration_consistency.py`.

### Datasets / Vector & Storage

`datasets/calibration_v1.json` stored in Git.

---

## Dependencies

### Blocked By

- **AVVS-6** ([#6](https://github.com/marttinroman/ai-vector-validation-suite/issues/6) — Run pytest-native semantic and RAG faithfulness evaluations)

### Blocks

- **AVVS-24** ([#24](https://github.com/marttinroman/ai-vector-validation-suite/issues/24) — Wire scheduled Nightly / Pre-Release Sweep for pass^k and adversarial suites)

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

See: `.context/PBI/epics/EPIC-AVVS-5-core-eval-harness/stories/STORY-AVVS-9-judge-calibration-consistency/acceptance-test-plan.md` (created in Fase 5)

**Test Cases Expected:** Detailed test cases covering happy path, validation/error handling, boundary/edge cases, and secret/security hygiene.

---

## Related Documentation

- **Epic:** `.context/PBI/epics/EPIC-AVVS-5-core-eval-harness/epic.md`
- **PRD:** `.context/PRD/user-journeys.md`, `.context/PRD/mvp-scope.md`
- **SRS:** `.context/SRS/functional-specs.md` (`FR-004`)
- **API Contracts:** `.context/SRS/api-contracts.yaml`
