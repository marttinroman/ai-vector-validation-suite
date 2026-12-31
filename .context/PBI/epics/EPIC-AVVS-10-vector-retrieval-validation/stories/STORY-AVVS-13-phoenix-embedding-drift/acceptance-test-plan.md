# Acceptance Test Plan: STORY-AVVS-13-phoenix-embedding-drift — Export embedding clusters and drift telemetry to Arize Phoenix

**Date:** 2026-12-30
**QA Engineer:** AI-TestOps Shift-Left QA
**Story Tracker Key:** AVVS-13 ([GitHub Issue #13](https://github.com/marttinroman/ai-vector-validation-suite/issues/13))
**Parent Epic:** EPIC-AVVS-10-vector-retrieval-validation (Vector, Embedding & Retrieval Validation — [#10](https://github.com/marttinroman/ai-vector-validation-suite/issues/10))
**Related SRS Requirement:** `FR-007`
**Status:** Approved (Shift-Left Reviewed)

---

## Phase 0: Triage & Test Data Feasibility

### Triage Evaluation
- **Veto / Risk Trigger:** REQUIRE Veto — Drift statistics calculation + External Arize Phoenix OTLP/HTTP integration
- **Triage Decision:** **Full Testing**

### Test Data Feasibility Check
| AC / Scenario | Precondition Needed | Data Obtainable? | Pattern | Notes |
| --- | --- | --- | --- | --- |
| AC1 (Healthy Export) | Batch of 10 x 8-dim finite vectors + mocked HTTP 200 Phoenix endpoint | Yes | Generate (Mock Transport) | Verifies OpenInference payload & `exported=True` |
| AC2 (Dimension Mismatch) | Batch mixing 8-dim and 16-dim vectors | Yes | Generate (Negative Batch) | Fails fast pre-export |
| AC3 (Offline Fallback) | Unset/unreachable `AVVS_PHOENIX_ENDPOINT` | Yes | Modify (ConnectionRefused) | Writes local JSON + logs warning |

---

## Step 1: Critical Analysis

### Business Context
- **Primary Persona:** Priya Nair (AI / Agent Engineer) — inspects low-similarity query clusters in self-hosted Phoenix
- **Secondary Persona:** Mateo Silva (Senior Agentic SDET) — ensures offline Phoenix never breaks PR CI runs
- **Value Proposition & KPI Impact:** Surfaces embedding drift and low-similarity blind spots visually while keeping local/CI runs 100% resilient when Docker is stopped.
- **Related User Journey:** Journey 2 (Step 3) — Inspect Embedding Drift in Arize Phoenix

### Technical Context
- **Core Modules / Files:** `src/avvs/observability/phoenix_drift.py`, `src/avvs/config.py` (`phoenix_endpoint`)
- **Runner API / CLI Surface:** `POST /api/retrieval/benchmarks` (`exportPhoenix: true`)
- **Overall Complexity:** **Medium** — Dimensionality parity enforcement, low-similarity tail statistics, and non-fatal network fallback.

### Inherited Epic Context (From `EPIC-AVVS-10-vector-retrieval-validation/feature-test-plan.md`)
- **Inherited Epic Risks Applicable to This Story:**
  - Mixed vector dimensions (`384` vs `768`) or connection-refused errors crashing benchmarks (`EPIC-AVVS-10` Integration Risk 1).
- **Epic Refinement Guidance Applied:** Always write local `embedding_drift.json` summary when `phoenix_endpoint` is unset or unreachable.

---

## Step 2: Story Quality Analysis (Shift-Left Findings)

### Ambiguity Identified & Proposed Resolution
- **Ambiguity:** Threshold defining a "low-similarity blind-spot cluster" in drift summary metadata.
- **Recommended Resolution (Pre-Implementation):** Flag queries whose top-1 retrieved similarity falls below `low_similarity_threshold: float = 0.75` (`QualityThresholds.semantic_similarity - 0.10`).

### Missing Information / Gap Identified
- **Gap:** Handling empty embedding batches (`[]`).
- **Recommended Addition:** Reject empty batches or zero-length vectors `[]` during input validation.

### Uncovered Edge Case Discovered During Shift-Left Review
- **Scenario:** Embedding vector contains `float("inf")` or `float("nan")` values corrupting JSON serialization (`NaN` is invalid strict RFC 8259 JSON).
- **Expected Deterministic Behavior:** Reject non-finite vector coordinates (`not math.isfinite(x)`) at batch validation before computing drift or exporting JSON.
- **Criticality:** High — included below as **Scenario 4** and covered in Test Outlines.

### Testability Validation
- **Testable as Refined?** Yes — 100% deterministic offline testability via synthetic golden fixtures and mock transports (zero mandatory paid API calls in unit/PR tests).

---

## Step 3: Refined Acceptance Criteria

Read baseline scenarios in [story.md](story.md) alongside these shift-left refinements:
1. **Scenario 1 (Positive Happy Path):** Deterministic execution with exact input fixtures, schema-validated outputs, and POSIX exit code `0`.
2. **Scenario 2 (Negative Validation / Breach):** Exact error classification (`ValidationError` or canonical `FailureBucket`) with zero silent fallthrough.
3. **Scenario 3 (Boundary / Resilience):** Exact inclusive/exclusive threshold boundaries and graceful degradation when optional services are offline.
4. **Scenario 4 (Shift-Left Edge Case — Pre-Dev Alignment):** Embedding vector contains `float("inf")` or `float("nan")` values corrupting JSON serialization (`NaN` is invalid strict RFC 8259 JSON). -> **Then:** Reject non-finite vector coordinates (`not math.isfinite(x)`) at batch validation before computing drift or exporting JSON.

---

## Step 4: Test Design

### Parametrization Matrix: Embedding Batch Integrity Matrix

| vector_shapes | contains_nan_inf | endpoint_alive | expected_status |
| --- | --- | --- | --- |
| `[(8,), (8,)]` | `False` | `True` | `exported` |
| `[(8,), (8,)]` | `False` | `False` | `local_fallback` |
| `[(8,), (16,)]` | `False` | `True` | `validation_error` |
| `[(8,), (8,)]` | `True` | `True` | `validation_error` |

---

### Test Outlines (`Should <BEHAVIOR> <CONDITION>`)

#### 1. **Should compute drift summary and export OpenInference payload when Phoenix endpoint is reachable**

- **Related Scenario:** Scenario 1 (Positive Happy Path)
- **Type:** Positive | **Priority:** Medium | **Test Level:** Integration | **Parametrized:** Yes (Row 1)

**Preconditions:**
- 10 uniform 8-dim embeddings (2 with top-1 score `< 0.75`); mocked healthy Phoenix endpoint.

**Test Steps:**
1. Call `export_phoenix_drift(batch, endpoint="http://localhost:6006", fallback_dir=tmp_path)`.

**Expected Result:**
- Returns `exported == True`, `low_similarity_count == 2`, valid RFC 8259 JSON payload sent.

**Test Data:**
```json
{"dim": 8, "count": 10, "low_similarity_threshold": 0.75}
```

**Post-conditions:**
- No untracked state mutations outside temporary test directories (`tmp_path`); zero leaked credentials in logs or spans.

---

#### 2. **Should degrade gracefully to local JSON artifact when Arize Phoenix is offline or unset**

- **Related Scenario:** Scenario 3 (Graceful Offline Fallback NFR)
- **Type:** Boundary | **Priority:** High | **Test Level:** Integration | **Parametrized:** Yes (Row 2)

**Preconditions:**
- `endpoint = None` or closed port raising `ConnectionError`.

**Test Steps:**
1. Call `export_phoenix_drift(batch, endpoint="http://127.0.0.1:59999", fallback_dir=tmp_path)`.

**Expected Result:**
- Does NOT raise exception; returns `exported == False`, writes `tmp_path / "embedding_drift.json"`, emits warning.

**Test Data:**
```json
{"endpoint": "http://127.0.0.1:59999"}
```

**Post-conditions:**
- No untracked state mutations outside temporary test directories (`tmp_path`); zero leaked credentials in logs or spans.

---

#### 3. **Should reject batches with inconsistent vector dimensions or non-finite NaN/Inf coordinates**

- **Related Scenario:** Scenario 2 & 4 (Negative & RFC 8259 NaN Guard)
- **Type:** Negative | **Priority:** High | **Test Level:** Unit | **Parametrized:** Yes (Rows 3–4)

**Preconditions:**
- Batch containing 8-dim + 16-dim vectors, or `float("nan")`.

**Test Steps:**
1. Validate batch via `validate_embedding_batch(batch)`.

**Expected Result:**
- Raises `ValueError` citing dimension mismatch or non-finite coordinate.

**Test Data:**
```json
{"vectors": [[0.1, 0.2], [0.1, 0.2, 0.3]]}
```

**Post-conditions:**
- No untracked state mutations outside temporary test directories (`tmp_path`); zero leaked credentials in logs or spans.

---

## Step 5: QA Feedback Report (For PO & Dev Before Fase 6/7)

1. **Adopt Ambiguity Resolution:** Flag queries whose top-1 retrieved similarity falls below `low_similarity_threshold: float = 0.75` (`QualityThresholds.semantic_similarity - 0.10`).
2. **Close Specification Gap:** Reject empty batches or zero-length vectors `[]` during input validation.
3. **Guard Shift-Left Edge Case in Implementation:** Reject non-finite vector coordinates (`not math.isfinite(x)`) at batch validation before computing drift or exporting JSON.
