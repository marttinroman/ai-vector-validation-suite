# Implementation Plan: AVVS-11 - Compute deterministic offline IR metrics (Recall@K, Precision@K, MRR, NDCG@K)

## Overview

Implement **compute deterministic offline ir metrics (recall@k, precision@k, mrr, ndcg@k)** as a contract-first, testable capability aligned with `FR-005`.

**Acceptance Criteria**
- **Scenario 1:** Given a query expecting `["chunk_a", "chunk_b"]` where retrieved top-3 results are `["chunk_a", "chunk_b", "chunk_c"]`; When IR benchmarks run for `K = 3`; Then `Recall@3 == 1.0`, `MRR == 1.0`, `NDCG@3 == 1.0`, and the IR gate passes
- **Scenario 2:** Given a query whose retrieved top-5 chunks contain zero overlap with `expected_chunk_ids` and a threshold `Recall@5 >= 0.80`; When the IR gate evaluates the result; Then the case fails with `Recall@5 == 0.0`, `failure_bucket = "retrieval_miss"`, and `judge_skipped = True`
- **Scenario 3:** Given an IR dataset entry with empty `expected_chunk_ids` or `k_values = [0]`; When benchmark input validation runs; Then a validation error is raised immediately explaining the invalid IR configuration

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
- Pure-Python deterministic calculators for `Recall@K`, `Precision@K`, `MRR`, and binary/graded `NDCG@K` across configurable `k_values` (e.g., `[3, 5, 10]`).
- Per-query and aggregate IR gate evaluator returning `CaseResult` (`failure_bucket = "retrieval_miss"` on breach).
- Golden IR dataset fixture (`datasets/golden_ir_v1.json`) and unit tests.

**Core implementation hint**
`src/avvs/retrieval/ir_metrics.py`, `tests/test_ir_metrics.py`.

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

Story source: `.context/PBI/epics/EPIC-AVVS-10-vector-retrieval-validation/stories/STORY-AVVS-11-offline-ir-benchmarks/story.md`

## Test Case Traceability

Acceptance test plan: `.context/PBI/epics/EPIC-AVVS-10-vector-retrieval-validation/stories/STORY-AVVS-11-offline-ir-benchmarks/acceptance-test-plan.md`

Mapped test outlines:
- Should compute exact Recall@K, Precision@K, MRR, and NDCG@K values across ranked retrieval lists
- Should fail retrieval gate with retrieval_miss bucket and run 500 queries in under 10 seconds
- Should reject empty expected_chunk_ids or K less than 1 at input validation

## Implementation Verification
- Targeted pytest suite passes.
- Negative and boundary fixtures produce exact errors/buckets.
- External provider calls are mocked or skipped in PR/unit execution.
- JSON artifacts validate against Pydantic/OpenAPI contracts.
- CLI/GitHub output is written before a non-zero exit.
- Gitleaks reports no credential or secret exposure.
