# Acceptance Test Plan: STORY-AVVS-8-deterministic-prejudge-gates — Enforce deterministic pre-judge schema, citation, and budget gates

**Date:** 2026-12-30
**QA Engineer:** AI-TestOps Shift-Left QA
**Story Tracker Key:** AVVS-8 ([GitHub Issue #8](https://github.com/marttinroman/ai-vector-validation-suite/issues/8))
**Parent Epic:** EPIC-AVVS-5-core-eval-harness (Core Offline LLM & RAG Evaluation Harness — [#5](https://github.com/marttinroman/ai-vector-validation-suite/issues/5))
**Related SRS Requirement:** `FR-003`
**Status:** Approved (Shift-Left Reviewed)

---

## Phase 0: Triage & Test Data Feasibility

### Triage Evaluation
- **Veto / Risk Trigger:** REQUIRE Veto — Data integrity & cost-gate short-circuit logic (`>= 40%` judge token savings KPI)
- **Triage Decision:** **Full Testing + Extended Edge Cases**

### Test Data Feasibility Check
| AC / Scenario | Precondition Needed | Data Obtainable? | Pattern | Notes |
| --- | --- | --- | --- | --- |
| AC1 (Valid Stage-1 Pass) | 50 valid JSON responses with valid citations | Yes | Generate (In-Memory Batch) | Benchmarked under `< 2.0s` wall clock |
| AC2 (Forged Citation) | Response citing `chunk_999` not in retrieved set | Yes | Generate (Negative Fixture) | Asserts `judge_skipped == True` |
| AC3 (Budget Boundary) | Responses at `1999ms`, `2000ms`, `2001ms` | Yes | Generate (Boundary Values) | Inclusive ceiling `2000ms` |

---

## Step 1: Critical Analysis

### Business Context
- **Primary Persona:** Priya Nair (AI / Agent Engineer) — catches schema/citation bugs in `< 2s` without paying judge tokens
- **Secondary Persona:** Mateo Silva (Senior Agentic SDET) — enforces Stage-1 fail-fast cost protection in CI
- **Value Proposition & KPI Impact:** Validates Pydantic/Zod schemas, exact citation chunk IDs/URLs, policy regexes, and token/latency budgets in `< 2s` per 50 cases prior to LLM judge calls.
- **Related User Journey:** Journey 1 (Step 2) & Journey 2 (Step 2) — Deterministic Gate Fails Before Judge Calls

### Technical Context
- **Core Modules / Files:** `src/avvs/evaluators/deterministic.py`, `src/avvs/config.py` (`fail_fast_on_deterministic`), `tests/test_deterministic_gates.py`
- **Runner API / CLI Surface:** `POST /api/evaluations` (`failFastOnDeterministic: true`, `judgeSkippedCount`)
- **Overall Complexity:** **Medium** — Multi-rule short-circuit evaluation, citation extraction parsing, and strict `< 2s` batch performance NFR.

### Inherited Epic Context (From `EPIC-AVVS-5-core-eval-harness/feature-test-plan.md`)
- **Inherited Epic Risks Applicable to This Story:**
  - Stage-1 short-circuit bug fails to skip Stage-2 judge (`EPIC-AVVS-5` Business Risk 2).
- **Epic Refinement Guidance Applied:** Standardize citation extraction supporting both structured `citations: list[str]` fields and inline `[chunk_id]` markers.

---

## Step 2: Story Quality Analysis (Shift-Left Findings)

### Ambiguity Identified & Proposed Resolution
- **Ambiguity:** Whether `max_latency_ms` and `max_tokens` boundaries are inclusive (`<=`) or strictly less than (`<`).
- **Recommended Resolution (Pre-Implementation):** Standardize budgets as inclusive ceilings (`latency_ms <= max_latency_ms` passes; `max_latency_ms + 1` fails).

### Missing Information / Gap Identified
- **Gap:** Behavior when an answer expects citations (`require_citations = True`) but provides zero citations at all.
- **Recommended Addition:** Fail citation check when `require_citations = True` and extracted citation set is empty.

### Uncovered Edge Case Discovered During Shift-Left Review
- **Scenario:** Case-sensitivity or trailing whitespace in inline citations (e.g., `[chunk_01 ]` vs allowed `chunk_01`, or forged substring `[chunk_01_fake]`).
- **Expected Deterministic Behavior:** Strip outer whitespace on extracted IDs and require exact set-membership match (rejecting `chunk_01_fake`).
- **Criticality:** High — included below as **Scenario 4** and covered in Test Outlines.

### Testability Validation
- **Testable as Refined?** Yes — 100% deterministic offline testability via synthetic golden fixtures and mock transports (zero mandatory paid API calls in unit/PR tests).

---

## Step 3: Refined Acceptance Criteria

Read baseline scenarios in [story.md](story.md) alongside these shift-left refinements:
1. **Scenario 1 (Positive Happy Path):** Deterministic execution with exact input fixtures, schema-validated outputs, and POSIX exit code `0`.
2. **Scenario 2 (Negative Validation / Breach):** Exact error classification (`ValidationError` or canonical `FailureBucket`) with zero silent fallthrough.
3. **Scenario 3 (Boundary / Resilience):** Exact inclusive/exclusive threshold boundaries and graceful degradation when optional services are offline.
4. **Scenario 4 (Shift-Left Edge Case — Pre-Dev Alignment):** Case-sensitivity or trailing whitespace in inline citations (e.g., `[chunk_01 ]` vs allowed `chunk_01`, or forged substring `[chunk_01_fake]`). -> **Then:** Strip outer whitespace on extracted IDs and require exact set-membership match (rejecting `chunk_01_fake`).

---

## Step 4: Test Design

### Parametrization Matrix: Deterministic Rule & Budget Boundary Matrix

| schema_ok | cited_ids | allowed_ids | tokens | latency_ms | expected_pass | judge_skipped |
| --- | --- | --- | --- | --- | --- | --- |
| `True` | `["c1"]` | `["c1","c2"]` | `400` | `2000` | `True` | `False` |
| `False` | `["c1"]` | `["c1"]` | `200` | `500` | `False` | `True` |
| `True` | `["c999"]` | `["c1","c2"]` | `200` | `500` | `False` | `True` |
| `True` | `["c1"]` | `["c1"]` | `501` | `500` | `False` | `True` |
| `True` | `["c1"]` | `["c1"]` | `400` | `2001` | `False` | `True` |

---

### Test Outlines (`Should <BEHAVIOR> <CONDITION>`)

#### 1. **Should pass 50 valid cases in under 2 seconds with judge_skipped set to False**

- **Related Scenario:** Scenario 1 (Positive Happy Path + Performance NFR)
- **Type:** Positive | **Priority:** Critical | **Test Level:** Unit / Performance | **Parametrized:** Yes (Row 1)

**Preconditions:**
- Batch of 50 valid RAG payloads (`max_tokens=500`, `max_latency_ms=2000`).

**Test Steps:**
1. Measure `time.perf_counter()` around `run_deterministic_batch(cases_50)`.
2. Verify elapsed duration and `CaseResult` flags.

**Expected Result:**
- All 50 cases return `passed == True`, `judge_skipped == False`, elapsed time `< 2.0` seconds.

**Test Data:**
```json
{"batch_size": 50, "max_tokens": 500, "max_latency_ms": 2000}
```

**Post-conditions:**
- No untracked state mutations outside temporary test directories (`tmp_path`); zero leaked credentials in logs or spans.

---

#### 2. **Should short-circuit paid judge invocation when response cites unretrieved chunk ID**

- **Related Scenario:** Scenario 2 (Negative — Forged Citation)
- **Type:** Negative | **Priority:** Critical | **Test Level:** Integration | **Parametrized:** Yes (Row 3)

**Preconditions:**
- `fail_fast_on_deterministic = True`, mock LLM judge attached.

**Test Steps:**
1. Run pipeline on answer citing `[chunk_999]` when retrieved chunks are `["chunk_1", "chunk_2"]`.
2. Assert `CaseResult` and mock judge invocation count.

**Expected Result:**
- `passed == False`, `judge_skipped == True`, `failure_bucket == "schema_violation"`, `judge.call_count == 0`.

**Test Data:**
```json
{"answer": "Per [chunk_999], approved.", "allowed_chunk_ids": ["chunk_1", "chunk_2"]}
```

**Post-conditions:**
- No untracked state mutations outside temporary test directories (`tmp_path`); zero leaked credentials in logs or spans.

---

#### 3. **Should enforce inclusive ceiling at exact token and latency budget boundaries**

- **Related Scenario:** Scenario 3 & 4 (Boundary & Exact Citation Matching)
- **Type:** Boundary | **Priority:** High | **Test Level:** Unit | **Parametrized:** Yes (Rows 4–5)

**Preconditions:**
- `max_tokens = 500`, `max_latency_ms = 2000`.

**Test Steps:**
1. Evaluate payload at `(500, 2000)` vs `(501, 2000)` and `(500, 2001)`, plus `[chunk_1_fake]`.

**Expected Result:**
- `(500, 2000)` passes; `501`, `2001`, and `chunk_1_fake` each fail with exact rule violation.

**Test Data:**
```json
{"max_tokens": 500, "max_latency_ms": 2000}
```

**Post-conditions:**
- No untracked state mutations outside temporary test directories (`tmp_path`); zero leaked credentials in logs or spans.

---

## Step 5: QA Feedback Report (For PO & Dev Before Fase 6/7)

1. **Adopt Ambiguity Resolution:** Standardize budgets as inclusive ceilings (`latency_ms <= max_latency_ms` passes; `max_latency_ms + 1` fails).
2. **Close Specification Gap:** Fail citation check when `require_citations = True` and extracted citation set is empty.
3. **Guard Shift-Left Edge Case in Implementation:** Strip outer whitespace on extracted IDs and require exact set-membership match (rejecting `chunk_01_fake`).
