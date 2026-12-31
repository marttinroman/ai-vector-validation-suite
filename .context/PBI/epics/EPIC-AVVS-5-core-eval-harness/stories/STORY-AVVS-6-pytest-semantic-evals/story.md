# Run pytest-native semantic and RAG faithfulness evaluations

**Tracker Key:** AVVS-6 ([GitHub Issue #6](https://github.com/marttinroman/ai-vector-validation-suite/issues/6))
**Epic:** EPIC-AVVS-5-core-eval-harness (Core Offline LLM & RAG Evaluation Harness — [#5](https://github.com/marttinroman/ai-vector-validation-suite/issues/5))
**Related FR:** `FR-001`
**Priority:** High
**Story Points:** 5
**Status:** To Do
**Assignee:** null

---

## User Story

**As a** Senior Agentic SDET (Mateo Silva)
**I want to** run `pytest`-native semantic evaluations (DeepEval + RAGAS) enforcing configurable default thresholds (`similarity >= 0.85`, `faithfulness >= 0.90`, `relevance >= 0.88`, `0 hallucinations`)
**So that** regressed LLM/RAG outputs fail CI automatically with exact claim and chunk diagnostics

---

## Scope

### In Scope

- Loader for `GoldenDataset` JSON/YAML files containing `query`, `context_chunks`, `expected_answer`, and `actual_answer`.
- Evaluator wrapper integrating cosine semantic similarity, RAGAS grounding metrics (`Faithfulness`, `Answer Relevancy`, `Context Precision`, `Context Recall`), and binary hallucination checks.
- `pytest` markers (`@pytest.mark.pr_gate`) and structured `CaseResult` / `MetricScore` JSON output.

### Out of Scope

- Promptfoo YAML matrix execution (covered in US 1.2).
- Multi-turn adversarial red-teaming (covered in Epic 4).

---

## Acceptance Criteria (Gherkin format)

### Scenario 1: Grounded RAG response passes all semantic thresholds

- **Given:** a `GoldenCase` with non-empty `query`, verified `context_chunks`, and default `QualityThresholds` (`0.85 / 0.90 / 0.88 / 0`)
- **When:** the `pytest` semantic evaluation runner executes against a grounded response
- **Then:** all `MetricScore` entries record `passed = true`, `CaseResult.passed` is `true`, and `pytest` exits with code `0`

### Scenario 2: Ungrounded claim triggers faithfulness failure and blocks CI

- **Given:** a response containing an invented factual claim unsupported by `context_chunks`
- **When:** the RAG faithfulness and hallucination evaluators score the case
- **Then:** `source_faithfulness` scores `< 0.90` (or `hallucination_count > 0`), `CaseResult.failure_bucket` is set to `prompt_drift`, and `pytest` exits with non-zero status

### Scenario 3: Invalid threshold or empty context fails input validation fast

- **Given:** a dataset entry with empty `context_chunks` or a threshold outside `[0.0, 1.0]`
- **When:** the dataset and settings are loaded at test startup
- **Then:** Pydantic v2 raises a descriptive validation error before any embedding or judge API request is sent

---

## Business Rules

- Default blocking thresholds must match `QualityThresholds` in `src/avvs/config.py` (`0.85`, `0.90`, `0.88`, `0`).
- Every failing `CaseResult` must identify the specific metric name, actual score, threshold, and offending case ID.

---

## Workflow

1. Engineer or CI runs `pytest -m pr_gate`.
2. Runner validates `GoldenDataset` and `AVVSSettings` via Pydantic v2.
3. Semantic & grounding evaluators score each case and emit `CaseResult` JSON artifacts.
4. `pytest` asserts aggregate/case pass status and returns POSIX exit code `0` or `1`.

---

## Mockups / Artifacts

- CLI terminal output + structured JSON/Markdown/HTML artifacts (`scorecard.md`, `scorecard.html`, `scorecard.json`, `triage-summary.md`) aligned with `.context/SRS/api-contracts.yaml`.

---

## Technical Notes

### Reporting / CLI Surface

N/A (CLI terminal output + JSON report payload consumed by Epic 3 scorecard generator).

### Core Harness / Backend

Python 3.11+, `src/avvs/evaluators/semantic.py`, `tests/test_rag_faithfulness.py`, DeepEval & RAGAS adapters with deterministic offline mock judge support for unit tests.

### Datasets / Vector & Storage

Versioned `datasets/golden_rag_v1.json` validated via `GoldenDataset` schema.

---

## Dependencies

### Blocked By

- **AVVS-8** ([#8](https://github.com/marttinroman/ai-vector-validation-suite/issues/8) — Enforce deterministic pre-judge schema, citation, and budget gates)

### Blocks

- **AVVS-9** ([#9](https://github.com/marttinroman/ai-vector-validation-suite/issues/9) — Validate LLM judge calibration agreement and pass@k / pass^k stability), **AVVS-17** ([#17](https://github.com/marttinroman/ai-vector-validation-suite/issues/17) — Generate Markdown, HTML, and JSON stakeholder scorecards per evaluation run), **AVVS-23** ([#23](https://github.com/marttinroman/ai-vector-validation-suite/issues/23) — Wire fast PR Merge Gate (< 5 min) with 30-50 golden cases and Step Summary scorecard)

### Related Stories

- **AVVS-7** ([#7](https://github.com/marttinroman/ai-vector-validation-suite/issues/7) — Execute declarative Promptfoo YAML prompt and model matrices)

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

See: `.context/PBI/epics/EPIC-AVVS-5-core-eval-harness/stories/STORY-AVVS-6-pytest-semantic-evals/acceptance-test-plan.md` (created in Fase 5)

**Test Cases Expected:** Detailed test cases covering happy path, validation/error handling, boundary/edge cases, and secret/security hygiene.

---

## Related Documentation

- **Epic:** `.context/PBI/epics/EPIC-AVVS-5-core-eval-harness/epic.md`
- **PRD:** `.context/PRD/user-journeys.md`, `.context/PRD/mvp-scope.md`
- **SRS:** `.context/SRS/functional-specs.md` (`FR-001`)
- **API Contracts:** `.context/SRS/api-contracts.yaml`
