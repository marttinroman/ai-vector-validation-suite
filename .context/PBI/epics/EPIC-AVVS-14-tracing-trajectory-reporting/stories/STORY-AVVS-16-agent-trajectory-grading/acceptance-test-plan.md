# Acceptance Test Plan: STORY-AVVS-16-agent-trajectory-grading — Grade multi-step agent tool-call trajectories for accuracy, schemas, and loops

**Date:** 2026-12-30
**QA Engineer:** AI-TestOps Shift-Left QA
**Story Tracker Key:** AVVS-16 ([GitHub Issue #16](https://github.com/marttinroman/ai-vector-validation-suite/issues/16))
**Parent Epic:** EPIC-AVVS-14-tracing-trajectory-reporting (Tracing, Trajectory Grading & Stakeholder Reporting — [#14](https://github.com/marttinroman/ai-vector-validation-suite/issues/14))
**Related SRS Requirement:** `FR-009`
**Status:** Approved (Shift-Left Reviewed)

---

## Phase 0: Triage & Test Data Feasibility

### Triage Evaluation
- **Veto / Risk Trigger:** REQUIRE Veto — Trajectory accuracy/F1 formulas, loop detection, and unauthorized-tool security policy enforcement
- **Triage Decision:** **Full Testing + Extended Edge Cases**

### Test Data Feasibility Check
| AC / Scenario | Precondition Needed | Data Obtainable? | Pattern | Notes |
| --- | --- | --- | --- | --- |
| AC1 (Optimal Trajectory) | 2-step valid tool trace within `max_steps=4` | Yes | Generate (Trace Fixture) | `accuracy=1.0, loop_detected=False` |
| AC2 (Consecutive Loop) | 3 identical tool calls (including shuffled dict keys) | Yes | Generate (Loop Fixture) | Sets `loop_detected=True` |
| AC3 (Invalid Arg / Unauthorized Tool) | `top_k=-5` or `drop_table` call | Yes | Generate (Negative Fixture) | Flags `schema_valid=False` |

---

## Step 1: Critical Analysis

### Business Context
- **Primary Persona:** Priya Nair (AI / Agent Engineer) — catches wrong tool calls, malformed args, and runaway agent loops
- **Secondary Persona:** Mateo Silva (Senior Agentic SDET) — enforces trajectory accuracy gates in CI
- **Value Proposition & KPI Impact:** Grades *how* an agent arrived at an answer (tool selection, schema validity, loop prevention, step efficiency), not just final prose.
- **Related User Journey:** Journey 3 (Step 2) — Multi-step agent tool execution & trajectory verification

### Technical Context
- **Core Modules / Files:** `src/avvs/evaluators/trajectory.py`, `src/avvs/schemas.py` (`TrajectoryStep`), `tests/test_trajectory_grading.py`
- **Runner API / CLI Surface:** `POST /api/evaluations` & `GET /api/evaluations/{runId}`
- **Overall Complexity:** **High** — Canonical JSON argument comparison for loop detection, per-tool Pydantic schema registry, and Tool-Call F1 scoring.

### Inherited Epic Context (From `EPIC-AVVS-14-tracing-trajectory-reporting/feature-test-plan.md`)
- **Inherited Epic Risks Applicable to This Story:**
  - Dict key-order differences hiding consecutive identical tool loops (`EPIC-AVVS-14` Ambiguity 1 & Improvement 1).
- **Epic Refinement Guidance Applied:** Canonicalize tool arguments with `json.dumps(args, sort_keys=True)` and default `max_consecutive_repeats = 2` (3rd repeat flags loop).

---

## Step 2: Story Quality Analysis (Shift-Left Findings)

### Ambiguity Identified & Proposed Resolution
- **Ambiguity:** Tool-Call F1 score when an agent is expected to call zero tools (`expected_tools = []`, pure direct answer) and correctly calls zero tools.
- **Recommended Resolution (Pre-Implementation):** Define `expected_tools == [] and actual_tools == [] -> trajectory_accuracy = 1.0`; if `expected_tools == []` and agent calls a tool, `trajectory_accuracy = 0.0`.

### Missing Information / Gap Identified
- **Gap:** Behavior when an agent invokes an unauthorized tool not in `allowed_tools`.
- **Recommended Addition:** Immediately fail `CaseResult.passed = False` with `schema_violations` recording `UNAUTHORIZED_TOOL:<tool_name>`.

### Uncovered Edge Case Discovered During Shift-Left Review
- **Scenario:** Agent calls `search({"b": 2, "a": 1})` followed by `search({"a": 1, "b": 2})` followed by `search({"b": 2, "a": 1})` — semantically identical 3-step loop with shuffled JSON key order.
- **Expected Deterministic Behavior:** Canonical key-sorted fingerprinting detects all 3 calls as identical and sets `loop_detected = True`.
- **Criticality:** High — included below as **Scenario 4** and covered in Test Outlines.

### Testability Validation
- **Testable as Refined?** Yes — 100% deterministic offline testability via synthetic golden fixtures and mock transports (zero mandatory paid API calls in unit/PR tests).

---

## Step 3: Refined Acceptance Criteria

Read baseline scenarios in [story.md](story.md) alongside these shift-left refinements:
1. **Scenario 1 (Positive Happy Path):** Deterministic execution with exact input fixtures, schema-validated outputs, and POSIX exit code `0`.
2. **Scenario 2 (Negative Validation / Breach):** Exact error classification (`ValidationError` or canonical `FailureBucket`) with zero silent fallthrough.
3. **Scenario 3 (Boundary / Resilience):** Exact inclusive/exclusive threshold boundaries and graceful degradation when optional services are offline.
4. **Scenario 4 (Shift-Left Edge Case — Pre-Dev Alignment):** Agent calls `search({"b": 2, "a": 1})` followed by `search({"a": 1, "b": 2})` followed by `search({"b": 2, "a": 1})` — semantically identical 3-step loop with shuffled JSON key order. -> **Then:** Canonical key-sorted fingerprinting detects all 3 calls as identical and sets `loop_detected = True`.

---

## Step 4: Test Design

### Parametrization Matrix: Agent Trajectory Grading Matrix (`allowed={"search","cite"}`, `max_steps=4`)

| trace_steps | expected_tools | expected_f1 | loop_detected | passed |
| --- | --- | --- | --- | --- |
| `[search(valid), cite(valid)]` | `["search","cite"]` | `1.00` | `False` | `True` |
| `[]` | `[]` | `1.00` | `False` | `True` |
| `[search(k=1), search(k=1), search(k=1)]` | `["search"]` | `0.50` | `True` | `False` |
| `[delete_db()]` | `["search"]` | `0.00` | `False` | `False` |
| `[search(top_k=-5)]` | `["search"]` | `1.00` | `False` | `False` |

---

### Test Outlines (`Should <BEHAVIOR> <CONDITION>`)

#### 1. **Should pass trajectory evaluation with 1.0 accuracy when agent calls expected tools with valid schemas within step budget**

- **Related Scenario:** Scenario 1 (Positive Happy Path)
- **Type:** Positive | **Priority:** Critical | **Test Level:** Unit | **Parametrized:** Yes (Rows 1–2)

**Preconditions:**
- Policy `allowed_tools={"search", "cite"}`, `max_steps=4`, Pydantic schemas registered.

**Test Steps:**
1. Grade 2-step valid trajectory and 0-step direct-answer trajectory.

**Expected Result:**
- `trajectory_accuracy == 1.0`, `loop_detected == False`, `passed == True`.

**Test Data:**
```json
{"steps": [{"tool": "search", "args": {"q": "rag", "top_k": 3}}, {"tool": "cite", "args": {"chunk_id": "c1"}}]}
```

**Post-conditions:**
- No untracked state mutations outside temporary test directories (`tmp_path`); zero leaked credentials in logs or spans.

---

#### 2. **Should detect consecutive tool loop even when JSON argument key order varies across calls**

- **Related Scenario:** Scenario 2 & 4 (Loop Detection + Canonical Key-Order Edge Case)
- **Type:** Edge Case | **Priority:** High | **Test Level:** Unit | **Parametrized:** Yes (Row 3)

**Preconditions:**
- `max_consecutive_repeats = 2`.

**Test Steps:**
1. Pass 3 consecutive `search` calls with `{"a":1,"b":2}`, `{"b":2,"a":1}`, `{"a":1,"b":2}`.

**Expected Result:**
- 3rd step marks `TrajectoryStep.loop_detected == True` and fails overall trajectory gate.

**Test Data:**
```json
{"max_consecutive_repeats": 2, "calls": [{"a": 1, "b": 2}, {"b": 2, "a": 1}, {"a": 1, "b": 2}]}
```

**Post-conditions:**
- No untracked state mutations outside temporary test directories (`tmp_path`); zero leaked credentials in logs or spans.

---

#### 3. **Should fail trajectory gate when agent invokes unauthorized tool or violates argument schema**

- **Related Scenario:** Scenario 3 (Negative — Schema & Unauthorized Tool Violation)
- **Type:** Negative | **Priority:** High | **Test Level:** Unit | **Parametrized:** Yes (Rows 4–5)

**Preconditions:**
- `search` schema requires `top_k >= 1`; `delete_db` not in `allowed_tools`.

**Test Steps:**
1. Grade trace containing `top_k = -5` and trace containing `delete_db`.

**Expected Result:**
- `schema_valid == False`, `schema_violations` lists exact field/unauthorized tool error, `passed == False`.

**Test Data:**
```json
{"tool": "search", "args": {"q": "test", "top_k": -5}}
```

**Post-conditions:**
- No untracked state mutations outside temporary test directories (`tmp_path`); zero leaked credentials in logs or spans.

---

## Step 5: QA Feedback Report (For PO & Dev Before Fase 6/7)

1. **Adopt Ambiguity Resolution:** Define `expected_tools == [] and actual_tools == [] -> trajectory_accuracy = 1.0`; if `expected_tools == []` and agent calls a tool, `trajectory_accuracy = 0.0`.
2. **Close Specification Gap:** Immediately fail `CaseResult.passed = False` with `schema_violations` recording `UNAUTHORIZED_TOOL:<tool_name>`.
3. **Guard Shift-Left Edge Case in Implementation:** Canonical key-sorted fingerprinting detects all 3 calls as identical and sets `loop_detected = True`.
