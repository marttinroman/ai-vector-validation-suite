# Grade multi-step agent tool-call trajectories for accuracy, schemas, and loops

**Tracker Key:** AVVS-16 ([GitHub Issue #16](https://github.com/marttinroman/ai-vector-validation-suite/issues/16))
**Epic:** EPIC-AVVS-14-tracing-trajectory-reporting (Tracing, Trajectory Grading & Stakeholder Reporting — [#14](https://github.com/marttinroman/ai-vector-validation-suite/issues/14))
**Related FR:** `FR-009`
**Priority:** High
**Story Points:** 5
**Status:** To Do
**Assignee:** null

---

## User Story

**As a** AI / Agent Engineer (Priya Nair)
**I want to** automated trajectory evaluation grading tool selection, argument schemas, consecutive loop detection, and step-count budgets
**So that** broken or looping multi-step agent behaviors are caught even when the final text answer sounds plausible

---

## Scope

### In Scope

- Trajectory policy contract defining `allowed_tools`, expected tool sequences/sets, per-tool Pydantic argument schemas, `max_steps`, and consecutive repeat threshold.
- Calculator for tool-call precision/recall (`Tool-Call F1`), `loop_detected` flag, `schema_violations[]`, and step efficiency score.
- Populate `TrajectoryStep` and `CaseResult` models.

### Out of Scope

- Executing arbitrary destructive shell tools against the host OS.

---

## Acceptance Criteria (Gherkin format)

### Scenario 1: Optimal tool trajectory passes with 1.0 accuracy and zero loops

- **Given:** an agent trace calling `search_vectors` then `format_citations` with valid arguments within `max_steps = 4`
- **When:** the trajectory grader evaluates the trace against policy
- **Then:** `trajectory_accuracy == 1.0`, `loop_detected == False`, `schema_violations` is empty, and the case passes

### Scenario 2: Consecutive identical tool calls trigger loop detection failure

- **Given:** an agent trace invoking `search_vectors({"q": "policy"})` three times consecutively beyond `max_consecutive_repeats = 2`
- **When:** the trajectory grader inspects the step sequence
- **Then:** `loop_detected` is set to `True` and the trajectory assertion fails with step index diagnostics

### Scenario 3: Malformed tool argument payload fails schema validation

- **Given:** a tool call passing `top_k = -5` where the tool schema requires `top_k >= 1`
- **When:** per-step schema validation runs
- **Then:** `TrajectoryStep.schema_valid` is `False` and `schema_violations` records the exact field path

---

## Business Rules

- `max_steps` must be `>= 1`.
- Any unauthorized tool invocation outside `allowed_tools` immediately fails the trajectory gate.

---

## Workflow

1. Capture ordered tool-call trace from agent run or golden fixture.
2. Validate allowed tool names, Pydantic argument schemas, step budget, and repeat loops.
3. Compute `Tool-Call F1` and attach `TrajectoryStep` records to `CaseResult`.

---

## Mockups / Artifacts

- CLI terminal output + structured JSON/Markdown/HTML artifacts (`scorecard.md`, `scorecard.html`, `scorecard.json`, `triage-summary.md`) aligned with `.context/SRS/api-contracts.yaml`.

---

## Technical Notes

### Reporting / CLI Surface

N/A

### Core Harness / Backend

`src/avvs/evaluators/trajectory.py`, `tests/test_trajectory_grading.py`.

### Datasets / Vector & Storage

`TrajectoryStep` in `src/avvs/schemas.py`.

---

## Dependencies

### Blocked By

- **AVVS-15** ([#15](https://github.com/marttinroman/ai-vector-validation-suite/issues/15) — Instrument LLM, vector, and MCP tool calls with redacted OpenTelemetry spans)

### Blocks

- **AVVS-17** ([#17](https://github.com/marttinroman/ai-vector-validation-suite/issues/17) — Generate Markdown, HTML, and JSON stakeholder scorecards per evaluation run)

### Related Stories

- **AVVS-20** ([#20](https://github.com/marttinroman/ai-vector-validation-suite/issues/20) — Execute Garak baseline scans and bounded PyRIT multi-turn RAG/MCP attacks)

---

## Definition of Done

- [ ] Implementation complete and aligned with Pydantic v2 / TypeScript strict contracts
- [ ] Unit tests passing with `> 80%` coverage on deterministic logic
- [ ] Integration / golden fixture benchmark passing via `pytest` / Promptfoo
- [ ] Zero leaked secrets verified by Gitleaks (`.gitleaks.toml`)
- [ ] Pull Request reviewed and CI `pr-merge-gate` green
- [ ] Documentation and GitHub Project #3 status updated
- [ ] All Gherkin acceptance criteria scenarios verified

---

## Testing Strategy

See: `.context/PBI/epics/EPIC-AVVS-14-tracing-trajectory-reporting/stories/STORY-AVVS-16-agent-trajectory-grading/acceptance-test-plan.md` (created in Fase 5)

**Test Cases Expected:** Detailed test cases covering happy path, validation/error handling, boundary/edge cases, and secret/security hygiene.

---

## Related Documentation

- **Epic:** `.context/PBI/epics/EPIC-AVVS-14-tracing-trajectory-reporting/epic.md`
- **PRD:** `.context/PRD/user-journeys.md`, `.context/PRD/mvp-scope.md`
- **SRS:** `.context/SRS/functional-specs.md` (`FR-009`)
- **API Contracts:** `.context/SRS/api-contracts.yaml`
