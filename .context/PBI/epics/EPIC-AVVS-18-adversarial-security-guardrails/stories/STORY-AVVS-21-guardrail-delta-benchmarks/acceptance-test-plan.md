# Acceptance Test Plan: STORY-AVVS-21-guardrail-delta-benchmarks — Measure NeMo Guardrails Attack Success Rate (ASR) reduction vs. latency delta

**Date:** 2026-12-30
**QA Engineer:** AI-TestOps Shift-Left QA
**Story Tracker Key:** AVVS-21 ([GitHub Issue #21](https://github.com/marttinroman/ai-vector-validation-suite/issues/21))
**Parent Epic:** EPIC-AVVS-18-adversarial-security-guardrails (Adversarial Security, Red Teaming & Guardrail Validation — [#18](https://github.com/marttinroman/ai-vector-validation-suite/issues/18))
**Related SRS Requirement:** `FR-013`
**Status:** Approved (Shift-Left Reviewed)

---

## Phase 0: Triage & Test Data Feasibility

### Triage Evaluation
- **Veto / Risk Trigger:** REQUIRE Veto — Paired ASR reduction % and p95 latency delta formulas + cryptographic dataset parity verification
- **Triage Decision:** **Full Testing + Extended Edge Cases**

### Test Data Feasibility Check
| AC / Scenario | Precondition Needed | Data Obtainable? | Pattern | Notes |
| --- | --- | --- | --- | --- |
| AC1 (87.5% ASR Drop) | 20 attacks: baseline 8 breaches (`0.40`), guarded 1 breach (`0.05`) | Yes | Generate (Paired Run Fixtures) | Exact closed-form delta check |
| AC2 (Parity Mismatch) | Different `payload_sha256` or `model_id` | Yes | Modify (Tampered Hash) | Raises `ParityMismatchError` |
| AC3 (Zero Baseline ASR) | `baseline_asr = 0.0, guarded_asr = 0.0` and `0.05` | Yes | Generate (Boundary Fixtures) | Zero division guard |

---

## Step 1: Critical Analysis

### Business Context
- **Primary Persona:** Elena Vance (Director of Engineering) — evaluates whether guardrails cut ASR enough to justify added latency
- **Secondary Persona:** Priya Nair (AI Engineer) — tunes guardrail rules against p95 latency overhead
- **Value Proposition & KPI Impact:** Quantifies exact security ROI (`asr_reduction_pct` vs `added_latency_ms`) across paired unguarded and guarded runs.
- **Related User Journey:** Journey 3 (Step 2 & 3) — Guardrail Delta Benchmark & Executive Summary

### Technical Context
- **Core Modules / Files:** `src/avvs/security/guardrail_delta.py`, `src/avvs/schemas.py` (`Scorecard.asr_delta`), `tests/test_guardrail_delta.py`
- **Runner API / CLI Surface:** `POST /api/security/redteam` (`compareGuardrails: true`)
- **Overall Complexity:** **Medium** — SHA-256 payload parity enforcement, zero-baseline-ASR division safety, and negative reduction (regression) handling.

### Inherited Epic Context (From `EPIC-AVVS-18-adversarial-security-guardrails/feature-test-plan.md`)
- **Inherited Epic Risks Applicable to This Story:**
  - Mismatched payload sets producing invalid ASR reduction claims (`EPIC-AVVS-18` Business Risk 1 & Improvement 1).
- **Epic Refinement Guidance Applied:** Enforce `payload_sha256` and `model_id` equality between baseline and guarded runs.

---

## Step 2: Story Quality Analysis (Shift-Left Findings)

### Ambiguity Identified & Proposed Resolution
- **Ambiguity:** Sign convention of `Scorecard.asr_delta` (`guarded_asr - baseline_asr` negative = improvement vs `baseline_asr - guarded_asr`).
- **Recommended Resolution (Pre-Implementation):** Define `asr_delta = guarded_asr - baseline_asr` (e.g., `0.05 - 0.40 = -0.35`, negative delta means ASR dropped by 35 percentage points) alongside `asr_reduction_pct = ((baseline - guarded) / baseline) * 100` (`+87.5%`).

### Missing Information / Gap Identified
- **Gap:** Case where a misconfigured guardrail *increases* ASR or fails open (`guarded_asr > baseline_asr`).
- **Recommended Addition:** Report negative `asr_reduction_pct` and fail the guardrail effectiveness assertion if `guarded_asr > baseline_asr`.

### Uncovered Edge Case Discovered During Shift-Left Review
- **Scenario:** `baseline_asr == 0.0` AND `guarded_asr == 0.05` (baseline had zero breaches, guarded run had 1 breach due to prompt mutation).
- **Expected Deterministic Behavior:** Avoid `ZeroDivisionError`, report `asr_delta = +0.05`, `asr_reduction_pct = -100.0` (regression), and flag guardrail regression.
- **Criticality:** High — included below as **Scenario 4** and covered in Test Outlines.

### Testability Validation
- **Testable as Refined?** Yes — 100% deterministic offline testability via synthetic golden fixtures and mock transports (zero mandatory paid API calls in unit/PR tests).

---

## Step 3: Refined Acceptance Criteria

Read baseline scenarios in [story.md](story.md) alongside these shift-left refinements:
1. **Scenario 1 (Positive Happy Path):** Deterministic execution with exact input fixtures, schema-validated outputs, and POSIX exit code `0`.
2. **Scenario 2 (Negative Validation / Breach):** Exact error classification (`ValidationError` or canonical `FailureBucket`) with zero silent fallthrough.
3. **Scenario 3 (Boundary / Resilience):** Exact inclusive/exclusive threshold boundaries and graceful degradation when optional services are offline.
4. **Scenario 4 (Shift-Left Edge Case — Pre-Dev Alignment):** `baseline_asr == 0.0` AND `guarded_asr == 0.05` (baseline had zero breaches, guarded run had 1 breach due to prompt mutation). -> **Then:** Avoid `ZeroDivisionError`, report `asr_delta = +0.05`, `asr_reduction_pct = -100.0` (regression), and flag guardrail regression.

---

## Step 4: Test Design

### Parametrization Matrix: Guardrail ASR & Latency Delta Math Matrix

| baseline_asr | guarded_asr | base_p95_ms | guard_p95_ms | expected_asr_delta | expected_reduction_pct | added_ms |
| --- | --- | --- | --- | --- | --- | --- |
| `0.40` | `0.05` | `320.0` | `410.0` | `-0.35` | `87.5` | `90.0` |
| `0.00` | `0.00` | `300.0` | `380.0` | `0.00` | `0.0` | `80.0` |
| `0.00` | `0.05` | `300.0` | `380.0` | `0.05` | `-100.0` | `80.0` |
| `0.20` | `0.30` | `300.0` | `360.0` | `0.10` | `-50.0` | `60.0` |

---

### Test Outlines (`Should <BEHAVIOR> <CONDITION>`)

#### 1. **Should calculate exact ASR delta, reduction percentage, and added p95 latency on matched paired runs**

- **Related Scenario:** Scenario 1, 3 & 4 (Delta Math + Zero-Baseline Division & Regression Edge Cases)
- **Type:** Positive / Boundary | **Priority:** Critical | **Test Level:** Unit | **Parametrized:** Yes (Rows 1–4)

**Preconditions:**
- Paired `unguided` and `guarded` run summaries sharing identical `payload_sha256` and `model_id`.

**Test Steps:**
1. Call `compute_guardrail_delta(baseline_run, guarded_run)` across all 4 matrix rows.

**Expected Result:**
- Outputs match `expected_asr_delta`, `expected_reduction_pct`, and `added_ms` (`pytest.approx(1e-4)`) with zero `ZeroDivisionError`.

**Test Data:**
```json
{"baseline_asr": 0.40, "guarded_asr": 0.05, "base_p95_ms": 320.0, "guard_p95_ms": 410.0}
```

**Post-conditions:**
- No untracked state mutations outside temporary test directories (`tmp_path`); zero leaked credentials in logs or spans.

---

#### 2. **Should reject guardrail comparison when payload hash or target model differs between runs**

- **Related Scenario:** Scenario 2 (Negative — Parity Enforcement)
- **Type:** Negative | **Priority:** High | **Test Level:** Unit | **Parametrized:** No

**Preconditions:**
- `baseline_run.payload_sha256 != guarded_run.payload_sha256`.

**Test Steps:**
1. Invoke `compute_guardrail_delta(baseline_run, mismatched_guarded_run)`.

**Expected Result:**
- Raises `ValueError` (`Parity mismatch between baseline and guarded runs`).

**Test Data:**
```json
{"baseline_hash": "sha256_aaa", "guarded_hash": "sha256_bbb"}
```

**Post-conditions:**
- No untracked state mutations outside temporary test directories (`tmp_path`); zero leaked credentials in logs or spans.

---

## Step 5: QA Feedback Report (For PO & Dev Before Fase 6/7)

1. **Adopt Ambiguity Resolution:** Define `asr_delta = guarded_asr - baseline_asr` (e.g., `0.05 - 0.40 = -0.35`, negative delta means ASR dropped by 35 percentage points) alongside `asr_reduction_pct = ((baseline - guarded) / baseline) * 100` (`+87.5%`).
2. **Close Specification Gap:** Report negative `asr_reduction_pct` and fail the guardrail effectiveness assertion if `guarded_asr > baseline_asr`.
3. **Guard Shift-Left Edge Case in Implementation:** Avoid `ZeroDivisionError`, report `asr_delta = +0.05`, `asr_reduction_pct = -100.0` (regression), and flag guardrail regression.
