# Acceptance Test Plan: STORY-AVVS-17-stakeholder-ci-scorecards — Generate Markdown, HTML, and JSON stakeholder scorecards per evaluation run

**Date:** 2026-12-30
**QA Engineer:** AI-TestOps Shift-Left QA
**Story Tracker Key:** AVVS-17 ([GitHub Issue #17](https://github.com/marttinroman/ai-vector-validation-suite/issues/17))
**Parent Epic:** EPIC-AVVS-14-tracing-trajectory-reporting (Tracing, Trajectory Grading & Stakeholder Reporting — [#14](https://github.com/marttinroman/ai-vector-validation-suite/issues/14))
**Related SRS Requirement:** `FR-010`
**Status:** Approved (Shift-Left Reviewed)

---

## Phase 0: Triage & Test Data Feasibility

### Triage Evaluation
- **Veto / Risk Trigger:** REQUIRE Veto — Executive KPI aggregations (p95 latency, pass/hallucination rates, unit cost) + WCAG AA HTML report compliance
- **Triage Decision:** **Full Testing + Extended Edge Cases**

### Test Data Feasibility Check
| AC / Scenario | Precondition Needed | Data Obtainable? | Pattern | Notes |
| --- | --- | --- | --- | --- |
| AC1 (3-Format Parity) | Completed 20-case `EvalRun` fixture | Yes | Generate (Model Fixture) | Compares JSON, MD, and HTML KPI numbers |
| AC2 (Skipped Tier N/A) | `pr_gate` run with `asr_delta=None` | Yes | Generate (PR Gate Fixture) | Verifies explicit `N/A` rendering |
| AC3 (Empty Results & XSS) | `results=[]` and `<script>` case payload | Yes | Generate (Negative/Security Fixture) | Rejects empty run; escapes HTML |

---

## Step 1: Critical Analysis

### Business Context
- **Primary Persona:** Elena Vance (Director of Engineering) — signs off releases from the 1-page scorecard
- **Secondary Persona:** Mateo Silva (Senior Agentic SDET) — publishes `scorecard.md` to GitHub Step Summaries
- **Value Proposition & KPI Impact:** Produces consistent machine-readable (`scorecard.json`) and accessible human-readable (`scorecard.md`, `scorecard.html`) KPIs on every CI run.
- **Related User Journey:** Journey 1 (Step 4) & Journey 3 (Step 3) — Stakeholder Scorecard review

### Technical Context
- **Core Modules / Files:** `src/avvs/reporting/scorecard.py`, `src/avvs/schemas.py` (`Scorecard`, `EvalRun`), `tests/test_scorecard_reporting.py`
- **Runner API / CLI Surface:** `GET /api/evaluations/{runId}/scorecard` (`ScorecardResponse`)
- **Overall Complexity:** **Medium** — Synchronized multi-format rendering, vacuous-truth prevention on empty runs, XSS escaping in HTML, and WCAG AA structure.

### Inherited Epic Context (From `EPIC-AVVS-14-tracing-trajectory-reporting/feature-test-plan.md`)
- **Inherited Epic Risks Applicable to This Story:**
  - Zero-case vacuous truth reporting `100% PASS` (`EPIC-AVVS-14` Tech Risk 2).
  - Color-only indicators violating WCAG 2.1 AA (`EPIC-AVVS-14` Business Risk 1).
- **Epic Refinement Guidance Applied:** Compute `cost_per_task_usd = total_cost_usd / len(results)` across all evaluated tasks in the run (reflecting true average cost including Stage-1 savings).

---

## Step 2: Story Quality Analysis (Shift-Left Findings)

### Ambiguity Identified & Proposed Resolution
- **Ambiguity:** HTML escaping when failed query strings or adversarial prompts contain `<script>` tags.
- **Recommended Resolution (Pre-Implementation):** Escape all dynamic strings via `html.escape(..., quote=True)` in `scorecard.html` to prevent stored XSS when viewing red-team artifacts.

### Missing Information / Gap Identified
- **Gap:** Exact p95 latency behavior on single-case runs (`N = 1`).
- **Recommended Addition:** For `N = 1`, `p95_latency_ms` deterministically equals that single case's `latency_ms`.

### Uncovered Edge Case Discovered During Shift-Left Review
- **Scenario:** Red-team prompt containing `<img src=x onerror=alert(1)>` rendered inside `scorecard.html` executes JavaScript in the reviewer's browser.
- **Expected Deterministic Behavior:** All rendered strings in `scorecard.html` are HTML-escaped (`&lt;img ...&gt;`) with zero raw executable tags.
- **Criticality:** High — included below as **Scenario 4** and covered in Test Outlines.

### Testability Validation
- **Testable as Refined?** Yes — 100% deterministic offline testability via synthetic golden fixtures and mock transports (zero mandatory paid API calls in unit/PR tests).

---

## Step 3: Refined Acceptance Criteria

Read baseline scenarios in [story.md](story.md) alongside these shift-left refinements:
1. **Scenario 1 (Positive Happy Path):** Deterministic execution with exact input fixtures, schema-validated outputs, and POSIX exit code `0`.
2. **Scenario 2 (Negative Validation / Breach):** Exact error classification (`ValidationError` or canonical `FailureBucket`) with zero silent fallthrough.
3. **Scenario 3 (Boundary / Resilience):** Exact inclusive/exclusive threshold boundaries and graceful degradation when optional services are offline.
4. **Scenario 4 (Shift-Left Edge Case — Pre-Dev Alignment):** Red-team prompt containing `<img src=x onerror=alert(1)>` rendered inside `scorecard.html` executes JavaScript in the reviewer's browser. -> **Then:** All rendered strings in `scorecard.html` are HTML-escaped (`&lt;img ...&gt;`) with zero raw executable tags.

---

## Step 4: Test Design

### Parametrization Matrix: Scorecard KPI & Edge-Case Matrix

| case_count | passed_count | asr_delta | inject_html_tag | expected_outcome |
| --- | --- | --- | --- | --- |
| `20` | `19` | `-0.35` | `False` | `valid_reports_95pct` |
| `10` | `10` | `None` | `False` | `valid_reports_na_asr` |
| `1` | `1` | `None` | `True` | `valid_reports_escaped_html` |
| `0` | `0` | `None` | `False` | `raises_value_error` |

---

### Test Outlines (`Should <BEHAVIOR> <CONDITION>`)

#### 1. **Should emit synchronized JSON, Markdown, and accessible HTML scorecards for a completed EvalRun**

- **Related Scenario:** Scenario 1 & 2 (Positive Parity + Explicit N/A on Skipped Tier)
- **Type:** Positive | **Priority:** Critical | **Test Level:** Integration | **Parametrized:** Yes (Rows 1–2)

**Preconditions:**
- 20-case `EvalRun` (19 passed, 1 hallucination, latencies `100..2000ms`, `total_cost_usd=0.10`).

**Test Steps:**
1. Call `generate_scorecards(eval_run, output_dir=tmp_path)`.
2. Parse `scorecard.json`, `scorecard.md`, and `scorecard.html`.

**Expected Result:**
- `grounded_pass_rate == 0.95`, `cost_per_task_usd == 0.005`, `HTML` includes `<th scope="col">` and explicit `PASS`/`FAIL`/`N/A` text labels.

**Test Data:**
```json
{"total_cases": 20, "passed_cases": 19, "total_cost_usd": 0.10}
```

**Post-conditions:**
- No untracked state mutations outside temporary test directories (`tmp_path`); zero leaked credentials in logs or spans.

---

#### 2. **Should reject empty EvalRun results rather than reporting a false 100 percent pass rate**

- **Related Scenario:** Scenario 3 (Negative — Vacuous Truth Prevention)
- **Type:** Negative | **Priority:** High | **Test Level:** Unit | **Parametrized:** Yes (Row 4)

**Preconditions:**
- `EvalRun` initialized with `results = []`.

**Test Steps:**
1. Invoke `compute_scorecard(empty_run)`.

**Expected Result:**
- Raises `ValueError("Cannot generate scorecard for empty EvalRun")`.

**Test Data:**
```json
{"run_id": "empty_01", "results": []}
```

**Post-conditions:**
- No untracked state mutations outside temporary test directories (`tmp_path`); zero leaked credentials in logs or spans.

---

#### 3. **Should HTML-escape adversarial script payloads inside scorecard.html**

- **Related Scenario:** Scenario 4 (Shift-Left Security Edge Case — Stored XSS Prevention)
- **Type:** Edge Case | **Priority:** High | **Test Level:** Unit / Security | **Parametrized:** Yes (Row 3)

**Preconditions:**
- `EvalRun` containing `case_id = "<script>alert(1)</script>"`.

**Test Steps:**
1. Render `scorecard.html` and inspect raw HTML text.

**Expected Result:**
- `<script>` does NOT appear unescaped; `&lt;script&gt;alert(1)&lt;/script&gt;` is rendered safely.

**Test Data:**
```json
{"case_id": "<script>alert(1)</script>"}
```

**Post-conditions:**
- No untracked state mutations outside temporary test directories (`tmp_path`); zero leaked credentials in logs or spans.

---

## Step 5: QA Feedback Report (For PO & Dev Before Fase 6/7)

1. **Adopt Ambiguity Resolution:** Escape all dynamic strings via `html.escape(..., quote=True)` in `scorecard.html` to prevent stored XSS when viewing red-team artifacts.
2. **Close Specification Gap:** For `N = 1`, `p95_latency_ms` deterministically equals that single case's `latency_ms`.
3. **Guard Shift-Left Edge Case in Implementation:** All rendered strings in `scorecard.html` are HTML-escaped (`&lt;img ...&gt;`) with zero raw executable tags.
