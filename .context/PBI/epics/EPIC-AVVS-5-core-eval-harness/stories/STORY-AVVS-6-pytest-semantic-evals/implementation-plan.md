# Implementation Plan: AVVS-6 - Run pytest-native semantic and RAG faithfulness evaluations

## Overview

Implement **run pytest-native semantic and rag faithfulness evaluations** as a contract-first, testable capability aligned with `FR-001`.

**Acceptance Criteria**
- **Scenario 1:** Given a `GoldenCase` with non-empty `query`, verified `context_chunks`, and default `QualityThresholds` (`0.85 / 0.90 / 0.88 / 0`); When the `pytest` semantic evaluation runner executes against a grounded response; Then all `MetricScore` entries record `passed = true`, `CaseResult.passed` is `true`, and `pytest` exits with code `0`
- **Scenario 2:** Given a response containing an invented factual claim unsupported by `context_chunks`; When the RAG faithfulness and hallucination evaluators score the case; Then `source_faithfulness` scores `< 0.90` (or `hallucination_count > 0`), `CaseResult.failure_bucket` is set to `prompt_drift`, and `pytest` exits with non-zero status
- **Scenario 3:** Given a dataset entry with empty `context_chunks` or a threshold outside `[0.0, 1.0]`; When the dataset and settings are loaded at test startup; Then Pydantic v2 raises a descriptive validation error before any embedding or judge API request is sent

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
- Loader for `GoldenDataset` JSON/YAML files containing `query`, `context_chunks`, `expected_answer`, and `actual_answer`.
- Evaluator wrapper integrating cosine semantic similarity, RAGAS grounding metrics (`Faithfulness`, `Answer Relevancy`, `Context Precision`, `Context Recall`), and binary hallucination checks.
- `pytest` markers (`@pytest.mark.pr_gate`) and structured `CaseResult` / `MetricScore` JSON output.

**Core implementation hint**
Python 3.11+, `src/avvs/evaluators/semantic.py`, `tests/test_rag_faithfulness.py`, DeepEval & RAGAS adapters with deterministic offline mock judge support for unit tests.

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
- [x] Confirm inputs and acceptance scenarios from `story.md`.
- [x] Add or update Pydantic settings/contracts and OpenAPI parity if required.
- [x] Implement the smallest domain module for the behavior.
- [x] Add adapter seams for external providers/databases/services.
- [x] Implement deterministic validation and canonical failure classification.
- [x] Add success, failure, boundary, timeout, and missing-dependency tests.
- [ ] Emit stable JSON/CLI/report artifacts. (Deferred to AVVS-17)
- [ ] Verify secret redaction and no network calls in offline unit tests. (No secrets are accepted or serialized)
- [x] Run targeted pytest tests, lint, and the smallest relevant CI validation.

## Files to Create or Modify
- `src/avvs/`: domain module and orchestration code for this story.
- `src/avvs/schemas.py`: only if the canonical contract needs fields.
- `src/avvs/config.py`: only if story-specific settings are required.
- `tests/`: unit and integration coverage.
- `datasets/`: only for versioned reproducible fixtures.
- `.context/SRS/api-contracts.yaml`: only for HTTP-facing changes.
- `artifacts/`: generated run/report output, not source implementation.

Story source: `.context/PBI/epics/EPIC-AVVS-5-core-eval-harness/stories/STORY-AVVS-6-pytest-semantic-evals/story.md`

## Test Case Traceability

Acceptance test plan: `.context/PBI/epics/EPIC-AVVS-5-core-eval-harness/stories/STORY-AVVS-6-pytest-semantic-evals/acceptance-test-plan.md`

Mapped test outlines:
- Should pass semantic evaluation when all four RAG metrics meet or exceed default thresholds
- Should fail case with prompt_drift bucket when response introduces an ungrounded hallucination
- Should reject invalid thresholds or empty context chunks before invoking judge provider
- Should return zero cosine similarity without NaN when candidate answer produces zero-norm vector

## Implementation Verification
- Targeted pytest suite passes.
- Negative and boundary fixtures produce exact errors/buckets.
- External provider calls are mocked or skipped in PR/unit execution.
- JSON artifacts validate against Pydantic/OpenAPI contracts.
- CLI/GitHub output is written before a non-zero exit.
- Gitleaks reports no credential or secret exposure.
