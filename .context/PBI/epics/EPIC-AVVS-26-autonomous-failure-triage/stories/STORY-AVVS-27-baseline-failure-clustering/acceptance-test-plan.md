# Acceptance Test Plan: STORY-AVVS-27-baseline-failure-clustering — Cluster failing evaluation cases against Last Known Good Build into root-cause buckets

**Date:** 2026-12-30
**QA Engineer:** AI-TestOps Shift-Left QA
**Story Tracker Key:** AVVS-27 ([GitHub Issue #27](https://github.com/marttinroman/ai-vector-validation-suite/issues/27))
**Parent Epic:** EPIC-AVVS-26-autonomous-failure-triage (Autonomous Failure Triage & MCP Integration — [#26](https://github.com/marttinroman/ai-vector-validation-suite/issues/26))
**Related SRS Requirement:** `FR-017`
**Status:** Approved (Shift-Left Reviewed)

---

## Phase 0: Triage & Test Data Feasibility

### Triage Evaluation
- **Veto / Risk Trigger:** REQUIRE Veto — Data integrity & root-cause regression classification across all 5 canonical `FailureBucket`s
- **Triage Decision:** **Full Testing + Extended Edge Cases**

### Test Data Feasibility Check
| AC / Scenario | Precondition Needed | Data Obtainable? | Pattern | Notes |
| --- | --- | --- | --- | --- |
| AC1 (Mixed 3-Bucket Diff) | 40-case baseline (all pass) + current run (6 failures across 3 buckets) | Yes | Generate (EvalRun Fixtures) | Verifies exact cluster counts `3, 2, 1` |
| AC2 (Missing Baseline) | `baseline_run = None` on first repo run | Yes | Generate (Standalone Run) | Clusters cleanly without crash |
| AC3 (All Passing + Bucket Shift) | All-pass run + bucket-shifted run | Yes | Generate (Edge Fixtures) | Empty `[]` on pass; flags shift |

---

## Step 1: Critical Analysis

### Business Context
- **Primary Persona:** Mateo Silva (Senior Agentic SDET) — separates `tool_timeout` flukes from real regressions automatically
- **Secondary Persona:** Priya Nair (AI Engineer) — sees exact newly regressed `case_id`s vs persistent failures
- **Value Proposition & KPI Impact:** Eliminates manual JSON log diffing by clustering failures deterministically against the Last Known Good Build in `< 1s`.
- **Related User Journey:** Journey 3 (Step 3) — Automated Failure Triage against Last Known Good Build

### Technical Context
- **Core Modules / Files:** `src/avvs/reporting/triage.py`, `src/avvs/schemas.py` (`TriageCluster`, `FailureBucket`), `tests/test_failure_triage.py`
- **Runner API / CLI Surface:** `POST /api/evaluations/{runId}/triage` (`TriageResponse`)
- **Overall Complexity:** **Medium** — Baseline set diffing (new regression vs persistent vs bucket-shifted vs recovered), fallback bucket inference, and severity sorting.

### Inherited Epic Context (From `EPIC-AVVS-26-autonomous-failure-triage/feature-test-plan.md`)
- **Inherited Epic Risks Applicable to This Story:**
  - Failed `CaseResult` with `failure_bucket=None` silently dropped (`EPIC-AVVS-26` Tech Risk 1).
  - Bucket shift (`retrieval_miss -> security_bypass`) hidden as mere persistent failure (`EPIC-AVVS-26` Ambiguity 1 & Improvement 1).
- **Epic Refinement Guidance Applied:** Infer fallback bucket from `stage` when `failure_bucket is None`, and flag bucket shifts as new regressions in the target bucket.

---

## Step 2: Story Quality Analysis (Shift-Left Findings)

### Ambiguity Identified & Proposed Resolution
- **Ambiguity:** Ordering of `TriageCluster` items returned by the clustering engine.
- **Recommended Resolution (Pre-Implementation):** Sort deterministically by severity priority: `security_bypass`, `retrieval_miss`, `schema_violation`, `prompt_drift`, `tool_timeout`.

### Missing Information / Gap Identified
- **Gap:** Conservation invariant ensuring zero failed cases are lost during clustering.
- **Recommended Addition:** Enforce invariant `sum(c.case_count for c in clusters) == len([r for r in run.results if not r.passed])`.

### Uncovered Edge Case Discovered During Shift-Left Review
- **Scenario:** A failed `CaseResult(passed=False, stage="semantic", failure_bucket=None)` has no explicit bucket set by a custom third-party test.
- **Expected Deterministic Behavior:** Fallback mapper assigns `prompt_drift` (for `semantic`), `schema_violation` (for `deterministic`), or `security_bypass` (for `adversarial`) so zero failed cases are dropped.
- **Criticality:** High — included below as **Scenario 4** and covered in Test Outlines.

### Testability Validation
- **Testable as Refined?** Yes — 100% deterministic offline testability via synthetic golden fixtures and mock transports (zero mandatory paid API calls in unit/PR tests).

---

## Step 3: Refined Acceptance Criteria

Read baseline scenarios in [story.md](story.md) alongside these shift-left refinements:
1. **Scenario 1 (Positive Happy Path):** Deterministic execution with exact input fixtures, schema-validated outputs, and POSIX exit code `0`.
2. **Scenario 2 (Negative Validation / Breach):** Exact error classification (`ValidationError` or canonical `FailureBucket`) with zero silent fallthrough.
3. **Scenario 3 (Boundary / Resilience):** Exact inclusive/exclusive threshold boundaries and graceful degradation when optional services are offline.
4. **Scenario 4 (Shift-Left Edge Case — Pre-Dev Alignment):** A failed `CaseResult(passed=False, stage="semantic", failure_bucket=None)` has no explicit bucket set by a custom third-party test. -> **Then:** Fallback mapper assigns `prompt_drift` (for `semantic`), `schema_violation` (for `deterministic`), or `security_bypass` (for `adversarial`) so zero failed cases are dropped.

---

## Step 4: Test Design

### Parametrization Matrix: Failure Bucket & Baseline Diff Classification Matrix

| baseline_state | current_state | explicit_bucket | stage | expected_cluster_bucket | is_new_regression |
| --- | --- | --- | --- | --- | --- |
| `passed` | `failed` | `retrieval_miss` | `deterministic` | `retrieval_miss` | `True` |
| `passed` | `failed` | `tool_timeout` | `semantic` | `tool_timeout` | `True` |
| `failed (retrieval_miss)` | `failed` | `retrieval_miss` | `deterministic` | `retrieval_miss` | `False (persistent)` |
| `failed (retrieval_miss)` | `failed` | `security_bypass` | `adversarial` | `security_bypass` | `True (bucket_shift)` |
| `passed` | `failed` | `None` | `semantic` | `prompt_drift` | `True (inferred)` |

---

### Test Outlines (`Should <BEHAVIOR> <CONDITION>`)

#### 1. **Should partition mixed failing run into severity-ordered TriageClusters with exact baseline regression deltas**

- **Related Scenario:** Scenario 1 (Positive Happy Path)
- **Type:** Positive | **Priority:** Critical | **Test Level:** Unit / API Contract | **Parametrized:** Yes (Rows 1–4)

**Preconditions:**
- 40-case passing baseline `EvalRun`; current `EvalRun` with 3 `retrieval_miss`, 2 `prompt_drift`, 1 `tool_timeout`.

**Test Steps:**
1. Call `cluster_failures(current_run, baseline_run=baseline)`.

**Expected Result:**
- Returns 3 `TriageCluster` objects ordered `["retrieval_miss", "prompt_drift", "tool_timeout"]` with `case_count` `3, 2, 1` (`sum == 6`); `tool_timeout` strictly isolated.

**Test Data:**
```json
{"failed_counts": {"retrieval_miss": 3, "prompt_drift": 2, "tool_timeout": 1}}
```

**Post-conditions:**
- No untracked state mutations outside temporary test directories (`tmp_path`); zero leaked credentials in logs or spans.

---

#### 2. **Should infer fallback bucket when failure_bucket is None and handle missing baseline without crashing**

- **Related Scenario:** Scenario 2 & 4 (Initial Run Fallback + Null-Bucket Conservation Edge Case)
- **Type:** Edge Case | **Priority:** High | **Test Level:** Unit | **Parametrized:** Yes (Row 5)

**Preconditions:**
- `baseline_run = None`; failed case with `failure_bucket = None, stage = "semantic"`.

**Test Steps:**
1. Call `cluster_failures(current_run, baseline_run=None)`.

**Expected Result:**
- Assigns `prompt_drift`, marks comparison mode `initial_run`, and preserves `sum(case_count) == total_failed`.

**Test Data:**
```json
{"baseline": null, "stage": "semantic", "failure_bucket": null}
```

**Post-conditions:**
- No untracked state mutations outside temporary test directories (`tmp_path`); zero leaked credentials in logs or spans.

---

#### 3. **Should return empty cluster list on 100 percent passing EvalRun**

- **Related Scenario:** Scenario 3 (Boundary — Zero Failures)
- **Type:** Boundary | **Priority:** Medium | **Test Level:** Unit | **Parametrized:** No

**Preconditions:**
- `EvalRun` where all cases have `passed = True`.

**Test Steps:**
1. Call `cluster_failures(all_pass_run, baseline_run=baseline)`.

**Expected Result:**
- Returns `[]` in `< 10ms`.

**Test Data:**
```json
{"total_cases": 40, "failed_cases": 0}
```

**Post-conditions:**
- No untracked state mutations outside temporary test directories (`tmp_path`); zero leaked credentials in logs or spans.

---

## Step 5: QA Feedback Report (For PO & Dev Before Fase 6/7)

1. **Adopt Ambiguity Resolution:** Sort deterministically by severity priority: `security_bypass`, `retrieval_miss`, `schema_violation`, `prompt_drift`, `tool_timeout`.
2. **Close Specification Gap:** Enforce invariant `sum(c.case_count for c in clusters) == len([r for r in run.results if not r.passed])`.
3. **Guard Shift-Left Edge Case in Implementation:** Fallback mapper assigns `prompt_drift` (for `semantic`), `schema_violation` (for `deterministic`), or `security_bypass` (for `adversarial`) so zero failed cases are dropped.
