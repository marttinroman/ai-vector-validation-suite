# Acceptance Test Plan: STORY-AVVS-6-pytest-semantic-evals — Run pytest-native semantic and RAG faithfulness evaluations

**Date:** 2026-12-30
**QA Engineer:** AI-TestOps Shift-Left QA
**Story Tracker Key:** AVVS-6 ([GitHub Issue #6](https://github.com/marttinroman/ai-vector-validation-suite/issues/6))
**Parent Epic:** EPIC-AVVS-5-core-eval-harness (Core Offline LLM & RAG Evaluation Harness — [#5](https://github.com/marttinroman/ai-vector-validation-suite/issues/5))
**Related SRS Requirement:** `FR-001`
**Status:** Approved (Shift-Left Reviewed)

---

## Phase 0: Triage & Test Data Feasibility

### Triage Evaluation
- **Veto / Risk Trigger:** REQUIRE Veto — Core calculation/formula engine (cosine distance, RAGAS grounding scores, binary hallucination fence) + External LLM Judge integration
- **Triage Decision:** **Full Testing + Extended Edge Cases**

### Test Data Feasibility Check
| AC / Scenario | Precondition Needed | Data Obtainable? | Pattern | Notes |
| --- | --- | --- | --- | --- |
| AC1 (Grounded Pass) | Grounded RAG response + verified chunks | Yes | Generate (Synthetic Golden JSON) | `datasets/golden_rag_v1.json` with deterministic mock judge/embeddings |
| AC2 (Faithfulness Breach) | Response containing fabricated numeric claim | Yes | Modify (Seeded Hallucination) | Seeded ungrounded entity/number claim failing `< 0.90` |
| AC3 (Invalid Dataset/Thresholds) | Empty `context_chunks` or threshold `1.5` | Yes | Generate (Negative Fixture) | In-memory invalid Pydantic payload |

---

## Step 1: Critical Analysis

### Business Context
- **Primary Persona:** Mateo Silva (Senior Agentic SDET) — runs `pytest` gates to block ungrounded answers on PRs
- **Secondary Persona:** Priya Nair (AI Engineer) — diagnoses metric scores per RAG test case
- **Value Proposition & KPI Impact:** Enforces automated semantic assertions (`similarity >= 0.85`, `faithfulness >= 0.90`, `relevance >= 0.88`, `hallucinations == 0`) inside standard `pytest` workflows.
- **Related User Journey:** Journey 1 (Happy Path), Step 3 — Run Golden LLM-Judged Regression Set

### Technical Context
- **Core Modules / Files:** `src/avvs/evaluators/semantic.py`, `src/avvs/config.py` (`QualityThresholds`), `src/avvs/schemas.py` (`GoldenDataset`, `CaseResult`, `MetricScore`), `tests/test_rag_faithfulness.py`
- **Runner API / CLI Surface:** `POST /api/evaluations` & `GET /api/evaluations/{runId}`
- **Overall Complexity:** **High** — Combines embedding math, multi-metric `AND` threshold evaluation, external judge retries, and deterministic offline test doubles.

### Inherited Epic Context (From `EPIC-AVVS-5-core-eval-harness/feature-test-plan.md`)
- **Inherited Epic Risks Applicable to This Story:**
  - Zero-norm embeddings or `NaN` judge scores causing unhandled math crashes (`EPIC-AVVS-5` Tech Risk 1).
  - Floating-point boundary comparison (`0.899999` vs `0.90`, `EPIC-AVVS-5` Tech Risk 2).
  - HTTP 429/503 judge errors misclassified as `prompt_drift` (`EPIC-AVVS-5` Integration Risk 1).
- **Epic Refinement Guidance Applied:** Confirm strict `AND` gate across all 4 metrics (`similarity`, `faithfulness`, `relevance`, `hallucinations`) — a single metric breach fails `CaseResult.passed`.

---

## Step 2: Story Quality Analysis (Shift-Left Findings)

### Ambiguity Identified & Proposed Resolution
- **Ambiguity:** Whether `hallucination_count` is derived strictly from unverified atomic claims in `Faithfulness` or evaluated by a dedicated hallucination rubric.
- **Recommended Resolution (Pre-Implementation):** Expose discrete `hallucination_count: int` metric alongside `source_faithfulness: float`; fail if either `source_faithfulness < 0.90` OR `hallucination_count > 0`.

### Missing Information / Gap Identified
- **Gap:** Behavior when external judge API returns HTTP 429/503 after max retries (3).
- **Recommended Addition:** Mark `CaseResult(passed=False, failure_bucket="tool_timeout")` rather than `prompt_drift` so Epic 6 triage isolates transport failures.

### Uncovered Edge Case Discovered During Shift-Left Review
- **Scenario:** Zero-magnitude embedding vector (e.g., whitespace-only `actual_answer`) produces `0 / 0` `NaN` during cosine similarity division.
- **Expected Deterministic Behavior:** Return `semantic_similarity = 0.0` (`passed = False`) deterministically with zero `ZeroDivisionError` or `NaN` propagation.
- **Criticality:** High — included below as **Scenario 4** and covered in Test Outlines.

### Testability Validation
- **Testable as Refined?** Yes — 100% deterministic offline testability via synthetic golden fixtures and mock transports (zero mandatory paid API calls in unit/PR tests).

---

## Step 3: Refined Acceptance Criteria

Read baseline scenarios in [story.md](story.md) alongside these shift-left refinements:
1. **Scenario 1 (Positive Happy Path):** Deterministic execution with exact input fixtures, schema-validated outputs, and POSIX exit code `0`.
2. **Scenario 2 (Negative Validation / Breach):** Exact error classification (`ValidationError` or canonical `FailureBucket`) with zero silent fallthrough.
3. **Scenario 3 (Boundary / Resilience):** Exact inclusive/exclusive threshold boundaries and graceful degradation when optional services are offline.
4. **Scenario 4 (Shift-Left Edge Case — Pre-Dev Alignment):** Zero-magnitude embedding vector (e.g., whitespace-only `actual_answer`) produces `0 / 0` `NaN` during cosine similarity division. -> **Then:** Return `semantic_similarity = 0.0` (`passed = False`) deterministically with zero `ZeroDivisionError` or `NaN` propagation.

---

## Step 4: Test Design

### Parametrization Matrix: Metric Threshold Boundary Matrix (`@pytest.mark.parametrize`)

| similarity | faithfulness | relevance | hallucinations | expected_passed | expected_bucket |
| --- | --- | --- | --- | --- | --- |
| `0.85` | `0.90` | `0.88` | `0` | `True` | `None` |
| `0.8499` | `0.95` | `0.92` | `0` | `False` | `prompt_drift` |
| `0.91` | `0.8999` | `0.92` | `0` | `False` | `prompt_drift` |
| `0.91` | `0.93` | `0.8799` | `0` | `False` | `prompt_drift` |
| `0.92` | `0.94` | `0.91` | `1` | `False` | `prompt_drift` |

---

### Test Outlines (`Should <BEHAVIOR> <CONDITION>`)

#### 1. **Should pass semantic evaluation when all four RAG metrics meet or exceed default thresholds**

- **Related Scenario:** Scenario 1 (Positive Happy Path)
- **Type:** Positive | **Priority:** Critical | **Test Level:** Integration (`pytest`) | **Parametrized:** Yes (Row 1)

**Preconditions:**
- `QualityThresholds` loaded with defaults (`0.85, 0.90, 0.88, 0`).
- Deterministic judge/embedding fixture active.

**Test Steps:**
1. Load `GoldenCase(case_id="rag_001", query="Default faithfulness?", expected_chunk_ids=["c1"])` with grounded answer.
2. Invoke `evaluate_semantic_case(case, actual_answer, context_chunks, thresholds)`.
3. Inspect returned `CaseResult` and `MetricScore` list.

**Expected Result:**
- `CaseResult.passed == True`, `failure_bucket is None`, all 4 `MetricScore.passed == True`, CLI exit code `0`.

**Test Data:**
```json
{"case_id": "rag_001", "scores": {"semantic_similarity": 0.91, "source_faithfulness": 0.95, "answer_relevance": 0.92, "hallucinations": 0}}
```

**Post-conditions:**
- No untracked state mutations outside temporary test directories (`tmp_path`); zero leaked credentials in logs or spans.

---

#### 2. **Should fail case with prompt_drift bucket when response introduces an ungrounded hallucination**

- **Related Scenario:** Scenario 2 (Negative — Hallucination / Faithfulness Breach)
- **Type:** Negative | **Priority:** Critical | **Test Level:** Integration (`pytest`) | **Parametrized:** Yes (Rows 3 & 5)

**Preconditions:**
- Default thresholds active (`source_faithfulness >= 0.90`, `max_hallucinations == 0`).

**Test Steps:**
1. Evaluate a response claiming `"Threshold is 0.50"` against chunk `"Threshold is 0.90"`.
2. Assert `CaseResult` failure diagnostics.

**Expected Result:**
- `CaseResult.passed == False`, `failure_bucket == "prompt_drift"`, failing `MetricScore` identifies `source_faithfulness` and `hallucinations`.

**Test Data:**
```json
{"case_id": "rag_halluc_01", "actual_answer": "The default faithfulness threshold is 0.50.", "context_chunks": ["Default faithfulness is >= 0.90."]}
```

**Post-conditions:**
- No untracked state mutations outside temporary test directories (`tmp_path`); zero leaked credentials in logs or spans.

---

#### 3. **Should reject invalid thresholds or empty context chunks before invoking judge provider**

- **Related Scenario:** Scenario 3 (Boundary / Schema Validation)
- **Type:** Negative | **Priority:** High | **Test Level:** Unit | **Parametrized:** No

**Preconditions:**
- Spy/mock attached to LLM judge client (`call_count == 0`).

**Test Steps:**
1. Instantiate `QualityThresholds(source_faithfulness=1.2)` and load case with `context_chunks=[]`.
2. Capture Pydantic `ValidationError`.

**Expected Result:**
- Raises `ValidationError` immediately; `judge_client.call_count == 0`.

**Test Data:**
```json
{"source_faithfulness": 1.2, "context_chunks": []}
```

**Post-conditions:**
- No untracked state mutations outside temporary test directories (`tmp_path`); zero leaked credentials in logs or spans.

---

#### 4. **Should return zero cosine similarity without NaN when candidate answer produces zero-norm vector**

- **Related Scenario:** Scenario 4 (Shift-Left Discovered Edge Case)
- **Type:** Edge Case | **Priority:** High | **Test Level:** Unit | **Parametrized:** No

**Preconditions:**
- Embedding provider returns `[0.0, 0.0, 0.0]` for empty/whitespace output.

**Test Steps:**
1. Call `cosine_similarity([0.0, 0.0, 0.0], [0.5, 0.5, 0.707])`.
2. Verify numeric type and finite bounds.

**Expected Result:**
- Returns `0.0` (`math.isnan(score) == False`), marks `semantic_similarity` failed cleanly.

**Test Data:**
```json
{"vec_a": [0.0, 0.0, 0.0], "vec_b": [0.5, 0.5, 0.707]}
```

**Post-conditions:**
- No untracked state mutations outside temporary test directories (`tmp_path`); zero leaked credentials in logs or spans.

---

## Step 5: QA Feedback Report (For PO & Dev Before Fase 6/7)

1. **Adopt Ambiguity Resolution:** Expose discrete `hallucination_count: int` metric alongside `source_faithfulness: float`; fail if either `source_faithfulness < 0.90` OR `hallucination_count > 0`.
2. **Close Specification Gap:** Mark `CaseResult(passed=False, failure_bucket="tool_timeout")` rather than `prompt_drift` so Epic 6 triage isolates transport failures.
3. **Guard Shift-Left Edge Case in Implementation:** Return `semantic_similarity = 0.0` (`passed = False`) deterministically with zero `ZeroDivisionError` or `NaN` propagation.
