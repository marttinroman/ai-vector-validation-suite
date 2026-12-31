# Acceptance Test Plan: STORY-AVVS-11-offline-ir-benchmarks — Compute deterministic offline IR metrics (Recall@K, Precision@K, MRR, NDCG@K)

**Date:** 2026-12-30
**QA Engineer:** AI-TestOps Shift-Left QA
**Story Tracker Key:** AVVS-11 ([GitHub Issue #11](https://github.com/marttinroman/ai-vector-validation-suite/issues/11))
**Parent Epic:** EPIC-AVVS-10-vector-retrieval-validation (Vector, Embedding & Retrieval Validation — [#10](https://github.com/marttinroman/ai-vector-validation-suite/issues/10))
**Related SRS Requirement:** `FR-005`
**Status:** Approved (Shift-Left Reviewed)

---

## Phase 0: Triage & Test Data Feasibility

### Triage Evaluation
- **Veto / Risk Trigger:** REQUIRE Veto — Core Information Retrieval mathematical formulas (`Recall@K`, `Precision@K`, `MRR`, `NDCG@K`)
- **Triage Decision:** **Full Testing + Extended Edge Cases**

### Test Data Feasibility Check
| AC / Scenario | Precondition Needed | Data Obtainable? | Pattern | Notes |
| --- | --- | --- | --- | --- |
| AC1 (Perfect Top-K) | Expected `["c1","c2"]`, retrieved `["c1","c2","c3"]` | Yes | Generate (Unit Fixture) | Exact closed-form reference math |
| AC2 (Zero Overlap Miss) | Retrieved top-5 disjoint from expected | Yes | Generate (Negative Fixture) | Triggers `retrieval_miss` + `judge_skipped` |
| AC3 (500-Query Speed) | 500 synthetic queries x 20 chunks | Yes | Generate (Synthetic Benchmark) | Asserts `< 10s` NFR |

---

## Step 1: Critical Analysis

### Business Context
- **Primary Persona:** Priya Nair (AI / Agent Engineer) — measures exact retrieval accuracy before blaming LLM prompts
- **Secondary Persona:** Mateo Silva (Senior Agentic SDET) — gates PRs on deterministic `Recall@5` floors
- **Value Proposition & KPI Impact:** Isolates `>= 50%` of RAG failures deterministically in `< 10s` on 500 queries with zero LLM token cost.
- **Related User Journey:** Journey 2 (Step 1 & 2) — Offline IR Benchmark catches retrieval regression pre-judge

### Technical Context
- **Core Modules / Files:** `src/avvs/retrieval/ir_metrics.py`, `tests/test_ir_metrics.py`
- **Runner API / CLI Surface:** `POST /api/retrieval/benchmarks` (`RetrievalBenchmarkResponse`)
- **Overall Complexity:** **Medium** — Exact discounted cumulative gain (`DCG / IDCG`), deduplication of retrieved IDs, and `< 10s` 500-query performance target.

### Inherited Epic Context (From `EPIC-AVVS-10-vector-retrieval-validation/feature-test-plan.md`)
- **Inherited Epic Risks Applicable to This Story:**
  - Duplicate `chunk_id`s inflating `Recall@K > 1.0` (`EPIC-AVVS-10` Tech Risk 1).
  - `IDCG == 0` or `K > len(retrieved)` edge cases in `NDCG@K` (`EPIC-AVVS-10` Tech Risk 2).
- **Epic Refinement Guidance Applied:** Use binary relevance (`rel_i in {0, 1}`) by default for `NDCG@K` in MVP.

---

## Step 2: Story Quality Analysis (Shift-Left Findings)

### Ambiguity Identified & Proposed Resolution
- **Ambiguity:** Denominator of `Recall@K` when `len(expected_chunk_ids) > K` (e.g., 5 expected chunks when evaluating `Recall@3`).
- **Recommended Resolution (Pre-Implementation):** Standard IR definition: `Recall@K = |retrieved[:K] ∩ expected| / |expected|` (so max possible `Recall@3` with 5 relevant docs is `0.60`), documented explicitly.

### Missing Information / Gap Identified
- **Gap:** Performance verification on 500-query benchmark specified in SRS NFR Section 1 (`< 10s`).
- **Recommended Addition:** Include a 500-query synthetic benchmark test asserting runtime `< 10.0s` (typically `< 0.1s` in pure Python).

### Uncovered Edge Case Discovered During Shift-Left Review
- **Scenario:** Adapter returns duplicate chunk IDs `["c1", "c1", "c1"]` for `expected = ["c1", "c2"]`, which without deduplication would compute `2/2` or `3/2 = 1.5` recall!
- **Expected Deterministic Behavior:** Deduplicate preserving first-seen rank (`["c1"]`), yielding `Recall@3 == 0.50` and `Precision@3 == 1/3` (or `1/1` documented consistently).
- **Criticality:** High — included below as **Scenario 4** and covered in Test Outlines.

### Testability Validation
- **Testable as Refined?** Yes — 100% deterministic offline testability via synthetic golden fixtures and mock transports (zero mandatory paid API calls in unit/PR tests).

---

## Step 3: Refined Acceptance Criteria

Read baseline scenarios in [story.md](story.md) alongside these shift-left refinements:
1. **Scenario 1 (Positive Happy Path):** Deterministic execution with exact input fixtures, schema-validated outputs, and POSIX exit code `0`.
2. **Scenario 2 (Negative Validation / Breach):** Exact error classification (`ValidationError` or canonical `FailureBucket`) with zero silent fallthrough.
3. **Scenario 3 (Boundary / Resilience):** Exact inclusive/exclusive threshold boundaries and graceful degradation when optional services are offline.
4. **Scenario 4 (Shift-Left Edge Case — Pre-Dev Alignment):** Adapter returns duplicate chunk IDs `["c1", "c1", "c1"]` for `expected = ["c1", "c2"]`, which without deduplication would compute `2/2` or `3/2 = 1.5` recall! -> **Then:** Deduplicate preserving first-seen rank (`["c1"]`), yielding `Recall@3 == 0.50` and `Precision@3 == 1/3` (or `1/1` documented consistently).

---

## Step 4: Test Design

### Parametrization Matrix: IR Formula Verification Matrix (`K = 3`, `expected = ["c1", "c2"]`)

| retrieved_top3 | recall_3 | precision_3 | mrr | ndcg_3 |
| --- | --- | --- | --- | --- |
| `["c1", "c2", "c9"]` | `1.0000` | `0.6667` | `1.0000` | `1.0000` |
| `["c9", "c1", "c8"]` | `0.5000` | `0.3333` | `0.5000` | `0.3869` |
| `["c9", "c8", "c7"]` | `0.0000` | `0.0000` | `0.0000` | `0.0000` |
| `["c1", "c1", "c1"]` | `0.5000` | `0.3333` | `1.0000` | `0.6131` |

---

### Test Outlines (`Should <BEHAVIOR> <CONDITION>`)

#### 1. **Should compute exact Recall@K, Precision@K, MRR, and NDCG@K values across ranked retrieval lists**

- **Related Scenario:** Scenario 1 & 4 (Positive Math + Duplicate ID Deduplication)
- **Type:** Positive | **Priority:** Critical | **Test Level:** Unit | **Parametrized:** Yes (Rows 1–4)

**Preconditions:**
- Golden case expecting `["c1", "c2"]`, `K = 3`.

**Test Steps:**
1. Call `compute_ir_metrics(expected_ids, retrieved_ids, k_values=[3])` for each row.
2. Compare results to 4 decimal places (`pytest.approx(abs=1e-4)`).

**Expected Result:**
- All 4 metrics match closed-form expected values; duplicate IDs never push `Recall@K > 1.0`.

**Test Data:**
```json
{"expected": ["c1", "c2"], "k": 3}
```

**Post-conditions:**
- No untracked state mutations outside temporary test directories (`tmp_path`); zero leaked credentials in logs or spans.

---

#### 2. **Should fail retrieval gate with retrieval_miss bucket and run 500 queries in under 10 seconds**

- **Related Scenario:** Scenario 2 + Performance NFR
- **Type:** Negative | **Priority:** Critical | **Test Level:** Integration / Performance | **Parametrized:** No

**Preconditions:**
- Threshold `min_recall_at_5 = 0.80`; 500-query synthetic dataset.

**Test Steps:**
1. Evaluate zero-overlap retrieval case against threshold.
2. Benchmark 500-query dataset evaluation duration.

**Expected Result:**
- Zero-overlap case sets `failure_bucket == "retrieval_miss"` and `judge_skipped == True`; 500-query run finishes in `< 10.0s`.

**Test Data:**
```json
{"query_count": 500, "min_recall_at_5": 0.80}
```

**Post-conditions:**
- No untracked state mutations outside temporary test directories (`tmp_path`); zero leaked credentials in logs or spans.

---

#### 3. **Should reject empty expected_chunk_ids or K less than 1 at input validation**

- **Related Scenario:** Scenario 3 (Boundary / Invalid Config)
- **Type:** Negative | **Priority:** High | **Test Level:** Unit | **Parametrized:** No

**Preconditions:**
- Invalid IR request with `expected_chunk_ids=[]` or `k_values=[0]`.

**Test Steps:**
1. Invoke `RetrievalBenchmarkRequest` / `compute_ir_metrics` validation.

**Expected Result:**
- Raises `ValueError` / `ValidationError` prior to metric calculation.

**Test Data:**
```json
{"expected_chunk_ids": [], "k_values": [0]}
```

**Post-conditions:**
- No untracked state mutations outside temporary test directories (`tmp_path`); zero leaked credentials in logs or spans.

---

## Step 5: QA Feedback Report (For PO & Dev Before Fase 6/7)

1. **Adopt Ambiguity Resolution:** Standard IR definition: `Recall@K = |retrieved[:K] ∩ expected| / |expected|` (so max possible `Recall@3` with 5 relevant docs is `0.60`), documented explicitly.
2. **Close Specification Gap:** Include a 500-query synthetic benchmark test asserting runtime `< 10.0s` (typically `< 0.1s` in pure Python).
3. **Guard Shift-Left Edge Case in Implementation:** Deduplicate preserving first-seen rank (`["c1"]`), yielding `Recall@3 == 0.50` and `Precision@3 == 1/3` (or `1/1` documented consistently).
