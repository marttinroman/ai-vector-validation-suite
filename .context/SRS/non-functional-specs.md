# Non-Functional Requirements Specification (NFR) — AI Vector Validation Suite (MVP)

> **Stage:** Fase 2 — Software Requirements Specification (SRS)  
> **Inputs:** [executive-summary.md](../PRD/executive-summary.md), [AI-Validation-techs.md](../../docs/architectures/AI-Validation-techs.md)  
> **Note:** Adapted strictly to the Fase 1 AI Validation Suite stack (Python 3.11+, `pytest`, DeepEval, RAGAS, Promptfoo, Arize Phoenix, Langfuse, OpenTelemetry, GitHub Actions, Gitleaks).

---

## 1. Performance & Execution Efficiency

- **PR Merge Gate Runtime:** **< 5 minutes** end-to-end (Gitleaks + deterministic schema/IR checks + 30–50 golden LLM-judged cases) on standard GitHub Actions runners.
- **Deterministic Pre-Judge Check Latency:** **< 2 seconds** per batch of 50 cases for Pydantic v2 / Zod schema, regex policy, and citation verification.
- **Offline IR Benchmark Execution:** **< 10 seconds** to compute `Recall@K`, `Precision@K`, `MRR`, and `NDCG@K` on a 500-query golden dataset in memory.
- **Per-Task Timeout Bound:** Strict configurable timeout (default **30s** per LLM/tool call; **180s** per multi-turn red-team scenario) to prevent hung CI jobs.
- **Judge Cost Efficiency:** Deterministic gates isolate **≥ 50%** of seeded retrieval/schema misses prior to calling paid judge models, reducing PR judge token spend by **≥ 40%**.

---

## 2. Security & Compliance

- **Secret Scanning:** **Gitleaks** enforced on every PR and commit hook — target **0 leaked API keys or MCP credentials**.
- **Credential Handling:** All LLM, vector DB, and MCP credentials injected strictly via environment variables / CI secrets (`.env` gitignored; never logged, printed, or written to OTel span attributes).
- **OWASP & AI RMF Coverage:** Automated adversarial sweeps mapped to **OWASP Top 10 for LLM Applications**, **OWASP Agentic Top 10**, and **NIST AI RMF** (prompt injection, indirect injection via retrieved chunks, MCP tool poisoning, PII/data leakage, excessive agency).
- **Target Isolation:** Red-team probes (`Promptfoo Red Team`, `DeepTeam`, `Garak`, `PyRIT`) restricted exclusively to staging/test/local fixtures—never production endpoints.
- **Supply Chain Integrity:** Exact pinned versions of evaluation frameworks (`deepeval`, `ragas`, `promptfoo`, etc.) in lockfiles / `requirements.txt` to prevent silent metric drift or supply-chain surprises.
- **Data Privacy (Self-Hosted Option):** All tracing and embedding diagnostics (**Langfuse**, **Arize Phoenix**) support 100% local Docker Compose deployment with zero mandatory third-party SaaS data egress.

---

## 3. Scalability & Portability

- **Two-Tier CI Scaling:** Separates fast PR Merge Gates (30–50 cases) from heavy Nightly / Pre-Release Sweeps (multi-turn `pass^k`, full adversarial matrices) so suite growth doesn't inflate commit latency or API spend.
- **Pluggable Vector Adapters:** Uniform adapter interface supporting local **QMD**, **PostgreSQL + `pgvector`**, **Qdrant**, **Chroma**, **Milvus**, and **Pinecone** without rewriting test cases.
- **Vendor-Agnostic Observability:** **OpenTelemetry (OpenInference)** spans allow switching between **Langfuse**, **Arize Phoenix**, or **Braintrust** via exporter configuration alone.
- **Parallelizable Runners:** Stateless `pytest` and Promptfoo test execution ready for horizontal worker sharding (`pytest-xdist` or CI matrix jobs).

---

## 4. Reliability & Determinism

- **CI Reproducibility:** **100%** reproducible pass/fail baseline on the default golden fixture across clean clones (`python3 -m venv` → `pip install` → `pytest`).
- **Judge Calibration Floor:** Automated warning (and optional gate block) if LLM-as-a-Judge agreement against the human-labeled calibration set drops below **85%**.
- **Failure Separation:** Infrastructure/API timeouts (`tool_timeout`, HTTP 429/5xx) must be classified separately from functional regressions (`retrieval_miss`, `prompt_drift`) and security failures (`security_bypass`).
- **Graceful Optional Integrations:** Absence of optional Docker services (Langfuse / Phoenix) or external MCP credentials must degrade gracefully to local JSON/Markdown artifacts without crashing core deterministic/pytest evaluations.
- **Transient Retry Policy:** Bounded exponential backoff (max **3 retries**) on judge API HTTP `429`/`5xx` responses; fail fast on `401`/`403` auth errors.

---

## 5. Reporting & Accessibility

- **Stakeholder Scorecard Format:** Every CI run emits machine-readable (`scorecard.json`) and human-readable (`scorecard.md` + `scorecard.html`) reports.
- **HTML Scorecard Accessibility:** Generated HTML reports follow semantic HTML structure, readable contrast (**≥ 4.5:1**), clear pass/fail text labels (never color-only indicators), and keyboard-navigable tables.
- **Cross-Platform Developer Support:** Runs on macOS (Apple Silicon / Intel), Linux (`ubuntu-latest` CI runners), and Windows/WSL2.

---

## 6. Maintainability & Repo Hygiene

- **Code Quality & Linting:** `eslint` + `prettier` configured for TS/JS/MD/JSON/YAML; `ruff` / `pytest` conventions for Python modules.
- **Strict Input/Output Typing:** **Pydantic v2** (Python) and **Zod / TypeScript strict mode** (TS) for all evaluation schemas, configs, and report payloads.
- **Documentation & Agent Contracts:** Up-to-date `README.md`, `.context/` PRD/SRS docs, `AGENTS.md` / `CLAUDE.md` engineering contracts, and architecture Mermaid diagrams.
- **Unit Test Coverage:** **> 80%** unit coverage target for deterministic scoring helpers (IR metric calculators, citation matchers, schema validators, scorecard generators).
