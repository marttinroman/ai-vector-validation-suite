# Fase 3 Plan — Infrastructure Setup (AI Vector Validation Suite)

> **Reference Criteria:** `.prompts/fase-3-infrastructure/fase-3-criterios.md`  
> **Source Stack (Fase 1 & Fase 2):** Python 3.11+, `pytest`, DeepEval, RAGAS, Promptfoo (TS/YAML), Pydantic v2 / Zod, Arize Phoenix, `pgvector` / QMD / Qdrant, OpenTelemetry (OpenInference), Langfuse, Garak, PyRIT, DeepTeam, NeMo Guardrails, Playwright MCP, GitHub Actions, Gitleaks.  
> **Note:** Template prompts targeting Next.js / Supabase / Vercel are adapted to the AVVS evaluation harness stack or explicitly marked as skipped.

---

## 1. Mapping of `.prompts/fase-3-infrastructure/` Files

| Template Prompt | Action for AVVS | Adaptation / Rationale |
| --- | --- | --- |
| `backend-setup.md` | **ADAPT** | Replaced Supabase/Auth/DB tables with Python 3.11+ package foundation (`pyproject.toml`, `requirements.txt`), Pydantic v2 config & core ERD schemas (`src/avvs/`), pluggable vector DB adapter interface, and optional self-hosted `docker-compose.yml` (Arize Phoenix, `pgvector`, Langfuse). |
| `frontend-setup.md` | **SKIP (CLI/CI-first)** | AVVS MVP has no custom web frontend/Design System (`out of scope` in `mvp-scope.md`). Reporting uses Markdown/HTML/JSON scorecards + optional self-hosted Phoenix/Langfuse UIs. |
| `features/supabase-types-setup.md` | **ADAPT** | Replaced with canonical **Pydantic v2** data contracts (`src/avvs/schemas.py`) matching `.context/SRS/architecture-specs.md` ERD and `.context/SRS/api-contracts.yaml`. |
| `features/env-url-setup.md` | **ADAPT** | Implemented multi-environment & endpoint configuration (`src/avvs/config.py`) supporting local/CI/staging targets, thresholds, and optional Langfuse/Phoenix/vector DB URLs via env vars. |
| `features/openapi-setup.md` | **REFERENCE** | Contract already defined in `.context/SRS/api-contracts.yaml` (OpenAPI 3.0.3). Optional HTTP runner server deferred to Fase 7 if needed. |
| `features/api-routes-setup.md` | **DEFER (Fase 7)** | MVP is CLI/`pytest`/Promptfoo-first; custom HTTP routes are out of scope for Phase 3 foundation. |
| `features/bearer-token-support.md` | **DEFER (Fase 7)** | Optional HTTP runner Bearer JWT auth is documented in `api-contracts.yaml` and deferred until an HTTP service is introduced. |
| `readme+system_prompt.md` | **PENDING (Post-Plan)** | Executed only after all tasks in this plan are verified complete. |

---

## 2. Execution Checklist

- [x] **T1 — Python Project Foundation:** Create `pyproject.toml` and `requirements.txt` with pinned core dependencies and extras for eval/vector/OTel/security layers.
- [x] **T2 — Multi-Environment Config:** Create `src/avvs/config.py` with Pydantic v2 settings, default quality-gate thresholds (`similarity >= 0.85`, `faithfulness >= 0.90`, `relevance >= 0.88`, `max_hallucinations = 0`), and env-var bindings.
- [x] **T3 — Canonical Data Contracts:** Create `src/avvs/schemas.py` mirroring the SRS logical ERD and OpenAPI 3.0.3 contract (`GoldenCase`, `GoldenDataset`, `EvalRun`, `CaseResult`, `MetricScore`, `TrajectoryStep`, `Scorecard`, `TriageCluster`).
- [x] **T4 — Pluggable Vector Adapter Base:** Create `src/avvs/adapters/base.py` defining the uniform interface for `pgvector`, `qmd`, `qdrant`, `chroma`, `milvus`, and `pinecone`.
- [x] **T5 — Self-Hosted Observability & Vector Infra:** Create `docker-compose.yml` with profiles for `pgvector`, **Arize Phoenix**, and **Langfuse** ($0/mo local setup).
- [x] **T6 — Two-Tier CI/CD & Secret Hygiene:** Create `.gitleaks.toml` and `.github/workflows/eval.yml` (PR Merge Gate + scheduled Nightly Sweep + Gitleaks).
- [x] **T7 — Declarative TS/YAML Runner Skeleton:** Create `promptfooconfig.yaml` base configuration matching Fase 1/2 dual-runner architecture.
- [x] **T8 — Infrastructure Documentation:** Create `.context/infrastructure-setup.md` and `.context/backend-setup.md` documenting setup, env vars, and verification steps.

---

## 3. Out of Scope for Fase 3 (Moves to Fase 4–7)

- Feature-specific evaluation suites (`EPIC-AVVS-01`–`06` test implementations, IR math calculators, red-team payloads, autonomous triage agent logic).
- Golden datasets and human-labeled calibration sets.
- Custom HTTP runner API endpoints.
