# Feature Implementation Plan: AVVS-10 - Vector, Embedding & Retrieval Validation

## Overview

Esta feature implementa **Vector, Embedding & Retrieval Validation** dentro de AI Vector Validation Suite.

**Alcance**
- AVVS-11 (FR-005): As a AI / Agent Engineer (Priya Nair), I want to deterministic offline IR benchmarks (`Recall@K`, `Precision@K`, `MRR`, `NDCG@K`) evaluated against versioned `(query -> expected_chunk_ids)` golden datasets, so that retrieval regressions are isolated before LLM generation or paid judge calls occur.
- AVVS-12 (FR-006): As a AI / Agent Engineer (Priya Nair), I want to parameterized A/B comparison runs across chunk sizes/overlaps and dense vs. BM25 vs. hybrid Reciprocal Rank Fusion (RRF) retrieval over pluggable vector adapters, so that I can assert measurable recall and latency deltas when tuning retrieval pipelines.
- AVVS-13 (FR-007): As a AI / Agent Engineer (Priya Nair), I want to embedding vectors, similarity distributions, and low-confidence cluster summaries exported to self-hosted Arize Phoenix, so that I can visually diagnose retrieval blind spots and embedding drift over time without SaaS lock-in.

**Stack técnico**
- Backend: Python 3.11+, Pydantic v2, pytest
- TypeScript/YAML: Promptfoo and YAML configuration where applicable
- Data: Git-versioned fixtures and pluggable vector adapters
- Observability: OpenTelemetry/OpenInference, optional Langfuse/Phoenix
- Security: Gitleaks, bounded red-team runners, secret redaction
- CI: GitHub Actions/Azure DevOps
- Testing: pytest, pytest-cov, Ruff

## Technical Decisions

### Decision 1: Contract-first Pydantic v2
**Chosen:** Use canonical models in `src/avvs/schemas.py` and settings in `src/avvs/config.py`.

**Reasoning**
- ✅ Shared CLI, HTTP, pytest, and report contracts.
- ✅ Fail-fast validation before provider or database calls.
- ❌ Trade-off: External YAML/TypeScript contracts require explicit parity checks.

**Implementation notes**
- Use enums for stages, tiers, and failure buckets.
- Validate ranges, identifiers, timestamps, and collections.
- Serialize JSON with `model_dump(mode="json")`.

### Decision 2: Deterministic-first execution
**Chosen:** Run schema, citation, regex, budget, and IR checks before judge or adversarial stages.

**Reasoning**
- ✅ Reduces paid judge usage and latency.
- ✅ Provides exact `judge_skipped` and failure-bucket behavior.
- ❌ Trade-off: Requires an explicit stage orchestrator.

**Implementation notes**
- Respect `AVVS_FAIL_FAST_ON_DETERMINISTIC`.
- Do not classify provider/network failures as functional regressions.
- Flush artifacts before non-zero exit.

### Decision 3: Pinned dependencies and secrets
**Chosen:** Pin evaluation/core dependencies and source credentials only from environment variables or CI secrets.

**Reasoning**
- ✅ Prevents silent metric-score drift.
- ✅ Reproduces local and CI behavior.
- ❌ Trade-off: Upgrades require calibration fixtures and lockfile review.

### Decision 4: Artifact-first reporting
**Chosen:** Emit JSON, Markdown, HTML, and GitHub Step Summary output in CI.

**Reasoning**
- ✅ Machine-readable and human-reviewable evidence.
- ✅ Supports baseline and triage workflows.
- ❌ Trade-off: Formatter modules need a shared canonical result model.

## Types & Type Safety

Canonical types:
- `src/avvs/schemas.py`: `EvalRun`, `CaseResult`, `MetricScore`, `Scorecard`, `TriageCluster`
- `src/avvs/config.py`: `AVVSSettings`, `QualityThresholds`
- `.context/SRS/api-contracts.yaml`: HTTP request/response contracts

All stories must reuse these types, avoid ad hoc dictionaries, and update OpenAPI contracts for HTTP-facing changes.

## UI/UX Design Strategy

No graphical UI is required. User surfaces are CLI terminal output, GitHub Step Summary, Markdown/HTML/JSON reports, and optional PR comments.

Reporting must lead with status, list exact failed case IDs and metric deltas, separate infrastructure from functional/security failures, and redact secrets.

## Architecture & File Structure

```text
src/avvs/
├── config.py
├── schemas.py
├── cli.py
├── evaluators/
├── adapters/
├── reporting/
└── triage/
datasets/
artifacts/
tests/
.github/workflows/
```

Feature-specific logic stays in dedicated modules; shared orchestration, contracts, and formatters remain domain-neutral.

## Story Dependencies & Delivery Order
- AVVS-11: As a AI / Agent Engineer (Priya Nair), I want to deterministic offline IR benchmarks (`Recall@K`, `Precision@K`, `MRR`, `NDCG@K`) evaluated against versioned `(query -> expected_chunk_ids)` golden datasets, so that retrieval regressions are isolated before LLM generation or paid judge calls occur.
- AVVS-12: As a AI / Agent Engineer (Priya Nair), I want to parameterized A/B comparison runs across chunk sizes/overlaps and dense vs. BM25 vs. hybrid Reciprocal Rank Fusion (RRF) retrieval over pluggable vector adapters, so that I can assert measurable recall and latency deltas when tuning retrieval pipelines.
- AVVS-13: As a AI / Agent Engineer (Priya Nair), I want to embedding vectors, similarity distributions, and low-confidence cluster summaries exported to self-hosted Arize Phoenix, so that I can visually diagnose retrieval blind spots and embedding drift over time without SaaS lock-in.

## Shared Implementation Checklist
- [ ] Load and validate all configuration and datasets before external work.
- [ ] Implement stage ordering and canonical failure buckets.
- [ ] Add unit coverage for boundaries, malformed inputs, and edge cases.
- [ ] Add integration coverage for CLI and HTTP contracts.
- [ ] Add JSON/Markdown/HTML artifact assertions.
- [ ] Verify secret redaction and Gitleaks hygiene.
- [ ] Preserve PR/runtime and cost caps.
- [ ] Update child story plans and test traceability.

## Test Coverage Strategy
- Map every epic acceptance criterion to child stories.
- Keep 30–50-case PR datasets separate from heavy nightly suites.
- Mock external calls in unit and PR tests.
- Use seeded golden fixtures for reproducibility.
- Assert POSIX exit codes `0`/`1` and artifact presence on success and failure.

## NFRs & Risk Controls
- Reproducibility: pinned dependencies and versioned fixtures.
- Resilience: graceful optional-service/provider behavior.
- Security: no credentials in source, logs, spans, or artifacts.
- Performance: explicit task/job timeouts and tier budgets.
- Observability: run ID, git SHA, stage, latency, token/cost fields where available.

## Traceability
- Epic: `.context/PBI/epics/EPIC-AVVS-10-vector-retrieval-validation/epic.md`
- Feature test plan: `.context/PBI/epics/EPIC-AVVS-10-vector-retrieval-validation/feature-test-plan.md`
- SRS: `.context/SRS/functional-specs.md`
- Architecture: `.context/SRS/architecture-specs.md`
- API: `.context/SRS/api-contracts.yaml`
