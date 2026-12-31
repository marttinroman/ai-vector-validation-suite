# Feature Test Plan: EPIC-AVVS-10-vector-retrieval-validation — Vector, Embedding & Retrieval Validation

**Date:** 2026-12-30
**QA Lead:** AI-TestOps Shift-Left QA
**Epic Tracker Key:** AVVS-10 ([GitHub Issue #10](https://github.com/marttinroman/ai-vector-validation-suite/issues/10))
**Status:** Approved (Shift-Left Baseline)

---

## 1. Business Context Analysis

### Business Value & Key Value Propositions
- Validates retrieval accuracy (`Recall@K`, `Precision@K`, `MRR`, `NDCG@K`) deterministically in `< 10s` before spending tokens on LLM generation.
- Provides reproducible A/B evidence for chunking parameters and dense vs. BM25 vs. hybrid Reciprocal Rank Fusion (`RRF`) across pluggable vector adapters.
- Surfaces embedding cluster blind spots and similarity drift via self-hosted Arize Phoenix with zero SaaS lock-in.

### Success Metrics (KPIs Impacted)
- `>= 50%` of seeded RAG regressions isolated deterministically at the retrieval layer (Hypothesis H2).
- 500-query offline IR benchmark execution time `< 10 seconds` (SRS NFR Section 1).

### User Impact (PRD Personas)
- **Priya Nair (AI / Agent Engineer — Primary):** Tunes chunk overlap, embedding models, and hybrid RRF across `pgvector`, QMD, and Qdrant.
- **Mateo Silva (Senior Agentic SDET — Secondary):** Enforces deterministic `Recall@K` and `MRR` floors on PRs.

### Critical User Journeys Enabled
- **Journey 2 (Edge Case 1):** Parameterized A/B retrieval matrix isolating a `256`-token chunking regression and inspecting drift in Arize Phoenix.

---

## 2. Technical Architecture Analysis

### Architecture Components Involved
- **CLI / Reporting Surface:** Markdown/JSON side-by-side A/B retrieval delta tables + local `artifacts/embedding_drift.json`.
- **Core Harness / Backend:** `src/avvs/adapters/base.py`, `src/avvs/adapters/{memory,pgvector_adapter}.py`, `src/avvs/retrieval/{ir_metrics,matrix}.py`, `src/avvs/observability/phoenix_drift.py`.
- **Runner OpenAPI Contracts:** `POST /api/retrieval/benchmarks` (per `.context/SRS/api-contracts.yaml`).
- **Datasets & Storage:** `datasets/golden_ir_v1.json` + local Docker `pgvector/pgvector:pg16` (`profile: vector`).
- **External / Optional Docker Services:** Optional self-hosted Arize Phoenix (`localhost:6006` / `4317`, `profile: phoenix`).

### Critical Integration Points
**Internal Integration Points:**
- `VectorStoreAdapter.retrieve()` (`src/avvs/adapters/base.py`) -> IR Metric Calculators (`FR-005`).
- Chunker + Dense/BM25 rankers -> Reciprocal Rank Fusion (`RRF`) combiner (`FR-006`).
- IR Failure (`failure_bucket = "retrieval_miss"`) -> Epic 6 Failure Triage Clusterer (`FR-017`).

**External Integration Points:**
- `pgvector` adapter <-> PostgreSQL 16 + `pgvector` container.
- Phoenix Drift Exporter <-> Arize Phoenix OpenInference endpoint.

**Critical Data Flow:**
```text
Golden IR Dataset + Corpus -> Chunker & VectorStoreAdapter (Dense / BM25 / Hybrid RRF) -> RetrievedChunk[] -> IR Metrics (Recall@K, Precision@K, MRR, NDCG@K) + Phoenix Drift Export
```

---

## 3. Risk Analysis

### Technical Risks
#### Technical Risk 1: Duplicate `chunk_id`s in adapter results inflating `Recall@K` above `1.0`
- **Impact:** High | **Likelihood:** Medium | **Area Affected:** IR Metric Calculator (`FR-005`)
- **Mitigation Strategy:** Deduplicate retrieved `chunk_id`s preserving first-seen rank before slicing `[:K]`, and assert all IR scores stay bounded in `[0.0, 1.0]`.
- **Test Coverage Required:** Unit test passing duplicate `["c1", "c1", "c1"]` against `expected = ["c1", "c2"]` asserting `Recall@3 == 0.5`.

#### Technical Risk 2: IDCG == 0 or `K > len(retrieved)` edge cases in `NDCG@K` formula
- **Impact:** Medium | **Likelihood:** Medium | **Area Affected:** IR Metric Calculator (`FR-005`)
- **Mitigation Strategy:** Enforce non-empty `expected_chunk_ids` at schema load and guard `idcg == 0.0` denominator safely.
- **Test Coverage Required:** Boundary tests with `K=1`, `K=10` when only 2 chunks are returned, and single-item relevance.

### Business Risks
#### Business Risk 1: Offline local Docker services (`pgvector` / `Phoenix`) cause false CI failures on clean clones
- **Impact on Business:** Breaks Hypothesis H3 (`100%` reproducible clone-and-run green baseline without mandatory Docker daemons).
- **Impact on Users:** First-time OSS evaluators & GitHub Actions PR runners.
- **Likelihood:** High
- **Mitigation Strategy:** Use deterministic in-memory `VectorStoreAdapter` for default PR CI tests and degrade Phoenix export gracefully with a warning when `AVVS_PHOENIX_ENDPOINT` is unset/offline.

### Integration Risks
#### Integration Risk 1: AVVS Drift Exporter <-> Arize Phoenix OTLP/HTTP (`localhost:6006`)
- **What Could Go Wrong:** Connection refused or mixed embedding dimensions (`384` vs `768`) crash the benchmark mid-run.
- **Impact:** Medium
- **Mitigation:** Pre-validate batch vector dimensions deterministically before network I/O; catch connection errors cleanly into local JSON fallback.

---

## 4. Critical Analysis & Questions for PO / Dev

### Ambiguities Identified
**Ambiguity 1** (*Found in STORY-AVVS-11 (#11)*):
- **Question:** ForDev: Does `NDCG@K` use binary relevance (`1` if `chunk_id in expected_chunk_ids` else `0`) in MVP, or graded relevance weights per expected chunk?
- **Impact if Unclarified:** Graded vs. binary relevance changes expected golden `NDCG@K` reference numbers.

**Ambiguity 2** (*Found in STORY-AVVS-12 (#12)*):
- **Question:** ForDev: What default RRF rank constant `k_rrf` (standard `60`) and tie-breaking order should be used when dense and BM25 scores tie?
- **Impact if Unclarified:** Non-deterministic tie-breaking makes top-K ordering flaky on small synthetic corpora.

### Missing Information
**Missing 1:** Token vs. character unit definition for `chunk_size` and `chunk_overlap` in `FR-006`.
- **Needed For:** Writing exact boundary tests for chunk splitting (`256` vs `512`).
- **Recommended Default / Suggestion:** Standardize MVP offline chunker on deterministic whitespace/token-approximated or character units with explicit `unit` parameter (`tokens` | `chars`).

### Suggested Improvements (Before Implementation)
**Improvement 1** (*Affects STORY-AVVS-12 (#12)*):
- **Current State:**  Tie-breaking on equal RRF fused scores is unspecified.
- **Suggested Change:** Sort ties deterministically by `chunk_id` ascending after fused RRF score descending.
- **Quality Benefit:** Guarantees 100% deterministic `Recall@K` and `NDCG@K` across OS platforms.

---

## 5. Test Strategy & NFR Validation

### Test Scope
- **In Scope:** Deterministic unit tests (`> 80%` coverage), Pydantic v2 / OpenAPI 3.0.3 schema parity, offline fixture integration tests, CLI exit-code verification, and NFR latency/hygiene assertions.
- **Out of Scope (This Epic):**
  - LLM answer generation faithfulness (tested in `EPIC-AVVS-5`).
  - Multi-billion-vector distributed cluster load testing.

### Test Levels & Tooling
- **Unit Testing (`pytest`):** `> 80%` coverage on calculators, validators, redactors, and formatters using zero-network deterministic fixtures.
- **Integration Testing (`pytest` + CLI / Docker profiles):** Adapter contracts, multi-stage pipeline handoffs, and graceful offline degradation when optional Docker services (`pgvector`, `Phoenix`, `Langfuse`) are stopped.
- **Contract Testing (Pydantic v2 + OpenAPI 3.0.3):** Verify generated payloads conform to `src/avvs/schemas.py` and `.context/SRS/api-contracts.yaml`.
- **End-to-End CI Pipeline Testing (GitHub Actions):** Validate `pr-merge-gate` (`< 5 min`) and `nightly-sweep` behavior, exit codes, Gitleaks secret hygiene, and `$GITHUB_STEP_SUMMARY` artifact publishing.

### Entry & Exit Criteria
- **Entry Criteria:** Epic & child stories synced in GitHub Issues + `.context/PBI/`; Fase 3 `src/avvs/` contracts compiled; shift-left ambiguities reviewed.
- **Exit Criteria:** All child Story `acceptance-test-plan.md` suites passing; `> 80%` deterministic unit coverage; `0` Gitleaks findings; CI green on PR.

### Story-Level Test Estimates
- `AVVS-11` (#11 — Offline IR benchmarks): 7 test outlines + `K`-value/ranking parametrization.
- `AVVS-12` (#12 — Hybrid retrieval A/B matrix): 6 test outlines + `(chunk_size, overlap, mode)` matrix.
- `AVVS-13` (#13 — Arize Phoenix embedding drift): 5 test outlines + dimension/endpoint fallback tests.
