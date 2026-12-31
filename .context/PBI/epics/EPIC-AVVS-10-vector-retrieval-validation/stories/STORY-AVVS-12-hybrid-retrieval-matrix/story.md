# Run parameterized chunking and dense vs. hybrid BM25/RRF A/B matrices

**Tracker Key:** AVVS-12 ([GitHub Issue #12](https://github.com/marttinroman/ai-vector-validation-suite/issues/12))
**Epic:** EPIC-AVVS-10-vector-retrieval-validation (Vector, Embedding & Retrieval Validation — [#10](https://github.com/marttinroman/ai-vector-validation-suite/issues/10))
**Related FR:** `FR-006`
**Priority:** High
**Story Points:** 5
**Status:** To Do
**Assignee:** null

---

## User Story

**As a** AI / Agent Engineer (Priya Nair)
**I want to** parameterized A/B comparison runs across chunk sizes/overlaps and dense vs. BM25 vs. hybrid Reciprocal Rank Fusion (RRF) retrieval over pluggable vector adapters
**So that** I can assert measurable recall and latency deltas when tuning retrieval pipelines

---

## Scope

### In Scope

- Chunking utility supporting configurable `chunk_size` and `chunk_overlap` (`chunk_overlap < chunk_size`).
- Reciprocal Rank Fusion (`RRF`, constant `k=60`) combiner and reference local/in-memory + `pgvector`-compatible `VectorStoreAdapter` implementations.
- Matrix runner comparing multiple `(chunk_size, chunk_overlap, mode)` cells and emitting a Markdown + JSON delta table.

### Out of Scope

- Proprietary commercial reranker SaaS dependencies (keep reranker interface pluggable and offline-testable).

---

## Acceptance Criteria (Gherkin format)

### Scenario 1: Hybrid RRF matrix outperforms dense-only baseline and reports delta

- **Given:** a corpus and golden IR set evaluated across `mode = "dense"` and `mode = "hybrid_rrf"`
- **When:** the parameterized A/B matrix runner completes
- **Then:** it outputs a side-by-side Markdown/JSON table with `Recall@K`, `MRR`, `NDCG@K`, and latency deltas vs. baseline

### Scenario 2: Invalid chunk_overlap >= chunk_size is rejected before indexing

- **Given:** a matrix cell configured with `chunk_size = 256` and `chunk_overlap = 256`
- **When:** matrix parameters are validated
- **Then:** validation fails fast with a clear `chunk_overlap < chunk_size` error

### Scenario 3: Unreachable external vector store triggers clean healthcheck failure

- **Given:** an adapter pointing to an offline `pgvector` port
- **When:** `adapter.healthcheck()` runs prior to matrix execution
- **Then:** the runner aborts cleanly with connection remediation instructions (`docker compose --profile vector up -d`)

---

## Business Rules

- `chunk_overlap` must be strictly less than `chunk_size`.
- Adapter healthcheck must be verified before starting multi-cell matrix runs.

---

## Workflow

1. Validate matrix grid parameters and check `adapter.healthcheck()`.
2. For each grid cell, chunk/index fixture corpus and run `FR-005` IR metrics.
3. Aggregate metrics and compute deltas relative to cell 0 baseline.

---

## Mockups / Artifacts

- CLI terminal output + structured JSON/Markdown/HTML artifacts (`scorecard.md`, `scorecard.html`, `scorecard.json`, `triage-summary.md`) aligned with `.context/SRS/api-contracts.yaml`.

---

## Technical Notes

### Reporting / CLI Surface

Markdown A/B comparison table.

### Core Harness / Backend

`src/avvs/retrieval/matrix.py`, `src/avvs/adapters/memory.py`, `src/avvs/adapters/pgvector_adapter.py`, `tests/test_retrieval_matrix.py`.

### Datasets / Vector & Storage

Fixture corpus documents + `datasets/golden_ir_v1.json`.

---

## Dependencies

### Blocked By

- **AVVS-11** ([#11](https://github.com/marttinroman/ai-vector-validation-suite/issues/11) — Compute deterministic offline IR metrics (Recall@K, Precision@K, MRR, NDCG@K))

### Blocks

- **AVVS-13** ([#13](https://github.com/marttinroman/ai-vector-validation-suite/issues/13) — Export embedding clusters and drift telemetry to Arize Phoenix)

### Related Stories

- **AVVS-17** ([#17](https://github.com/marttinroman/ai-vector-validation-suite/issues/17) — Generate Markdown, HTML, and JSON stakeholder scorecards per evaluation run)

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

See: `.context/PBI/epics/EPIC-AVVS-10-vector-retrieval-validation/stories/STORY-AVVS-12-hybrid-retrieval-matrix/acceptance-test-plan.md` (created in Fase 5)

**Test Cases Expected:** Detailed test cases covering happy path, validation/error handling, boundary/edge cases, and secret/security hygiene.

---

## Related Documentation

- **Epic:** `.context/PBI/epics/EPIC-AVVS-10-vector-retrieval-validation/epic.md`
- **PRD:** `.context/PRD/user-journeys.md`, `.context/PRD/mvp-scope.md`
- **SRS:** `.context/SRS/functional-specs.md` (`FR-006`)
- **API Contracts:** `.context/SRS/api-contracts.yaml`
