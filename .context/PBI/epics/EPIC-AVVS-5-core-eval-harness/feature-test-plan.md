# Feature Test Plan: EPIC-AVVS-5-core-eval-harness — Core Offline LLM & RAG Evaluation Harness

**Date:** 2026-12-30
**QA Lead:** AI-TestOps Shift-Left QA
**Epic Tracker Key:** AVVS-5 ([GitHub Issue #5](https://github.com/marttinroman/ai-vector-validation-suite/issues/5))
**Status:** Approved (Shift-Left Baseline)

---

## 1. Business Context Analysis

### Business Value & Key Value Propositions
- Replaces manual PR spot-checking with automated `pytest` (DeepEval + RAGAS) and declarative YAML (`Promptfoo`) semantic quality gates.
- Cuts paid LLM-as-a-Judge token spend by `>= 40%` by short-circuiting invalid outputs via deterministic Stage-1 pre-judge gates (`FR-003`).
- Anchors automated judge trust against a human-labeled calibration floor (`>= 85%` agreement) and multi-run `pass@k` / `pass^k` consistency (`FR-004`).

### Success Metrics (KPIs Impacted)
- PR Merge Gate runtime `< 5 minutes` (Hypothesis H1).
- LLM-as-a-Judge human agreement `>= 85%` on calibration fixture (Hypothesis H1).
- `>= 40%` reduction in PR judge token spend via deterministic Stage-1 short-circuiting (Hypothesis H2).

### User Impact (PRD Personas)
- **Mateo Silva (Senior Agentic SDET — Primary):** Owns `pytest` + Promptfoo quality gates, threshold enforcement (`0.85 / 0.90 / 0.88 / 0`), and calibration reporting.
- **Priya Nair (AI / Agent Engineer — Primary):** Relies on fast Stage-1 schema/citation/budget feedback before paying for LLM judge calls.

### Critical User Journeys Enabled
- **Journey 1 (Happy Path):** PR Merge Gate executing Stage-1 deterministic checks -> Stage-2 golden semantic regression set.
- **Journey 2 (Edge Case 1):** Invalid schema or ungrounded citation short-circuiting judge calls (`judge_skipped = true`).

---

## 2. Technical Architecture Analysis

### Architecture Components Involved
- **CLI / Reporting Surface:** `pytest` CLI terminal output, Promptfoo Markdown PR diff tables, JSON `CaseResult` / `CalibrationResponse` payloads.
- **Core Harness / Backend:** `src/avvs/config.py` (`QualityThresholds`), `src/avvs/schemas.py`, `src/avvs/evaluators/{deterministic,semantic,calibration}.py`, `promptfooconfig.yaml`.
- **Runner OpenAPI Contracts:** `POST /api/evaluations`, `GET /api/evaluations/{runId}`, `POST /api/calibration` (per `.context/SRS/api-contracts.yaml`).
- **Datasets & Storage:** Versioned Git JSON/YAML fixtures (`datasets/golden_rag_v1.json`, `datasets/calibration_v1.json`).
- **External / Optional Docker Services:** Embedding & LLM Judge APIs (mocked deterministically in offline unit/CI tests; live via env vars when configured).

### Critical Integration Points
**Internal Integration Points:**
- Stage-1 Deterministic Gate (`FR-003`) -> Stage-2 Semantic Judge Runner (`FR-001`) short-circuit handoff (`judge_skipped`).
- `AVVSSettings` / `QualityThresholds` (`src/avvs/config.py`) -> Evaluator threshold comparators.
- `CaseResult` outputs -> Epic 3 Scorecard Aggregator (`FR-010`).

**External Integration Points:**
- DeepEval / RAGAS Python runners <-> LLM Judge & Embedding provider endpoints.
- Promptfoo CLI <-> YAML provider adapters and baseline JSON artifacts.

**Critical Data Flow:**
```text
GoldenDataset (JSON/YAML) -> Pydantic v2 Loader -> Stage-1 Deterministic Gate (Schema/Citations/Regex/Budgets) -> [Pass] Stage-2 Semantic Runner (DeepEval/RAGAS/Promptfoo) -> CaseResult + Calibration Metrics
```

---

## 3. Risk Analysis

### Technical Risks
#### Technical Risk 1: Zero-norm embeddings or NaN judge scores causing unhandled math exceptions
- **Impact:** High | **Likelihood:** Medium | **Area Affected:** Core Python Evaluators (`FR-001`)
- **Mitigation Strategy:** Guard cosine similarity against zero-magnitude vectors (`norm == 0.0 -> score 0.0`) and treat `NaN` judge outputs as explicit evaluation errors rather than crashing `pytest`.
- **Test Coverage Required:** Boundary unit tests with empty strings, zero vectors, and malformed judge JSON responses.

#### Technical Risk 2: Floating-point precision boundary drift around thresholds (`0.8999999999` vs `0.90`)
- **Impact:** Medium | **Likelihood:** Medium | **Area Affected:** Threshold Comparator (`FR-001`, `FR-004`)
- **Mitigation Strategy:** Define explicit rounding/comparison semantics (strict `>=` on IEEE-754 float or 6-decimal rounding) and document in `QualityThresholds`.
- **Test Coverage Required:** Parametrized boundary tests at `threshold - 1e-6`, `threshold`, and `threshold + 1e-6`.

### Business Risks
#### Business Risk 1: Uncalibrated LLM judge rubber-stamps subtle hallucinations (False Green CI)
- **Impact on Business:** Erodes trust in AVVS quality gates and leaks hallucinated facts to production.
- **Impact on Users:** Mateo Silva (SDET) & Elena Vance (Engineering Director).
- **Likelihood:** Medium
- **Mitigation Strategy:** Seed known tricky hallucinations (entity swap, numeric fabrication) in `calibration_v1.json` and enforce `agreement_rate >= 0.85` warning/block.

#### Business Risk 2: Stage-1 short-circuit bug fails to skip Stage-2 judge on deterministic failure
- **Impact on Business:** Breaks Hypothesis H2 (`>= 40%` judge token cost savings) and inflates PR runtime.
- **Impact on Users:** Priya Nair & Engineering Budget.
- **Likelihood:** Low
- **Mitigation Strategy:** Spy/mock judge client in integration tests and assert `judge_client.call_count == 0` whenever Stage 1 fails.

### Integration Risks
#### Integration Risk 1: DeepEval / RAGAS <-> External Judge Provider HTTP API
- **What Could Go Wrong:** HTTP 429 rate-limit bursts or 503 timeouts misclassified as `prompt_drift` functional regressions.
- **Impact:** High
- **Mitigation:** Bounded exponential backoff (max 3 retries) + classify exhausted retries as `tool_timeout`, never `prompt_drift`.

---

## 4. Critical Analysis & Questions for PO / Dev

### Ambiguities Identified
**Ambiguity 1** (*Found in STORY-AVVS-6 (#6)*):
- **Question:** ForPO: When `semantic_similarity >= 0.85` passes but `source_faithfulness` is `0.89` (`< 0.90`), does a single metric breach fail the entire `CaseResult` (`AND` logic) or is a weighted composite ever allowed?
- **Impact if Unclarified:** Ambiguous `AND` vs weighted composite logic could allow ungrounded answers to pass.

**Ambiguity 2** (*Found in STORY-AVVS-8 (#8)*):
- **Question:** ForDev: How are citations extracted from free-text LLM answers (e.g., `[chunk_12]`, markdown links, or structured Pydantic `citations: list[str]` field) before validating against retrieved `chunk_id`s?
- **Impact if Unclarified:** Inconsistent citation syntax rules would trigger false-positive `schema_violation` blocks.

### Missing Information
**Missing 1:** Tie-breaking / binary mapping rule for ordinal human labels in `calibration_v1.json` (`FR-004`).
- **Needed For:** Computing deterministic `agreement_rate` (`>= 0.85`) between continuous judge scores (`0.0–1.0`) and human labels.
- **Recommended Default / Suggestion:** Binarize judge pass/fail using the active `QualityThresholds` before computing exact agreement % and Cohen's kappa.

### Suggested Improvements (Before Implementation)
**Improvement 1** (*Affects STORY-AVVS-6 (#6) & STORY-AVVS-8 (#8)*):
- **Current State:** Stage-1 deterministic checks and Stage-2 semantic checks are described in separate stories without an explicit orchestrator toggle.
- **Suggested Change:** Ensure the evaluation runner exposes `fail_fast_on_deterministic: bool = True` (`AVVSSettings`) and records `judge_skipped: true` on skipped cases.
- **Quality Benefit:** Makes cost-saving short-circuit behavior directly assertable in unit and CI tests.

---

## 5. Test Strategy & NFR Validation

### Test Scope
- **In Scope:** Deterministic unit tests (`> 80%` coverage), Pydantic v2 / OpenAPI 3.0.3 schema parity, offline fixture integration tests, CLI exit-code verification, and NFR latency/hygiene assertions.
- **Out of Scope (This Epic):**
  - Vector store recall/NDCG math (tested in `EPIC-AVVS-10`).
  - Multi-turn OWASP adversarial attacks (tested in `EPIC-AVVS-18`).

### Test Levels & Tooling
- **Unit Testing (`pytest`):** `> 80%` coverage on calculators, validators, redactors, and formatters using zero-network deterministic fixtures.
- **Integration Testing (`pytest` + CLI / Docker profiles):** Adapter contracts, multi-stage pipeline handoffs, and graceful offline degradation when optional Docker services (`pgvector`, `Phoenix`, `Langfuse`) are stopped.
- **Contract Testing (Pydantic v2 + OpenAPI 3.0.3):** Verify generated payloads conform to `src/avvs/schemas.py` and `.context/SRS/api-contracts.yaml`.
- **End-to-End CI Pipeline Testing (GitHub Actions):** Validate `pr-merge-gate` (`< 5 min`) and `nightly-sweep` behavior, exit codes, Gitleaks secret hygiene, and `$GITHUB_STEP_SUMMARY` artifact publishing.

### Entry & Exit Criteria
- **Entry Criteria:** Epic & child stories synced in GitHub Issues + `.context/PBI/`; Fase 3 `src/avvs/` contracts compiled; shift-left ambiguities reviewed.
- **Exit Criteria:** All child Story `acceptance-test-plan.md` suites passing; `> 80%` deterministic unit coverage; `0` Gitleaks findings; CI green on PR.

### Story-Level Test Estimates
- `AVVS-6` (#6 — pytest semantic evals): 7 test outlines + parametrized threshold matrix.
- `AVVS-7` (#7 — Promptfoo matrix runner): 5 test outlines + YAML config validation matrix.
- `AVVS-8` (#8 — Deterministic pre-judge gates): 7 test outlines + schema/citation/budget parametrization.
- `AVVS-9` (#9 — Judge calibration & pass^k): 6 test outlines + `(k, pass_pattern)` consistency matrix.
