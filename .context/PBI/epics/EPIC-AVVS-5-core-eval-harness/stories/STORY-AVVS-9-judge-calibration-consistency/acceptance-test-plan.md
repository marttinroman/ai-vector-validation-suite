# Acceptance Test Plan: STORY-AVVS-9-judge-calibration-consistency — Validate LLM judge calibration agreement and pass@k / pass^k stability

**Date:** 2026-12-30
**QA Engineer:** AI-TestOps Shift-Left QA
**Story Tracker Key:** AVVS-9 ([GitHub Issue #9](https://github.com/marttinroman/ai-vector-validation-suite/issues/9))
**Parent Epic:** EPIC-AVVS-5-core-eval-harness (Core Offline LLM & RAG Evaluation Harness — [#5](https://github.com/marttinroman/ai-vector-validation-suite/issues/5))
**Related SRS Requirement:** `FR-004`
**Status:** Approved (Shift-Left Reviewed)

---

## Phase 0: Triage & Test Data Feasibility

### Triage Evaluation
- **Veto / Risk Trigger:** REQUIRE Veto — Statistical reliability & calibration formulas (`agreement_rate`, `pass@k`, `pass^k`)
- **Triage Decision:** **Full Testing + Extended Edge Cases**

### Test Data Feasibility Check
| AC / Scenario | Precondition Needed | Data Obtainable? | Pattern | Notes |
| --- | --- | --- | --- | --- |
| AC1 (>= 85% Agreement) | 25 human-labeled RAG cases (15 pass, 10 fail) | Yes | Generate (Golden Calibration Set) | `datasets/calibration_v1.json` |
| AC2 (< 85% Drift Warning) | Lenient mock judge misclassifying 7/25 cases | Yes | Modify (Mock Judge Scores) | Yields `0.72` agreement |
| AC3 (pass@k vs pass^k) | `k=3` run outcomes `[True, True, False]` | Yes | Generate (Synthetic Trial Matrix) | Verifies `pass@3=1.0`, `pass^3=0.0` |

---

## Step 1: Critical Analysis

### Business Context
- **Primary Persona:** Mateo Silva (Senior Agentic SDET) — audits judge agreement (`>= 85%`) before trusting CI blocks
- **Secondary Persona:** Elena Vance (Director of Engineering) — tracks nightly `pass^3` stability
- **Value Proposition & KPI Impact:** Prevents uncalibrated LLM judges and non-deterministic flukes from corrupting CI quality signals.
- **Related User Journey:** Journey 2 (Uncalibrated Judge Drift) & Journey 3 (Nightly `pass^k` Sweep)

### Technical Context
- **Core Modules / Files:** `src/avvs/evaluators/calibration.py`, `src/avvs/config.py` (`judge_agreement_min=0.85`, `consistency_k=3`)
- **Runner API / CLI Surface:** `POST /api/calibration` (`CalibrationRequest` / `CalibrationResponse`)
- **Overall Complexity:** **Medium** — Confusion-matrix statistics (`TP, TN, FP, FN`), agreement threshold gating, and combinatorial `pass@k` vs `pass^k` logic.

### Inherited Epic Context (From `EPIC-AVVS-5-core-eval-harness/feature-test-plan.md`)
- **Inherited Epic Risks Applicable to This Story:**
  - Uncalibrated judge rubber-stamping subtle hallucinations (`EPIC-AVVS-5` Business Risk 1).
- **Epic Refinement Guidance Applied:** Binarize judge continuous scores against active `QualityThresholds` when comparing against binary human calibration labels.

---

## Step 2: Story Quality Analysis (Shift-Left Findings)

### Ambiguity Identified & Proposed Resolution
- **Ambiguity:** Whether `agreement_rate == 0.85` exact boundary passes without emitting a warning.
- **Recommended Resolution (Pre-Implementation):** Inclusive floor: `agreement_rate >= 0.85` passes with `warning = None`; `< 0.85` emits drift warning.

### Missing Information / Gap Identified
- **Gap:** Minimum required sample size in `calibration_v1.json` to prevent meaningless `1/1 = 100%` calibration.
- **Recommended Addition:** Require `len(calibration_cases) >= 10` (recommend 20–30) or reject dataset during validation.

### Uncovered Edge Case Discovered During Shift-Left Review
- **Scenario:** All human labels in calibration set belong to a single class (100% positive) masking a judge that blindly outputs `PASS` on everything.
- **Expected Deterministic Behavior:** Require calibration dataset to include both positive (`True`) and negative (`False`) human ground-truth cases (`FP` catch check).
- **Criticality:** High — included below as **Scenario 4** and covered in Test Outlines.

### Testability Validation
- **Testable as Refined?** Yes — 100% deterministic offline testability via synthetic golden fixtures and mock transports (zero mandatory paid API calls in unit/PR tests).

---

## Step 3: Refined Acceptance Criteria

Read baseline scenarios in [story.md](story.md) alongside these shift-left refinements:
1. **Scenario 1 (Positive Happy Path):** Deterministic execution with exact input fixtures, schema-validated outputs, and POSIX exit code `0`.
2. **Scenario 2 (Negative Validation / Breach):** Exact error classification (`ValidationError` or canonical `FailureBucket`) with zero silent fallthrough.
3. **Scenario 3 (Boundary / Resilience):** Exact inclusive/exclusive threshold boundaries and graceful degradation when optional services are offline.
4. **Scenario 4 (Shift-Left Edge Case — Pre-Dev Alignment):** All human labels in calibration set belong to a single class (100% positive) masking a judge that blindly outputs `PASS` on everything. -> **Then:** Require calibration dataset to include both positive (`True`) and negative (`False`) human ground-truth cases (`FP` catch check).

---

## Step 4: Test Design

### Parametrization Matrix: Multi-Run Consistency (`pass@k` vs `pass^k`) Matrix

| k | trial_outcomes | expected_pass_at_k | expected_pass_all_k |
| --- | --- | --- | --- |
| `3` | `[True, True, True]` | `1.0` | `1.0` |
| `3` | `[True, True, False]` | `1.0` | `0.0` |
| `3` | `[False, False, True]` | `1.0` | `0.0` |
| `3` | `[False, False, False]` | `0.0` | `0.0` |
| `1` | `[True]` | `1.0` | `1.0` |

---

### Test Outlines (`Should <BEHAVIOR> <CONDITION>`)

#### 1. **Should pass calibration without warning when judge agreement reaches or exceeds 85 percent**

- **Related Scenario:** Scenario 1 (Positive Happy Path)
- **Type:** Positive | **Priority:** Critical | **Test Level:** Unit / API Contract | **Parametrized:** No

**Preconditions:**
- 20-case balanced calibration set (10 pass, 10 fail); judge matches 18/20 (`0.90`).

**Test Steps:**
1. Run `evaluate_judge_calibration(dataset, judge_results, min_agreement=0.85)`.
2. Check `CalibrationResponse` fields.

**Expected Result:**
- `agreementRate == 0.90`, `warning is None`, `success == True`.

**Test Data:**
```json
{"total": 20, "matched": 18, "min_agreement": 0.85}
```

**Post-conditions:**
- No untracked state mutations outside temporary test directories (`tmp_path`); zero leaked credentials in logs or spans.

---

#### 2. **Should emit drift warning and fail strict gate when judge agreement drops below 85 percent**

- **Related Scenario:** Scenario 2 (Negative — Judge Drift)
- **Type:** Negative | **Priority:** High | **Test Level:** Unit | **Parametrized:** No

**Preconditions:**
- 25-case calibration set where judge matches only 18/25 (`0.72`).

**Test Steps:**
1. Run `evaluate_judge_calibration(..., strict=True)`.

**Expected Result:**
- `agreementRate == 0.72`, non-empty `warning` citing `< 0.85`, strict calibration check returns `passed == False`.

**Test Data:**
```json
{"total": 25, "matched": 18, "agreement_rate": 0.72}
```

**Post-conditions:**
- No untracked state mutations outside temporary test directories (`tmp_path`); zero leaked credentials in logs or spans.

---

#### 3. **Should compute divergent pass@k and pass^k scores across flaky multi-run trials**

- **Related Scenario:** Scenario 3 & 4 (Consistency Matrix & Class-Balance Guard)
- **Type:** Boundary | **Priority:** High | **Test Level:** Unit | **Parametrized:** Yes (Rows 1–5)

**Preconditions:**
- Trial lists for `k=3` and `k=1`, plus unbalanced all-positive calibration fixture.

**Test Steps:**
1. Compute `compute_consistency(trial_outcomes)` across matrix rows.
2. Validate unbalanced calibration dataset check.

**Expected Result:**
- Exact match with `expected_pass_at_k` and `expected_pass_all_k`; unbalanced calibration dataset raises validation error.

**Test Data:**
```json
{"k": 3, "trials": [true, true, false]}
```

**Post-conditions:**
- No untracked state mutations outside temporary test directories (`tmp_path`); zero leaked credentials in logs or spans.

---

## Step 5: QA Feedback Report (For PO & Dev Before Fase 6/7)

1. **Adopt Ambiguity Resolution:** Inclusive floor: `agreement_rate >= 0.85` passes with `warning = None`; `< 0.85` emits drift warning.
2. **Close Specification Gap:** Require `len(calibration_cases) >= 10` (recommend 20–30) or reject dataset during validation.
3. **Guard Shift-Left Edge Case in Implementation:** Require calibration dataset to include both positive (`True`) and negative (`False`) human ground-truth cases (`FP` catch check).
