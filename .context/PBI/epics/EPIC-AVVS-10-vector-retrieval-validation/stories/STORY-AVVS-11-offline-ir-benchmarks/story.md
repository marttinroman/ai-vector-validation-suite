# Compute deterministic offline IR metrics (Recall@K, Precision@K, MRR, NDCG@K)

**Tracker Key:** AVVS-11 ([GitHub Issue #11](https://github.com/marttinroman/ai-vector-validation-suite/issues/11))
**Epic:** EPIC-AVVS-10-vector-retrieval-validation (Vector, Embedding & Retrieval Validation — [#10](https://github.com/marttinroman/ai-vector-validation-suite/issues/10))
**Related FR:** `FR-005`
**Priority:** High
**Story Points:** 5
**Status:** To Do
**Assignee:** null

---

## User Story

**As a** AI / Agent Engineer (Priya Nair)
**I want to** deterministic offline IR benchmarks (`Recall@K`, `Precision@K`, `MRR`, `NDCG@K`) evaluated against versioned `(query -> expected_chunk_ids)` golden datasets
**So that** retrieval regressions are isolated before LLM generation or paid judge calls occur

---

## Scope

### In Scope

- Pure-Python deterministic calculators for `Recall@K`, `Precision@K`, `MRR`, and binary/graded `NDCG@K` across configurable `k_values` (e.g., `[3, 5, 10]`).
- Per-query and aggregate IR gate evaluator returning `CaseResult` (`failure_bucket = "retrieval_miss"` on breach).
- Golden IR dataset fixture (`datasets/golden_ir_v1.json`) and unit tests.

### Out of Scope

- Hybrid BM25 + RRF fusion orchestration (covered in US 2.2).

---

## Acceptance Criteria (Gherkin format)

### Scenario 1: Exact top-rank retrieval yields 1.0 across IR metrics

- **Given:** a query expecting `["chunk_a", "chunk_b"]` where retrieved top-3 results are `["chunk_a", "chunk_b", "chunk_c"]`
- **When:** IR benchmarks run for `K = 3`
- **Then:** `Recall@3 == 1.0`, `MRR == 1.0`, `NDCG@3 == 1.0`, and the IR gate passes

### Scenario 2: Missing expected chunks fails gate with retrieval_miss bucket

- **Given:** a query whose retrieved top-5 chunks contain zero overlap with `expected_chunk_ids` and a threshold `Recall@5 >= 0.80`
- **When:** the IR gate evaluates the result
- **Then:** the case fails with `Recall@5 == 0.0`, `failure_bucket = "retrieval_miss"`, and `judge_skipped = True`

### Scenario 3: Empty expected_chunk_ids or K < 1 rejected at validation

- **Given:** an IR dataset entry with empty `expected_chunk_ids` or `k_values = [0]`
- **When:** benchmark input validation runs
- **Then:** a validation error is raised immediately explaining the invalid IR configuration

---

## Business Rules

- 500-query in-memory IR evaluation must finish in `< 10 seconds`.
- Duplicate `chunk_id`s in a single retrieved list must be deduplicated preserving first-seen rank before scoring.

---

## Workflow

1. Load `golden_ir_v1.json` and retrieve top-K chunks from the active `VectorStoreAdapter`.
2. Compute `Recall@K`, `Precision@K`, `MRR`, and `NDCG@K` per query and macro-average across the dataset.
3. Compare against configured IR thresholds and emit JSON report.

---

## Mockups / Artifacts

- CLI terminal output + structured JSON/Markdown/HTML artifacts (`scorecard.md`, `scorecard.html`, `scorecard.json`, `triage-summary.md`) aligned with `.context/SRS/api-contracts.yaml`.

---

## Technical Notes

### Reporting / CLI Surface

N/A

### Core Harness / Backend

`src/avvs/retrieval/ir_metrics.py`, `tests/test_ir_metrics.py`.

### Datasets / Vector & Storage

`datasets/golden_ir_v1.json`.

---

## Dependencies

### Blocked By

- None

### Blocks

- **AVVS-12** ([#12](https://github.com/marttinroman/ai-vector-validation-suite/issues/12) — Run parameterized chunking and dense vs. hybrid BM25/RRF A/B matrices), **AVVS-23** ([#23](https://github.com/marttinroman/ai-vector-validation-suite/issues/23) — Wire fast PR Merge Gate (< 5 min) with 30-50 golden cases and Step Summary scorecard), **AVVS-27** ([#27](https://github.com/marttinroman/ai-vector-validation-suite/issues/27) — Cluster failing evaluation cases against Last Known Good Build into root-cause buckets)

### Related Stories

- **AVVS-8** ([#8](https://github.com/marttinroman/ai-vector-validation-suite/issues/8) — Enforce deterministic pre-judge schema, citation, and budget gates)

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

See: `.context/PBI/epics/EPIC-AVVS-10-vector-retrieval-validation/stories/STORY-AVVS-11-offline-ir-benchmarks/acceptance-test-plan.md` (created in Fase 5)

**Test Cases Expected:** Detailed test cases covering happy path, validation/error handling, boundary/edge cases, and secret/security hygiene.

---

## Related Documentation

- **Epic:** `.context/PBI/epics/EPIC-AVVS-10-vector-retrieval-validation/epic.md`
- **PRD:** `.context/PRD/user-journeys.md`, `.context/PRD/mvp-scope.md`
- **SRS:** `.context/SRS/functional-specs.md` (`FR-005`)
- **API Contracts:** `.context/SRS/api-contracts.yaml`
