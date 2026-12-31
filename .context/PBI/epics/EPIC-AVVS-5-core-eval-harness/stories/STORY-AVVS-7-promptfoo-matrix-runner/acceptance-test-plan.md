# Acceptance Test Plan: STORY-AVVS-7-promptfoo-matrix-runner — Execute declarative Promptfoo YAML prompt and model matrices

**Date:** 2026-12-30
**QA Engineer:** AI-TestOps Shift-Left QA
**Story Tracker Key:** AVVS-7 ([GitHub Issue #7](https://github.com/marttinroman/ai-vector-validation-suite/issues/7))
**Parent Epic:** EPIC-AVVS-5-core-eval-harness (Core Offline LLM & RAG Evaluation Harness — [#5](https://github.com/marttinroman/ai-vector-validation-suite/issues/5))
**Related SRS Requirement:** `FR-002`
**Status:** Approved (Shift-Left Reviewed)

---

## Phase 0: Triage & Test Data Feasibility

### Triage Evaluation
- **Veto / Risk Trigger:** REQUIRE Veto — External model provider matrix integration + before/after regression diff calculations
- **Triage Decision:** **Full Testing**

### Test Data Feasibility Check
| AC / Scenario | Precondition Needed | Data Obtainable? | Pattern | Notes |
| --- | --- | --- | --- | --- |
| AC1 (Matrix Diff) | 2 prompt variants + baseline JSON | Yes | Generate (Local Echo Provider) | Uses Promptfoo built-in `echo` provider offline |
| AC2 (Invalid YAML) | YAML missing `prompts` or `tests` | Yes | Generate (Malformed YAML) | Temp fixture file in `tmp_path` |
| AC3 (Cell Timeout) | Simulated timed-out provider cell | Yes | Modify (Mock Result Payload) | Injected timeout error in 1 of 4 matrix cells |

---

## Step 1: Critical Analysis

### Business Context
- **Primary Persona:** Mateo Silva (Senior Agentic SDET) — wires declarative YAML prompt comparisons into PR checks
- **Secondary Persona:** Priya Nair (AI Engineer) — compares prompt v1 vs prompt v2 regressions quickly
- **Value Proposition & KPI Impact:** Delivers zero-boilerplate YAML prompt/model A/B matrix comparisons with PR-ready Markdown diff tables.
- **Related User Journey:** Journey 1 (Happy Path), Steps 3 & 4 — Promptfoo matrix evaluation and PR diff review

### Technical Context
- **Core Modules / Files:** `promptfooconfig.yaml`, `src/avvs/evaluators/promptfoo_runner.py` (or `cli/` helper), baseline diff formatter
- **Runner API / CLI Surface:** `POST /api/evaluations` (`runner: "promptfoo" | "hybrid"`)
- **Overall Complexity:** **Medium** — YAML schema pre-flight validation, subprocess/CLI result parsing, and cell-level timeout isolation.

### Inherited Epic Context (From `EPIC-AVVS-5-core-eval-harness/feature-test-plan.md`)
- **Inherited Epic Risks Applicable to This Story:**
  - Provider timeout corrupting entire matrix output (`EPIC-AVVS-5` Integration Risk 1).
- **Epic Refinement Guidance Applied:** Ensure YAML pre-flight validation runs strictly offline before invoking any provider CLI.

---

## Step 2: Story Quality Analysis (Shift-Left Findings)

### Ambiguity Identified & Proposed Resolution
- **Ambiguity:** How `baseline_ref` is supplied when no previous Promptfoo JSON artifact exists on a brand-new prompt.
- **Recommended Resolution (Pre-Implementation):** Allow `baseline_path: Path | None = None`; when `None`, render standalone matrix pass rates with `delta: "N/A (initial baseline)"`.

### Missing Information / Gap Identified
- **Gap:** Exact required keys validated in `promptfooconfig.yaml` before launching CLI.
- **Recommended Addition:** Enforce non-empty `prompts` (`list[str]`), `providers` (`list`), and `tests` (`list[dict]`).

### Uncovered Edge Case Discovered During Shift-Left Review
- **Scenario:** Prompt template references an undeclared variable `{{missing_var}}` absent from a test row's `vars` block.
- **Expected Deterministic Behavior:** Pre-flight validator detects unresolved `{{var}}` placeholders against `tests[*].vars` and fails fast before paid provider calls.
- **Criticality:** High — included below as **Scenario 4** and covered in Test Outlines.

### Testability Validation
- **Testable as Refined?** Yes — 100% deterministic offline testability via synthetic golden fixtures and mock transports (zero mandatory paid API calls in unit/PR tests).

---

## Step 3: Refined Acceptance Criteria

Read baseline scenarios in [story.md](story.md) alongside these shift-left refinements:
1. **Scenario 1 (Positive Happy Path):** Deterministic execution with exact input fixtures, schema-validated outputs, and POSIX exit code `0`.
2. **Scenario 2 (Negative Validation / Breach):** Exact error classification (`ValidationError` or canonical `FailureBucket`) with zero silent fallthrough.
3. **Scenario 3 (Boundary / Resilience):** Exact inclusive/exclusive threshold boundaries and graceful degradation when optional services are offline.
4. **Scenario 4 (Shift-Left Edge Case — Pre-Dev Alignment):** Prompt template references an undeclared variable `{{missing_var}}` absent from a test row's `vars` block. -> **Then:** Pre-flight validator detects unresolved `{{var}}` placeholders against `tests[*].vars` and fails fast before paid provider calls.

---

## Step 4: Test Design

### Parametrization Matrix: YAML Config Pre-Flight Validation Matrix

| yaml_defect | expected_valid | error_code |
| --- | --- | --- |
| `valid_echo_matrix` | `True` | `None` |
| `missing_prompts_key` | `False` | `MISSING_PROMPTS` |
| `empty_tests_array` | `False` | `EMPTY_TESTS` |
| `undeclared_template_var` | `False` | `UNDECLARED_VAR` |

---

### Test Outlines (`Should <BEHAVIOR> <CONDITION>`)

#### 1. **Should generate Markdown and JSON matrix diff table when comparing two prompt variants against baseline**

- **Related Scenario:** Scenario 1 (Positive Happy Path)
- **Type:** Positive | **Priority:** High | **Test Level:** Integration | **Parametrized:** Yes (Row 1)

**Preconditions:**
- Valid `promptfooconfig.yaml` with 2 prompts using offline `echo` provider and baseline JSON fixture.

**Test Steps:**
1. Run `validate_and_diff_promptfoo(config_path, baseline_path)`.
2. Inspect returned JSON summary and rendered GFM Markdown table.

**Expected Result:**
- Markdown table contains columns `Prompt Variant`, `Pass Rate`, `Baseline`, `Delta`, and `p95 Latency`; exit code `0`.

**Test Data:**
```json
{"prompts": ["Prompt A: {{query}}", "Prompt B: {{query}}"], "providers": [{"id": "echo"}]}
```

**Post-conditions:**
- No untracked state mutations outside temporary test directories (`tmp_path`); zero leaked credentials in logs or spans.

---

#### 2. **Should abort pre-flight validation when promptfooconfig.yaml omits required keys or template variables**

- **Related Scenario:** Scenario 2 & 4 (Negative / Shift-Left Edge Case)
- **Type:** Negative | **Priority:** High | **Test Level:** Unit | **Parametrized:** Yes (Rows 2–4)

**Preconditions:**
- Malformed YAML written to `tmp_path`.

**Test Steps:**
1. Call `validate_promptfoo_config(bad_yaml_path)`.
2. Verify error code and zero subprocess/provider calls.

**Expected Result:**
- Raises `ConfigValidationError` with exact offending field/placeholder; zero network calls.

**Test Data:**
```json
{"prompts": ["Context: {{context}} Q: {{typo_var}}"], "tests": [{"vars": {"context": "c", "query": "q"}}]}
```

**Post-conditions:**
- No untracked state mutations outside temporary test directories (`tmp_path`); zero leaked credentials in logs or spans.

---

#### 3. **Should isolate single provider timeout cell without corrupting remaining matrix results**

- **Related Scenario:** Scenario 3 (Boundary / Fault Isolation)
- **Type:** Boundary | **Priority:** Medium | **Test Level:** Unit | **Parametrized:** No

**Preconditions:**
- 4-cell matrix result payload where cell `(Prompt B, Provider 2)` timed out.

**Test Steps:**
1. Pass partial-timeout matrix result into `build_matrix_diff()`.
2. Verify cell status classification.

**Expected Result:**
- 3 valid cells report exact pass/delta metrics; timed-out cell renders `TIMEOUT (tool_timeout)` and sets overall gate failed.

**Test Data:**
```json
{"cell_status": ["PASS", "PASS", "PASS", "TIMEOUT"]}
```

**Post-conditions:**
- No untracked state mutations outside temporary test directories (`tmp_path`); zero leaked credentials in logs or spans.

---

## Step 5: QA Feedback Report (For PO & Dev Before Fase 6/7)

1. **Adopt Ambiguity Resolution:** Allow `baseline_path: Path | None = None`; when `None`, render standalone matrix pass rates with `delta: "N/A (initial baseline)"`.
2. **Close Specification Gap:** Enforce non-empty `prompts` (`list[str]`), `providers` (`list`), and `tests` (`list[dict]`).
3. **Guard Shift-Left Edge Case in Implementation:** Pre-flight validator detects unresolved `{{var}}` placeholders against `tests[*].vars` and fails fast before paid provider calls.
