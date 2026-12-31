# Acceptance Test Plan: STORY-AVVS-12-hybrid-retrieval-matrix — Run parameterized chunking and dense vs. hybrid BM25/RRF A/B matrices

**Date:** 2026-12-30
**QA Engineer:** AI-TestOps Shift-Left QA
**Story Tracker Key:** AVVS-12 ([GitHub Issue #12](https://github.com/marttinroman/ai-vector-validation-suite/issues/12))
**Parent Epic:** EPIC-AVVS-10-vector-retrieval-validation (Vector, Embedding & Retrieval Validation — [#10](https://github.com/marttinroman/ai-vector-validation-suite/issues/10))
**Related SRS Requirement:** `FR-006`
**Status:** Approved (Shift-Left Reviewed)

---

## Phase 0: Triage & Test Data Feasibility

### Triage Evaluation
- **Veto / Risk Trigger:** REQUIRE Veto — Reciprocal Rank Fusion (`RRF`) formula + Vector Store Adapter integration
- **Triage Decision:** **Full Testing + Extended Edge Cases**

### Test Data Feasibility Check
| AC / Scenario | Precondition Needed | Data Obtainable? | Pattern | Notes |
| --- | --- | --- | --- | --- |
| AC1 (A/B Matrix Delta) | Mini technical corpus (10 docs) + lexical/semantic queries | Yes | Generate (In-Memory Adapter) | Hybrid RRF beats dense-only on exact error-code queries |
| AC2 (Overlap >= Size) | `chunk_size=256, chunk_overlap=256` | Yes | Generate (Invalid Grid Cell) | Fails fast pre-indexing |
| AC3 (Offline Adapter) | Mock unhealthy `pgvector` adapter | Yes | Modify (`healthcheck() -> False`) | Verifies remediation message |

---

## Step 1: Critical Analysis

### Business Context
- **Primary Persona:** Priya Nair (AI / Agent Engineer) — runs chunking & hybrid RRF A/B experiments across vector stores
- **Secondary Persona:** Mateo Silva (Senior Agentic SDET) — validates pluggable `VectorStoreAdapter` parity
- **Value Proposition & KPI Impact:** Quantifies whether hybrid BM25 + dense RRF or chunk-overlap changes genuinely improve `Recall@K` and `MRR`.
- **Related User Journey:** Journey 2 (Step 1 & 4) — Parameterized A/B Retrieval Matrix & Re-run After Tuning

### Technical Context
- **Core Modules / Files:** `src/avvs/retrieval/matrix.py`, `src/avvs/adapters/memory.py`, `src/avvs/adapters/base.py`
- **Runner API / CLI Surface:** `POST /api/retrieval/benchmarks` (`mode: dense | bm25 | hybrid_rrf`, `chunkSize`, `chunkOverlap`)
- **Overall Complexity:** **High** — Sliding-window chunking invariants, BM25 + dense RRF (`1 / (60 + rank)`) fusion, deterministic tie-breaking, and adapter healthchecks.

### Inherited Epic Context (From `EPIC-AVVS-10-vector-retrieval-validation/feature-test-plan.md`)
- **Inherited Epic Risks Applicable to This Story:**
  - Non-deterministic tie-breaking on equal RRF scores (`EPIC-AVVS-10` Improvement 1).
  - Offline local `pgvector` container failing default PR clones (`EPIC-AVVS-10` Business Risk 1).
- **Epic Refinement Guidance Applied:** Use `k_rrf = 60` and break score ties deterministically by `chunk_id` ascending.

---

## Step 2: Story Quality Analysis (Shift-Left Findings)

### Ambiguity Identified & Proposed Resolution
- **Ambiguity:** Infinite loop risk in sliding-window chunker if `step = chunk_size - chunk_overlap <= 0`.
- **Recommended Resolution (Pre-Implementation):** Enforce strict `0 <= chunk_overlap < chunk_size` invariant so forward stride is always `>= 1`.

### Missing Information / Gap Identified
- **Gap:** Remediation message format when `adapter.healthcheck()` returns `False`.
- **Recommended Addition:** Include adapter name and Docker Compose hint (`docker compose --profile vector up -d`) in `AdapterUnavailableError`.

### Uncovered Edge Case Discovered During Shift-Left Review
- **Scenario:** Equal RRF fused scores between two chunks (e.g., Chunk A is rank 1 dense / rank 3 BM25; Chunk B is rank 3 dense / rank 1 BM25 -> identical RRF score).
- **Expected Deterministic Behavior:** Deterministic secondary sort by `chunk_id` ascending guarantees identical top-K ordering across runs and OSes.
- **Criticality:** High — included below as **Scenario 4** and covered in Test Outlines.

### Testability Validation
- **Testable as Refined?** Yes — 100% deterministic offline testability via synthetic golden fixtures and mock transports (zero mandatory paid API calls in unit/PR tests).

---

## Step 3: Refined Acceptance Criteria

Read baseline scenarios in [story.md](story.md) alongside these shift-left refinements:
1. **Scenario 1 (Positive Happy Path):** Deterministic execution with exact input fixtures, schema-validated outputs, and POSIX exit code `0`.
2. **Scenario 2 (Negative Validation / Breach):** Exact error classification (`ValidationError` or canonical `FailureBucket`) with zero silent fallthrough.
3. **Scenario 3 (Boundary / Resilience):** Exact inclusive/exclusive threshold boundaries and graceful degradation when optional services are offline.
4. **Scenario 4 (Shift-Left Edge Case — Pre-Dev Alignment):** Equal RRF fused scores between two chunks (e.g., Chunk A is rank 1 dense / rank 3 BM25; Chunk B is rank 3 dense / rank 1 BM25 -> identical RRF score). -> **Then:** Deterministic secondary sort by `chunk_id` ascending guarantees identical top-K ordering across runs and OSes.

---

## Step 4: Test Design

### Parametrization Matrix: Chunking & Retrieval Mode Grid Matrix

| chunk_size | chunk_overlap | mode | expected_valid |
| --- | --- | --- | --- |
| `512` | `64` | `dense` | `True` |
| `512` | `64` | `bm25` | `True` |
| `512` | `64` | `hybrid_rrf` | `True` |
| `256` | `256` | `hybrid_rrf` | `False` |
| `256` | `300` | `dense` | `False` |

---

### Test Outlines (`Should <BEHAVIOR> <CONDITION>`)

#### 1. **Should produce side-by-side recall and latency deltas across dense, BM25, and hybrid RRF matrix cells**

- **Related Scenario:** Scenario 1 (Positive Happy Path)
- **Type:** Positive | **Priority:** High | **Test Level:** Integration | **Parametrized:** Yes (Rows 1–3)

**Preconditions:**
- In-memory `VectorStoreAdapter` loaded with 10-doc fixture corpus and golden IR queries.

**Test Steps:**
1. Execute `run_retrieval_matrix(corpus, golden_ir, grid=[dense, bm25, hybrid_rrf])`.
2. Inspect Markdown and JSON delta report.

**Expected Result:**
- Report lists all 3 cells with `Recall@5`, `MRR`, `NDCG@5`, and delta vs cell 0 (`dense`); `hybrid_rrf` achieves `>=` recall on mixed lexical/semantic queries.

**Test Data:**
```json
{"grid": [{"chunk_size": 512, "chunk_overlap": 64, "mode": "dense"}, {"chunk_size": 512, "chunk_overlap": 64, "mode": "hybrid_rrf"}]}
```

**Post-conditions:**
- No untracked state mutations outside temporary test directories (`tmp_path`); zero leaked credentials in logs or spans.

---

#### 2. **Should reject matrix configuration when chunk_overlap is greater than or equal to chunk_size**

- **Related Scenario:** Scenario 2 (Negative — Infinite Stride Guard)
- **Type:** Negative | **Priority:** High | **Test Level:** Unit | **Parametrized:** Yes (Rows 4–5)

**Preconditions:**
- Grid cell with `chunk_overlap >= chunk_size`.

**Test Steps:**
1. Validate `RetrievalMatrixConfig` / `chunk_text(text, chunk_size=256, chunk_overlap=256)`.

**Expected Result:**
- Raises `ValueError` (`chunk_overlap must be < chunk_size`) immediately.

**Test Data:**
```json
{"chunk_size": 256, "chunk_overlap": 256}
```

**Post-conditions:**
- No untracked state mutations outside temporary test directories (`tmp_path`); zero leaked credentials in logs or spans.

---

#### 3. **Should break equal RRF score ties deterministically and fail cleanly on unhealthy adapter**

- **Related Scenario:** Scenario 3 & 4 (Healthcheck & Tie-Break Determinism)
- **Type:** Edge Case | **Priority:** Medium | **Test Level:** Unit | **Parametrized:** No

**Preconditions:**
- Symmetric dense/BM25 rankings (`c_alpha` rank 1/3, `c_beta` rank 3/1) + mock unhealthy adapter.

**Test Steps:**
1. Run `reciprocal_rank_fusion([["c_alpha","x","c_beta"], ["c_beta","y","c_alpha"]])` 10 times.
2. Run matrix against adapter with `healthcheck() == False`.

**Expected Result:**
- RRF always orders `["c_alpha", "c_beta", ...]` identically; unhealthy adapter raises `AdapterUnavailableError` mentioning `docker compose --profile vector up -d`.

**Test Data:**
```json
{"k_rrf": 60, "ranks_a": ["c_alpha", "x", "c_beta"], "ranks_b": ["c_beta", "y", "c_alpha"]}
```

**Post-conditions:**
- No untracked state mutations outside temporary test directories (`tmp_path`); zero leaked credentials in logs or spans.

---

## Step 5: QA Feedback Report (For PO & Dev Before Fase 6/7)

1. **Adopt Ambiguity Resolution:** Enforce strict `0 <= chunk_overlap < chunk_size` invariant so forward stride is always `>= 1`.
2. **Close Specification Gap:** Include adapter name and Docker Compose hint (`docker compose --profile vector up -d`) in `AdapterUnavailableError`.
3. **Guard Shift-Left Edge Case in Implementation:** Deterministic secondary sort by `chunk_id` ascending guarantees identical top-K ordering across runs and OSes.
