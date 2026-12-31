# Implementation Plan: AVVS-7 - Execute declarative Promptfoo YAML prompt and model matrices

## Overview

Implement **execute declarative promptfoo yaml prompt and model matrices** as a contract-first, testable capability aligned with `FR-002`.

**Acceptance Criteria**
- **Scenario 1:** Given a valid `promptfooconfig.yaml` with two prompt variants and a saved baseline JSON result; When the matrix runner executes across the golden test vars; Then it outputs a JSON evaluation artifact and a Markdown diff table highlighting pass-rate and latency deltas per prompt variant
- **Scenario 2:** Given a `promptfooconfig.yaml` missing required `prompts` or `tests` keys; When the runner performs pre-flight schema validation; Then execution aborts with exit code `1` and a clear field-level validation message without invoking external model providers
- **Scenario 3:** Given one model provider in a 2-provider matrix times out on a single test case; When the matrix run completes; Then the timed-out cell is flagged explicitly as a transport timeout rather than silently corrupting the entire diff artifact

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
- Production-ready `promptfooconfig.yaml` matrix layout covering prompt templates, model providers, and deterministic/rubric assertions.
- CLI wrapper script validating YAML config and generating JSON + PR-ready Markdown diff summaries.
- Baseline diff comparison (`current` vs `baseline` evaluation artifact).

**Core implementation hint**
`promptfooconfig.yaml`, `cli/` or `scripts/` matrix helper using Zod/YAML validation.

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

Story source: `.context/PBI/epics/EPIC-AVVS-5-core-eval-harness/stories/STORY-AVVS-7-promptfoo-matrix-runner/story.md`

## Test Case Traceability

Acceptance test plan: `.context/PBI/epics/EPIC-AVVS-5-core-eval-harness/stories/STORY-AVVS-7-promptfoo-matrix-runner/acceptance-test-plan.md`

Mapped test outlines:
- Should generate Markdown and JSON matrix diff table when comparing two prompt variants against baseline
- Should abort pre-flight validation when promptfooconfig.yaml omits required keys or template variables
- Should isolate single provider timeout cell without corrupting remaining matrix results

## Implementation Verification
- Targeted pytest suite passes.
- Negative and boundary fixtures produce exact errors/buckets.
- External provider calls are mocked or skipped in PR/unit execution.
- JSON artifacts validate against Pydantic/OpenAPI contracts.
- CLI/GitHub output is written before a non-zero exit.
- Gitleaks reports no credential or secret exposure.
