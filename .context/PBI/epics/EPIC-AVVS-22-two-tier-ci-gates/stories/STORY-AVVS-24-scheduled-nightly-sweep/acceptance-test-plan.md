# Acceptance Test Plan: STORY-AVVS-24-scheduled-nightly-sweep — Wire scheduled Nightly / Pre-Release Sweep for pass^k and adversarial suites

**Date:** 2026-12-30
**QA Engineer:** AI-TestOps Shift-Left QA
**Story Tracker Key:** AVVS-24 ([GitHub Issue #24](https://github.com/marttinroman/ai-vector-validation-suite/issues/24))
**Parent Epic:** EPIC-AVVS-22-two-tier-ci-gates (Two-Tier CI/CD Quality Gates & Repo Hygiene — [#22](https://github.com/marttinroman/ai-vector-validation-suite/issues/22))
**Related SRS Requirement:** `FR-015`
**Status:** Approved (Shift-Left Reviewed)

---

## Phase 0: Triage & Test Data Feasibility

### Triage Evaluation
- **Veto / Risk Trigger:** REQUIRE Veto — Cumulative financial/token budget circuit-breaker (`max_run_cost_usd`) + Nightly security gate orchestration
- **Triage Decision:** **Full Testing**

### Test Data Feasibility Check
| AC / Scenario | Precondition Needed | Data Obtainable? | Pattern | Notes |
| --- | --- | --- | --- | --- |
| AC1 (Full Nightly Sweep) | Offline nightly fixture (`pass^3` + OWASP + guardrail delta) | Yes | Generate (Nightly Fixture) | Completes with `asr_delta` populated |
| AC2 (Budget Circuit Breaker) | 10 cases costing `$0.10` each with `max_cost_usd = 0.35` | Yes | Generate (Cost Simulation) | Halts after case 4 (`$0.40 > $0.35`) |
| AC3 (Workflow YAML Trigger Guard) | `.github/workflows/eval.yml` | Yes | Discover (Repo File) | Parsed with `PyYAML` |

---

## Step 1: Critical Analysis

### Business Context
- **Primary Persona:** Mateo Silva (Senior Agentic SDET) — schedules heavy `pass^k` and OWASP red-team sweeps safely overnight
- **Secondary Persona:** Elena Vance (Director of Engineering) — controls monthly judge/red-team API spend via hard cost caps
- **Value Proposition & KPI Impact:** Executes deep consistency and adversarial security validation daily with hard cost and wall-clock circuit breakers.
- **Related User Journey:** Journey 3 (Step 1) — Scheduled Nightly Execution under bounded budgets

### Technical Context
- **Core Modules / Files:** `.github/workflows/eval.yml` (`nightly-sweep`), `src/avvs/cli.py` (`--tier nightly`), `src/avvs/config.py` (`nightly_max_cost_usd`)
- **Runner API / CLI Surface:** CLI `python -m avvs.cli run --tier nightly` & `POST /api/evaluations` (`tier: "nightly"`)
- **Overall Complexity:** **Medium** — Cumulative USD cost tracking mid-sweep, partial artifact preservation on budget abort, and workflow YAML `if: always()` verification.

### Inherited Epic Context (From `EPIC-AVVS-22-two-tier-ci-gates/feature-test-plan.md`)
- **Inherited Epic Risks Applicable to This Story:**
  - Failed nightly sweep skipping artifact upload if `if: always()` is missing (`EPIC-AVVS-22` Tech Risk 2).
- **Epic Refinement Guidance Applied:** Add `nightly_max_cost_usd: float = 5.00` default ceiling to `AVVSSettings`.

---

## Step 2: Story Quality Analysis (Shift-Left Findings)

### Ambiguity Identified & Proposed Resolution
- **Ambiguity:** Exit code when nightly sweep aborts due to `nightly_max_cost_usd` exhaustion vs functional regression.
- **Recommended Resolution (Pre-Implementation):** Exit non-zero (`exit code 2` or `1` with `BUDGET_EXCEEDED` banner in scorecard/triage) while preserving all completed `CaseResult`s.

### Missing Information / Gap Identified
- **Gap:** Automated regression check on `.github/workflows/eval.yml` triggers and `if: always()` artifact steps.
- **Recommended Addition:** Parse `.github/workflows/eval.yml` with `PyYAML` in unit tests to assert `nightly-sweep` never triggers on `pull_request` and includes `if: always()` on artifact upload.

### Uncovered Edge Case Discovered During Shift-Left Review
- **Scenario:** Single expensive multi-turn case pushes `cumulative_cost_usd` from `$4.90` to `$5.15` past `max_cost_usd = $5.00` — loop must check budget *after each case* and record exact skipped count.
- **Expected Deterministic Behavior:** Circuit breaker halts immediately before the next case, records `budget_aborted = True` and `skipped_cases_count`, and flushes partial scorecard.
- **Criticality:** High — included below as **Scenario 4** and covered in Test Outlines.

### Testability Validation
- **Testable as Refined?** Yes — 100% deterministic offline testability via synthetic golden fixtures and mock transports (zero mandatory paid API calls in unit/PR tests).

---

## Step 3: Refined Acceptance Criteria

Read baseline scenarios in [story.md](story.md) alongside these shift-left refinements:
1. **Scenario 1 (Positive Happy Path):** Deterministic execution with exact input fixtures, schema-validated outputs, and POSIX exit code `0`.
2. **Scenario 2 (Negative Validation / Breach):** Exact error classification (`ValidationError` or canonical `FailureBucket`) with zero silent fallthrough.
3. **Scenario 3 (Boundary / Resilience):** Exact inclusive/exclusive threshold boundaries and graceful degradation when optional services are offline.
4. **Scenario 4 (Shift-Left Edge Case — Pre-Dev Alignment):** Single expensive multi-turn case pushes `cumulative_cost_usd` from `$4.90` to `$5.15` past `max_cost_usd = $5.00` — loop must check budget *after each case* and record exact skipped count. -> **Then:** Circuit breaker halts immediately before the next case, records `budget_aborted = True` and `skipped_cases_count`, and flushes partial scorecard.

---

## Step 4: Test Design

### Parametrization Matrix: Nightly Cost-Cap Circuit Breaker Matrix

| total_cases | cost_per_case_usd | max_cost_usd | expected_executed | budget_aborted | exit_nonzero |
| --- | --- | --- | --- | --- | --- |
| `10` | `0.10` | `5.00` | `10` | `False` | `False` |
| `10` | `0.10` | `0.35` | `4` | `True` | `True` |
| `5` | `0.00` | `0.00` | `5` | `False` | `False` |

---

### Test Outlines (`Should <BEHAVIOR> <CONDITION>`)

#### 1. **Should execute pass^k, OWASP red-team, and guardrail delta suites in nightly tier and emit complete scorecard**

- **Related Scenario:** Scenario 1 (Positive Happy Path)
- **Type:** Positive | **Priority:** High | **Test Level:** E2E CLI | **Parametrized:** Yes (Row 1)

**Preconditions:**
- Offline nightly fixtures active; `max_cost_usd = 5.00`.

**Test Steps:**
1. Run `python -m avvs.cli run --tier nightly --output-dir tmp_nightly`.

**Expected Result:**
- Exits `0`, `scorecard.json` includes numeric `asr_delta` (not `None`), and nightly report artifacts exist.

**Test Data:**
```json
{"tier": "nightly", "max_cost_usd": 5.0}
```

**Post-conditions:**
- No untracked state mutations outside temporary test directories (`tmp_path`); zero leaked credentials in logs or spans.

---

#### 2. **Should halt remaining nightly cases, preserve partial artifacts, and exit non-zero when cumulative cost exceeds cap**

- **Related Scenario:** Scenario 2 & 4 (Budget Circuit Breaker)
- **Type:** Boundary | **Priority:** Critical | **Test Level:** Integration | **Parametrized:** Yes (Row 2)

**Preconditions:**
- 10 cases at `$0.10`/case with `max_cost_usd = 0.35`.

**Test Steps:**
1. Execute nightly runner with simulated `$0.10`/case cost.

**Expected Result:**
- Stops after 4th case (`$0.40 > $0.35`), leaves 6 cases unexecuted, writes partial `scorecard.json`, and returns non-zero exit code.

**Test Data:**
```json
{"cost_per_case": 0.10, "max_cost_usd": 0.35}
```

**Post-conditions:**
- No untracked state mutations outside temporary test directories (`tmp_path`); zero leaked credentials in logs or spans.

---

#### 3. **Should verify eval.yml isolates nightly-sweep from pull_request events and uploads artifacts with if always**

- **Related Scenario:** Scenario 3 (CI Workflow Contract Check)
- **Type:** Positive | **Priority:** High | **Test Level:** Unit (YAML Contract) | **Parametrized:** No

**Preconditions:**
- `.github/workflows/eval.yml` loaded via `yaml.safe_load`.

**Test Steps:**
1. Inspect `jobs["nightly-sweep"]["if"]` and artifact upload step conditions.

**Expected Result:**
- `nightly-sweep` `if` excludes `pull_request` and artifact upload uses `always()`.

**Test Data:**
```json
{"workflow": ".github/workflows/eval.yml"}
```

**Post-conditions:**
- No untracked state mutations outside temporary test directories (`tmp_path`); zero leaked credentials in logs or spans.

---

## Step 5: QA Feedback Report (For PO & Dev Before Fase 6/7)

1. **Adopt Ambiguity Resolution:** Exit non-zero (`exit code 2` or `1` with `BUDGET_EXCEEDED` banner in scorecard/triage) while preserving all completed `CaseResult`s.
2. **Close Specification Gap:** Parse `.github/workflows/eval.yml` with `PyYAML` in unit tests to assert `nightly-sweep` never triggers on `pull_request` and includes `if: always()` on artifact upload.
3. **Guard Shift-Left Edge Case in Implementation:** Circuit breaker halts immediately before the next case, records `budget_aborted = True` and `skipped_cases_count`, and flushes partial scorecard.
