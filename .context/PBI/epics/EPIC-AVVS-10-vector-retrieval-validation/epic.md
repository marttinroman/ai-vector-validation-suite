# Vector, Embedding & Retrieval Validation

**Tracker Key:** AVVS-10 ([GitHub Issue #10](https://github.com/marttinroman/ai-vector-validation-suite/issues/10))
**Status:** To Do
**Priority:** CRITICAL
**Phase:** Phase 1: Foundation (Sprint 1-2)
**Total Story Points:** 13 SP

---

## Epic Description

Validates the vector and retrieval layer deterministically *before* any LLM generation takes place, differentiating AVVS from generic prompt-testing harnesses.

Provides offline Information Retrieval (IR) calculators (`Recall@K`, `Precision@K`, `MRR`, `NDCG@K`), parameterized A/B comparison matrices across chunking strategies and dense vs. hybrid BM25 + Reciprocal Rank Fusion (RRF) retrieval over pluggable vector store adapters, and OpenInference embedding drift exports to self-hosted Arize Phoenix.

**Business Value:**
Isolates >= 50% of RAG regressions as deterministic retrieval misses without paying for LLM judge calls, enabling engineers to prove measurable recall gains when tuning chunking, embeddings, or vector stores.

---

## User Stories

1. **AVVS-11** ([#11](https://github.com/marttinroman/ai-vector-validation-suite/issues/11)) — `FR-005` (5 SP) — As a AI / Agent Engineer (Priya Nair), I want to deterministic offline IR benchmarks (`Recall@K`, `Precision@K`, `MRR`, `NDCG@K`) evaluated against versioned `(query -> expected_chunk_ids)` golden datasets, so that retrieval regressions are isolated before LLM generation or paid judge calls occur.
2. **AVVS-12** ([#12](https://github.com/marttinroman/ai-vector-validation-suite/issues/12)) — `FR-006` (5 SP) — As a AI / Agent Engineer (Priya Nair), I want to parameterized A/B comparison runs across chunk sizes/overlaps and dense vs. BM25 vs. hybrid Reciprocal Rank Fusion (RRF) retrieval over pluggable vector adapters, so that I can assert measurable recall and latency deltas when tuning retrieval pipelines.
3. **AVVS-13** ([#13](https://github.com/marttinroman/ai-vector-validation-suite/issues/13)) — `FR-007` (3 SP) — As a AI / Agent Engineer (Priya Nair), I want to embedding vectors, similarity distributions, and low-confidence cluster summaries exported to self-hosted Arize Phoenix, so that I can visually diagnose retrieval blind spots and embedding drift over time without SaaS lock-in.

---

## Scope

### In Scope

- Deterministic offline IR metrics (`Recall@K`, `Precision@K`, `MRR`, `NDCG@K`) over versioned `(query -> expected_chunk_ids)` golden datasets.
- Parameterized A/B matrix runner testing chunk sizes/overlaps and `dense` vs `bm25` vs `hybrid_rrf` retrieval across pluggable `VectorStoreAdapter` implementations (in-memory/QMD baseline + `pgvector`/`qdrant` adapters).
- Embedding cluster and similarity drift export to self-hosted Arize Phoenix with graceful fallback when Phoenix is offline.

### Out of Scope (Future)

- Managed cloud vector DB provisioning via Terraform/Pulumi.
- Training custom embedding models from scratch.

---

## Acceptance Criteria (Epic Level)

1. IR calculator computes `Recall@K`, `Precision@K`, `MRR`, and `NDCG@K` on a 500-query synthetic/golden dataset in `< 10 seconds`.
2. Parameterized A/B matrix produces a side-by-side Markdown/JSON delta report comparing dense vs. hybrid RRF configs.
3. Phoenix exporter emits valid OpenInference embedding payloads when `AVVS_PHOENIX_ENDPOINT` is reachable and degrades gracefully with a warning when offline.

---

## Related Functional Requirements

- **FR-005:** Compute offline Information Retrieval (IR) benchmarks
- **FR-006:** Run parameterized chunking and dense vs. hybrid retrieval A/B matrices
- **FR-007:** Export embedding clusters and drift telemetry to Arize Phoenix

See: `.context/SRS/functional-specs.md`

---

## Technical Considerations

- **Adapter Contract:** Extends `VectorStoreAdapter` and `RetrievedChunk` in `src/avvs/adapters/base.py`.
- **Pure-Python Math:** IR metrics (`Recall@K`, `Precision@K`, `MRR`, `NDCG@K`) implemented deterministically with `math.log2` so core benchmarks require zero heavy GPU dependencies.
- **Self-Hosted Infra:** Integrates with `pgvector` and `phoenix` profiles in `docker-compose.yml`.

---

## Dependencies

### External Dependencies

- Optional local Docker services (`pgvector`, `Arize Phoenix`) for live integration profiles

### Internal Dependencies

- Fase 3 `src/avvs/adapters/base.py` and `docker-compose.yml`

### Blocks

- **AVVS-14** ([#14](https://github.com/marttinroman/ai-vector-validation-suite/issues/14) — Tracing, Trajectory Grading & Stakeholder Reporting), **AVVS-22** ([#22](https://github.com/marttinroman/ai-vector-validation-suite/issues/22) — Two-Tier CI/CD Quality Gates & Repo Hygiene), **AVVS-26** ([#26](https://github.com/marttinroman/ai-vector-validation-suite/issues/26) — Autonomous Failure Triage & MCP Integration)

---

## Success Metrics

### Functional Metrics

- 500-query IR benchmark completes in `< 10s` in memory.
- `> 85%` unit test coverage on IR math and RRF fusion logic.

### Business Metrics

- `>= 50%` of seeded RAG misses caught at the IR layer prior to LLM judge execution.

---

## Risks & Mitigations

| Risk | Impact | Probability | Mitigation |
| --- | --- | --- | --- |
| Embedding dimensionality mismatch across vector store adapters | Medium | Medium | Validate batch vector dimensionality deterministically before indexing or Phoenix export. |

---

## Testing Strategy

See: `.context/PBI/epics/EPIC-AVVS-10-vector-retrieval-validation/feature-test-plan.md` (created in Fase 5)

### Test Coverage Requirements

- **Unit Tests:** `> 80%` coverage on deterministic evaluators, calculators, schemas, and formatters.
- **Integration Tests:** Adapter contracts, golden dataset loaders, CLI & scorecard pipelines.
- **CI Quality Gate Validation:** End-to-end execution inside GitHub Actions (`pr-merge-gate` / `nightly-sweep`).

---

## Implementation Plan

See: `.context/PBI/epics/EPIC-AVVS-10-vector-retrieval-validation/feature-implementation-plan.md` (created in Fase 6)

### Recommended Story Order

1. **AVVS-11** — Compute deterministic offline IR metrics (Recall@K, Precision@K, MRR, NDCG@K) (5 SP)
2. **AVVS-12** — Run parameterized chunking and dense vs. hybrid BM25/RRF A/B matrices (5 SP)
3. **AVVS-13** — Export embedding clusters and drift telemetry to Arize Phoenix (3 SP)

### Estimated Effort

- **Development:** 1 sprint
- **Testing & Calibration:** 0.5 sprint
- **Total:** 1.5 sprints (13 SP)

---

## Related Documentation

- **PRD:** `.context/PRD/executive-summary.md`, `.context/PRD/mvp-scope.md`
- **SRS:** `.context/SRS/functional-specs.md`
- **Architecture:** `.context/SRS/architecture-specs.md`
- **API Contracts:** `.context/SRS/api-contracts.yaml`
