# Export embedding clusters and drift telemetry to Arize Phoenix

**Tracker Key:** AVVS-13 ([GitHub Issue #13](https://github.com/marttinroman/ai-vector-validation-suite/issues/13))
**Epic:** EPIC-AVVS-10-vector-retrieval-validation (Vector, Embedding & Retrieval Validation — [#10](https://github.com/marttinroman/ai-vector-validation-suite/issues/10))
**Related FR:** `FR-007`
**Priority:** Medium
**Story Points:** 3
**Status:** To Do
**Assignee:** null

---

## User Story

**As a** AI / Agent Engineer (Priya Nair)
**I want to** embedding vectors, similarity distributions, and low-confidence cluster summaries exported to self-hosted Arize Phoenix
**So that** I can visually diagnose retrieval blind spots and embedding drift over time without SaaS lock-in

---

## Scope

### In Scope

- Embedding drift summary calculator (mean cosine similarity, low-similarity tail percentage, dimensionality check).
- OpenInference-compatible exporter targeting `AVVS_PHOENIX_ENDPOINT` (`http://localhost:6006` / `4317`).
- Graceful offline degradation when self-hosted Phoenix Docker container is not running.

### Out of Scope

- Building a custom 3D UMAP frontend (delegated to self-hosted Arize Phoenix UI).

---

## Acceptance Criteria (Gherkin format)

### Scenario 1: Consistent embedding batch computes drift summary and exports cleanly

- **Given:** a batch of 384-dim query/chunk embeddings and a reachable `AVVS_PHOENIX_ENDPOINT`
- **When:** the Phoenix drift exporter runs
- **Then:** telemetry is exported with status `exported = True` and low-similarity cluster counts are returned

### Scenario 2: Mismatched vector dimensions fail validation before export

- **Given:** an embedding batch mixing 384-dim and 768-dim vectors
- **When:** batch validation executes
- **Then:** a dimensionality mismatch error is raised immediately

### Scenario 3: Offline Phoenix service degrades gracefully without crashing CI

- **Given:** `AVVS_PHOENIX_ENDPOINT` is unset or unreachable during a local/CI `pytest` run
- **When:** the exporter attempts to publish embedding telemetry
- **Then:** it logs a non-fatal warning, writes local drift summary JSON, and allows the evaluation run to succeed

---

## Business Rules

- All vectors in an export batch must have identical non-zero dimensionality.
- Optional observability endpoints must never crash core offline `pytest` gates when offline.

---

## Workflow

1. Validate vector dimensions and compute similarity distribution / drift summary.
2. If `AVVS_PHOENIX_ENDPOINT` is configured and healthy, emit OpenInference payload; else write local artifact + warning.

---

## Mockups / Artifacts

- CLI terminal output + structured JSON/Markdown/HTML artifacts (`scorecard.md`, `scorecard.html`, `scorecard.json`, `triage-summary.md`) aligned with `.context/SRS/api-contracts.yaml`.

---

## Technical Notes

### Reporting / CLI Surface

Self-hosted Arize Phoenix UI (`docker compose --profile phoenix up -d`).

### Core Harness / Backend

`src/avvs/observability/phoenix_drift.py`, `tests/test_phoenix_drift.py`.

### Datasets / Vector & Storage

Local `artifacts/embedding_drift.json` fallback.

---

## Dependencies

### Blocked By

- **AVVS-12** ([#12](https://github.com/marttinroman/ai-vector-validation-suite/issues/12) — Run parameterized chunking and dense vs. hybrid BM25/RRF A/B matrices)

### Blocks

- None

### Related Stories

- **AVVS-15** ([#15](https://github.com/marttinroman/ai-vector-validation-suite/issues/15) — Instrument LLM, vector, and MCP tool calls with redacted OpenTelemetry spans)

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

See: `.context/PBI/epics/EPIC-AVVS-10-vector-retrieval-validation/stories/STORY-AVVS-13-phoenix-embedding-drift/acceptance-test-plan.md` (created in Fase 5)

**Test Cases Expected:** Detailed test cases covering happy path, validation/error handling, boundary/edge cases, and secret/security hygiene.

---

## Related Documentation

- **Epic:** `.context/PBI/epics/EPIC-AVVS-10-vector-retrieval-validation/epic.md`
- **PRD:** `.context/PRD/user-journeys.md`, `.context/PRD/mvp-scope.md`
- **SRS:** `.context/SRS/functional-specs.md` (`FR-007`)
- **API Contracts:** `.context/SRS/api-contracts.yaml`
