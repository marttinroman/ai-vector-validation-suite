# Implementation Plan: AVVS-12 - Run parameterized chunking and dense vs. hybrid BM25/RRF A/B matrices

## Overview

Implement **run parameterized chunking and dense vs. hybrid bm25/rrf a/b matrices** as a contract-first, testable capability aligned with `FR-006`.

**Acceptance Criteria**
- **Scenario 1:** Given a corpus and golden IR set evaluated across `mode = "dense"` and `mode = "hybrid_rrf"`; When the parameterized A/B matrix runner completes; Then it outputs a side-by-side Markdown/JSON table with `Recall@K`, `MRR`, `NDCG@K`, and latency deltas vs. baseline
- **Scenario 2:** Given a matrix cell configured with `chunk_size = 256` and `chunk_overlap = 256`; When matrix parameters are validated; Then validation fails fast with a clear `chunk_overlap < chunk_size` error
- **Scenario 3:** Given an adapter pointing to an offline `pgvector` port; When `adapter.healthcheck()` runs prior to matrix execution; Then the runner aborts cleanly with connection remediation instructions (`docker compose --profile vector up -d`)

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
- Chunking utility supporting configurable `chunk_size` and `chunk_overlap` (`chunk_overlap < chunk_size`).
- Reciprocal Rank Fusion (`RRF`, constant `k=60`) combiner and reference local/in-memory + `pgvector`-compatible `VectorStoreAdapter` implementations.
- Matrix runner comparing multiple `(chunk_size, chunk_overlap, mode)` cells and emitting a Markdown + JSON delta table.

**Core implementation hint**
`src/avvs/retrieval/matrix.py`, `src/avvs/adapters/memory.py`, `src/avvs/adapters/pgvector_adapter.py`, `tests/test_retrieval_matrix.py`.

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

Story source: `.context/PBI/epics/EPIC-AVVS-10-vector-retrieval-validation/stories/STORY-AVVS-12-hybrid-retrieval-matrix/story.md`

## Test Case Traceability

Acceptance test plan: `.context/PBI/epics/EPIC-AVVS-10-vector-retrieval-validation/stories/STORY-AVVS-12-hybrid-retrieval-matrix/acceptance-test-plan.md`

Mapped test outlines:
- Should produce side-by-side recall and latency deltas across dense, BM25, and hybrid RRF matrix cells
- Should reject matrix configuration when chunk_overlap is greater than or equal to chunk_size
- Should break equal RRF score ties deterministically and fail cleanly on unhealthy adapter

## Implementation Verification
- Targeted pytest suite passes.
- Negative and boundary fixtures produce exact errors/buckets.
- External provider calls are mocked or skipped in PR/unit execution.
- JSON artifacts validate against Pydantic/OpenAPI contracts.
- CLI/GitHub output is written before a non-zero exit.
- Gitleaks reports no credential or secret exposure.
