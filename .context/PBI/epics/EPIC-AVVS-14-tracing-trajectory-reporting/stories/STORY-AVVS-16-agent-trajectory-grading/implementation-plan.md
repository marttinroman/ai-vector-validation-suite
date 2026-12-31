# Implementation Plan: AVVS-16 - Grade multi-step agent tool-call trajectories for accuracy, schemas, and loops

## Overview

Implement **grade multi-step agent tool-call trajectories for accuracy, schemas, and loops** as a contract-first, testable capability aligned with `FR-009`.

**Acceptance Criteria**
- **Scenario 1:** Given an agent trace calling `search_vectors` then `format_citations` with valid arguments within `max_steps = 4`; When the trajectory grader evaluates the trace against policy; Then `trajectory_accuracy == 1.0`, `loop_detected == False`, `schema_violations` is empty, and the case passes
- **Scenario 2:** Given an agent trace invoking `search_vectors({"q": "policy"})` three times consecutively beyond `max_consecutive_repeats = 2`; When the trajectory grader inspects the step sequence; Then `loop_detected` is set to `True` and the trajectory assertion fails with step index diagnostics
- **Scenario 3:** Given a tool call passing `top_k = -5` where the tool schema requires `top_k >= 1`; When per-step schema validation runs; Then `TrajectoryStep.schema_valid` is `False` and `schema_violations` records the exact field path

## Technical Approach

**Chosen approach**
- Implement story behavior in small, independently testable modules.
- Validate inputs with Pydantic v2 before network, provider, or database work.
- Return canonical `CaseResult`, `MetricScore`, `EvalRun`, or reporting structures.
- Preserve timeout, fail-fast, tier, and cost-control settings from `AVVSSettings`.

**Alternatives considered**
- Direct provider calls inside tests: rejected due to nondeterminism and transport coupling.
- Ad hoc JSON dictionaries: rejected because they duplicate canonical schemas.
- Separate models for CLI, HTTP, and reports: rejected because one canonical model should feed all surfaces.

**Why this approach**
- ✅ Deterministic unit and integration coverage.
- ✅ Clear stage ordering and short-circuit behavior.
- ✅ Stable JSON, OpenAPI, pytest, and report integration.
- ❌ Trade-off: Adapter and contract boilerplate is required, but prevents drift.

**Library verification**
- The project pins Pydantic v2, Pydantic Settings, pytest, and PyYAML.
- Context7 verification was unavailable in this environment. Verify chosen external APIs against the exact installed package versions before use.

## Scope & Technical Notes

**In scope**
- Trajectory policy contract defining `allowed_tools`, expected tool sequences/sets, per-tool Pydantic argument schemas, `max_steps`, and consecutive repeat threshold.
- Calculator for tool-call precision/recall (`Tool-Call F1`), `loop_detected` flag, `schema_violations[]`, and step efficiency score.
- Populate `TrajectoryStep` and `CaseResult` models.

**Core implementation hint**
`src/avvs/evaluators/trajectory.py`, `tests/test_trajectory_grading.py`.

**Existing foundations**
- `src/avvs/schemas.py`
- `src/avvs/config.py`
- `.context/SRS/api-contracts.yaml`
- `pyproject.toml`
- `requirements.txt`

## UI/UX Design (if applicable)

No graphical UI is required for this story.

For CLI, GitHub Step Summary, Markdown, HTML, or PR output:
- Put status and blocking outcome first.
- Include affected case IDs and exact metric deltas.
- Separate functional, security, and infrastructure outcomes.
- Never print prompts, secrets, credentials, or raw token data.
- Flush artifacts before a non-zero process exit.

## Types & Type Safety
- Reuse existing Pydantic v2 models where applicable.
- Add fields only to canonical contracts that need them.
- Validate enum, range, identifier, and collection constraints at boundaries.
- Use timezone-aware UTC timestamps for run records.
- Serialize only `model_dump(mode="json")` output.

## Implementation Checklist
- [ ] Confirm inputs and acceptance scenarios from `story.md`.
- [ ] Add or update Pydantic settings/contracts and OpenAPI parity if required.
- [ ] Implement the smallest domain module for the behavior.
- [ ] Add adapter seams for external providers/databases/services.
- [ ] Implement deterministic validation and canonical failure classification.
- [ ] Add success, failure, boundary, timeout, and missing-dependency tests.
- [ ] Emit stable JSON/CLI/report artifacts.
- [ ] Verify secret redaction and no network calls in offline unit tests.
- [ ] Run targeted pytest tests, lint, and the smallest relevant CI validation.

## Files to Create or Modify
- `src/avvs/`: domain module and orchestration code for this story.
- `src/avvs/schemas.py`: only if the canonical contract needs fields.
- `src/avvs/config.py`: only if story-specific settings are required.
- `tests/`: unit and integration coverage.
- `datasets/`: only for versioned reproducible fixtures.
- `.context/SRS/api-contracts.yaml`: only for HTTP-facing changes.
- `artifacts/`: generated run/report output, not source implementation.

Story source: `.context/PBI/epics/EPIC-AVVS-14-tracing-trajectory-reporting/stories/STORY-AVVS-16-agent-trajectory-grading/story.md`

## Test Case Traceability

Acceptance test plan: `.context/PBI/epics/EPIC-AVVS-14-tracing-trajectory-reporting/stories/STORY-AVVS-16-agent-trajectory-grading/acceptance-test-plan.md`

Mapped test outlines:
- Should pass trajectory evaluation with 1.0 accuracy when agent calls expected tools with valid schemas within step budget
- Should detect consecutive tool loop even when JSON argument key order varies across calls
- Should fail trajectory gate when agent invokes unauthorized tool or violates argument schema

## Implementation Verification
- Targeted pytest suite passes.
- Negative and boundary fixtures produce exact errors/buckets.
- External provider calls are mocked or skipped in PR/unit execution.
- JSON artifacts validate against Pydantic/OpenAPI contracts.
- CLI/GitHub output is written before a non-zero exit.
- Gitleaks reports no credential or secret exposure.
