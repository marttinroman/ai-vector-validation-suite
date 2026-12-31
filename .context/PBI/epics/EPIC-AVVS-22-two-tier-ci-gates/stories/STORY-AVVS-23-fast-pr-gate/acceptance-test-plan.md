# Acceptance Test Plan: STORY-AVVS-23-fast-pr-gate — Wire fast PR Merge Gate (< 5 min) with 30-50 golden cases and Step Summary scorecard

**Date:** 2026-12-30
**QA Engineer:** AI-TestOps Shift-Left QA
**Story Tracker Key:** AVVS-23 ([GitHub Issue #23](https://github.com/marttinroman/ai-vector-validation-suite/issues/23))
**Parent Epic:** EPIC-AVVS-22-two-tier-ci-gates (Two-Tier CI/CD Quality Gates & Repo Hygiene — [#22](https://github.com/marttinroman/ai-vector-validation-suite/issues/22))
**Related SRS Requirement:** `FR-014`
**Status:** Approved (Shift-Left Reviewed)

---

## Phase 0: Triage & Test Data Feasibility

### Triage Evaluation
- **Veto / Risk Trigger:** Risk Score = 9 (HIGH: New feature +3, Dynamic dataset +3, Explicit ACs +2, High priority +1) — Core CI product entrypoint
- **Triage Decision:** **Full Testing + Extended Edge Cases**

### Test Data Feasibility Check
| AC / Scenario | Precondition Needed | Data Obtainable? | Pattern | Notes |
| --- | --- | --- | --- | --- |
| AC1 (30–50 Golden Pass) | 35-case curated `datasets/golden_pr_gate_v1.json` | Yes | Generate (Golden PR Dataset) | Runs offline in `< 5s` locally, `< 5m` in CI |
| AC2 (Fail-Fast Short-Circuit) | Seeded IR/citation failure in PR dataset | Yes | Modify (Failing Case) | Flushes scorecard + exits `1` |
| AC3 (Dataset Size Cap) | 51-case dataset with `AVVS_PR_GOLDEN_MAX_CASES=50` | Yes | Generate (Oversized Fixture) | Fails dataset cap check |

---

## Step 1: Critical Analysis

### Business Context
- **Primary Persona:** Mateo Silva (Senior Agentic SDET) — gates every PR in `< 5 minutes` with automatic Step Summary scorecards
- **Secondary Persona:** Elena Vance (Director of Engineering) — inspects PR KPI summary before merge approval
- **Value Proposition & KPI Impact:** Connects Stage-1 deterministic + IR + 30–50 golden cases into a fast, zero-config PR Merge Gate.
- **Related User Journey:** Journey 1 (Happy Path), Steps 1–4 — Full PR Merge Gate execution

### Technical Context
- **Core Modules / Files:** `src/avvs/cli.py`, `datasets/golden_pr_gate_v1.json` (30–50 cases), `.github/workflows/eval.yml`
- **Runner API / CLI Surface:** CLI `python -m avvs.cli run --tier pr_gate` & `POST /api/evaluations` (`tier: "pr_gate"`)
- **Overall Complexity:** **Medium** — 30–50 case curation bounds, secret-free fork PR execution mode, `$GITHUB_STEP_SUMMARY` file appending, and POSIX exit codes.

### Inherited Epic Context (From `EPIC-AVVS-22-two-tier-ci-gates/feature-test-plan.md`)
- **Inherited Epic Risks Applicable to This Story:**
  - Fork PRs without LLM secrets failing unexpectedly (`EPIC-AVVS-22` Tech Risk 1).
  - Dataset size creeping past 50 cases and breaking `< 5 min` SLA (`EPIC-AVVS-22` Ambiguity 1 & Improvement 1).
- **Epic Refinement Guidance Applied:** Hard-fail dataset size validation if `len(cases) > pr_golden_max_cases` (`50`) or `< 30` on the official PR gate dataset.

---

## Step 2: Story Quality Analysis (Shift-Left Findings)

### Ambiguity Identified & Proposed Resolution
- **Ambiguity:** Behavior when `$GITHUB_STEP_SUMMARY` environment variable is unset during local developer CLI runs.
- **Recommended Resolution (Pre-Implementation):** Always write `artifacts/scorecard.{json,md,html}`; append to `$GITHUB_STEP_SUMMARY` if and only if the env var points to a valid path.

### Missing Information / Gap Identified
- **Gap:** Ensuring artifacts are still written to disk when the PR gate fails (`exit code 1`) so CI `if: always()` can upload them.
- **Recommended Addition:** Generate and flush `scorecard.*` and `triage-summary.md` *before* calling `sys.exit(1)`.

### Uncovered Edge Case Discovered During Shift-Left Review
- **Scenario:** Gate fails on case #12, crashes early before flushing `scorecard.md`, leaving reviewers with a red CI check and an empty GitHub Step Summary.
- **Expected Deterministic Behavior:** Scorecard and triage summary are always written prior to non-zero exit even in `fail_fast_on_deterministic` mode.
- **Criticality:** High — included below as **Scenario 4** and covered in Test Outlines.

### Testability Validation
- **Testable as Refined?** Yes — 100% deterministic offline testability via synthetic golden fixtures and mock transports (zero mandatory paid API calls in unit/PR tests).

---

## Step 3: Refined Acceptance Criteria

Read baseline scenarios in [story.md](story.md) alongside these shift-left refinements:
1. **Scenario 1 (Positive Happy Path):** Deterministic execution with exact input fixtures, schema-validated outputs, and POSIX exit code `0`.
2. **Scenario 2 (Negative Validation / Breach):** Exact error classification (`ValidationError` or canonical `FailureBucket`) with zero silent fallthrough.
3. **Scenario 3 (Boundary / Resilience):** Exact inclusive/exclusive threshold boundaries and graceful degradation when optional services are offline.
4. **Scenario 4 (Shift-Left Edge Case — Pre-Dev Alignment):** Gate fails on case #12, crashes early before flushing `scorecard.md`, leaving reviewers with a red CI check and an empty GitHub Step Summary. -> **Then:** Scorecard and triage summary are always written prior to non-zero exit even in `fail_fast_on_deterministic` mode.

---

## Step 4: Test Design

### Parametrization Matrix: PR Gate Dataset Size & Exit-Code Matrix

| case_count | seeded_failure | step_summary_env_set | expected_exit_code | artifacts_written |
| --- | --- | --- | --- | --- |
| `35` | `None` | `True` | `0` | `True (incl. Step Summary)` |
| `35` | `None` | `False` | `0` | `True (local artifacts only)` |
| `35` | `Stage-1 Citation Miss` | `True` | `1` | `True (judge skipped + summary flushed)` |
| `51` | `None` | `False` | `1` | `False (cap validation error)` |

---

### Test Outlines (`Should <BEHAVIOR> <CONDITION>`)

#### 1. **Should pass 35-case PR gate with zero external API keys and append scorecard to GITHUB_STEP_SUMMARY**

- **Related Scenario:** Scenario 1 (Positive Happy Path + Fork-Safe Execution)
- **Type:** Positive | **Priority:** Critical | **Test Level:** E2E CLI | **Parametrized:** Yes (Rows 1–2)

**Preconditions:**
- `datasets/golden_pr_gate_v1.json` (35 cases); `GITHUB_STEP_SUMMARY` pointed to temp file; external API keys unset.

**Test Steps:**
1. Invoke `python -m avvs.cli run --tier pr_gate --output-dir tmp_artifacts`.
2. Check exit code, elapsed time, output artifacts, and temp Step Summary file.

**Expected Result:**
- Exits `0` in `< 30s` (`<< 5 min` SLA); writes `scorecard.{json,md,html}` and populates `$GITHUB_STEP_SUMMARY`.

**Test Data:**
```json
{"tier": "pr_gate", "case_count": 35}
```

**Post-conditions:**
- No untracked state mutations outside temporary test directories (`tmp_path`); zero leaked credentials in logs or spans.

---

#### 2. **Should flush failing scorecard to disk and Step Summary before exiting non-zero on Stage-1 regression**

- **Related Scenario:** Scenario 2 & 4 (Fail-Fast Short-Circuit + Artifact Flush Guarantee)
- **Type:** Negative | **Priority:** Critical | **Test Level:** E2E CLI | **Parametrized:** Yes (Row 3)

**Preconditions:**
- Dataset containing a deterministic citation breach; `AVVS_FAIL_FAST_ON_DETERMINISTIC=true`.

**Test Steps:**
1. Run `python -m avvs.cli run --tier pr_gate`.
2. Verify exit code and inspect flushed `scorecard.json` / Step Summary.

**Expected Result:**
- Exits `1`, `judgeSkippedCount >= 1`, and `scorecard.md` is non-empty on disk and in `$GITHUB_STEP_SUMMARY`.

**Test Data:**
```json
{"fail_fast_on_deterministic": true}
```

**Post-conditions:**
- No untracked state mutations outside temporary test directories (`tmp_path`); zero leaked credentials in logs or spans.

---

#### 3. **Should reject PR golden dataset exceeding AVVS_PR_GOLDEN_MAX_CASES cap**

- **Related Scenario:** Scenario 3 (Boundary — Cost & Runtime Cap)
- **Type:** Boundary | **Priority:** High | **Test Level:** Unit | **Parametrized:** Yes (Row 4)

**Preconditions:**
- 51-case dataset with `pr_golden_max_cases = 50`.

**Test Steps:**
1. Validate PR dataset via `validate_pr_gate_dataset(dataset, max_cases=50)`.

**Expected Result:**
- Raises `ValueError` instructing engineer to keep PR gate `<= 50` cases and move overflow to nightly sweep.

**Test Data:**
```json
{"case_count": 51, "pr_golden_max_cases": 50}
```

**Post-conditions:**
- No untracked state mutations outside temporary test directories (`tmp_path`); zero leaked credentials in logs or spans.

---

## Step 5: QA Feedback Report (For PO & Dev Before Fase 6/7)

1. **Adopt Ambiguity Resolution:** Always write `artifacts/scorecard.{json,md,html}`; append to `$GITHUB_STEP_SUMMARY` if and only if the env var points to a valid path.
2. **Close Specification Gap:** Generate and flush `scorecard.*` and `triage-summary.md` *before* calling `sys.exit(1)`.
3. **Guard Shift-Left Edge Case in Implementation:** Scorecard and triage summary are always written prior to non-zero exit even in `fail_fast_on_deterministic` mode.
