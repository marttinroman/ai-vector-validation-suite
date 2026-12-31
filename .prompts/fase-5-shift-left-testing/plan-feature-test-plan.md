# Fase 5 Execution Plan — Feature Test Plans (`plan-feature-test-plan.md`)

> **Role:** Senior QA Lead — Shift-Left Testing, Test Strategy & Quality Analysis  
> **Reference Prompt:** `.prompts/fase-5-shift-left-testing/feature-test-plan.md` & `README.md`  
> **Selected PM Tool:** **GitHub Projects v2 + GitHub Issues** (`gh issue`, per `.prompts/fase-4-specification/fase-4-project-tool-eval.md`)  
> **Target Stack:** Python 3.11+, `pytest`, DeepEval, RAGAS, Promptfoo (TS/YAML), Pydantic v2 / Zod, Arize Phoenix, `pgvector` / QMD / Qdrant, OpenTelemetry (OpenInference), Langfuse, Garak, PyRIT, DeepTeam, NeMo Guardrails, Playwright MCP, GitHub Actions, Gitleaks.

---

## 1. Adaptation of `feature-test-plan.md` (GitHub-First → Local Mirror)

Because `AVVS` is a CLI / `pytest` / CI evaluation harness (with standalone HTML/Markdown/JSON scorecards and optional self-hosted Docker UIs rather than a multi-page React SaaS web app), the Epic-level Feature Test Plan (FTP) adapts traditional UI/DB checks to **AI-TestOps validation layers**:

| `feature-test-plan.md` Section | AVVS Shift-Left Adaptation |
| --- | --- |
| **PM Tool Sync** | Read local `epic.md` → extract real GitHub Issue (`#5`, `#10`, `#14`, `#18`, `#22`, `#26`) → apply label `test-plan-ready` via `gh issue edit` → post executive FTP comment via `gh issue comment`. |
| **Business Context Analysis** | Map each Epic to Fase 1 Business Model Canvas hypotheses (`H1`–`H3`), Fase 2 KPIs (`< 5 min` PR gate, `>= 85%` judge agreement, `>= 40%` judge token reduction, `0` leaked secrets), Personas (Mateo, Priya, Elena), and User Journeys (`J1`–`J3`). |
| **Technical Architecture Analysis** | Map CLI/Reporting outputs (`scorecard.*`, `triage-summary.md`), Core Python modules (`src/avvs/*`), OpenAPI runner endpoints (`.context/SRS/api-contracts.yaml`), Datasets/Vector Adapters (`datasets/*`, `VectorStoreAdapter`), and External/Docker integrations. |
| **Risk Analysis** | Identify concrete Technical Risks (metric drift, rate-limit flakiness, dimensionality mismatch, token loops), Business Risks (false-green hallucinations, runaway API bills), and Integration Risks (OTLP redaction, offline Phoenix/Langfuse fallback). |
| **Critical Analysis & PO/Dev Questions** | Proactively surface specification ambiguities, missing boundary rules, and pre-implementation story improvements *before* Fase 6/7 coding begins. |
| **Test Strategy & NFR Validation** | Cover Unit (`> 80%` deterministic math/schemas), Integration (adapters, CLI, OTel in-memory), API Contract (`api-contracts.yaml` parity), E2E CI Pipeline (`pr-merge-gate` / `nightly-sweep`), plus NFR gates (latency, Gitleaks, accessibility on `scorecard.html`). |
| **Local Mirror Output** | `.context/PBI/epics/EPIC-AVVS-{NUM}-{slug}/feature-test-plan.md` |

---

## 2. Target Epics in Execution Order (Macro Context First)

1. **`AVVS-5` (`#5`)** — `EPIC-AVVS-5-core-eval-harness` (*Core Offline LLM & RAG Evaluation Harness*)
2. **`AVVS-10` (`#10`)** — `EPIC-AVVS-10-vector-retrieval-validation` (*Vector, Embedding & Retrieval Validation*)
3. **`AVVS-14` (`#14`)** — `EPIC-AVVS-14-tracing-trajectory-reporting` (*Tracing, Trajectory Grading & Stakeholder Reporting*)
4. **`AVVS-18` (`#18`)** — `EPIC-AVVS-18-adversarial-security-guardrails` (*Adversarial Security, Red Teaming & Guardrail Validation*)
5. **`AVVS-22` (`#22`)** — `EPIC-AVVS-22-two-tier-ci-gates` (*Two-Tier CI/CD Quality Gates & Repo Hygiene*)
6. **`AVVS-26` (`#26`)** — `EPIC-AVVS-26-autonomous-failure-triage` (*Autonomous Failure Triage & MCP Integration*)

> **Ordering Rule:** All 6 Epic `feature-test-plan.md` artifacts and GitHub Issue comments MUST be completed prior to generating the 18 child Story `acceptance-test-plan.md` files so every Story inherits Epic-level risks, integration points, and PO/Dev questions.
