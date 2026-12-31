# Executive Summary — AI Vector Validation Suite (MVP)

> **Product:** AI Vector Validation Suite (`AVVS`)  
> **Stage:** Fase 2 — Product Requirements Document (PRD)  
> **Inputs:** [business-model.md](../idea/business-model.md), [market-context.md](../idea/market-context.md), [AI-Validation-techs.md](../../docs/architectures/AI-Validation-techs.md)  
> **Tech Stack (Fase 1):** Python 3.11+, `pytest`, DeepEval, RAGAS, Promptfoo (TS/YAML), Inspect AI (optional), Arize Phoenix, `pgvector` / QMD / Qdrant, OpenTelemetry (OpenInference), Langfuse (self-hosted), Promptfoo Red Team, DeepTeam, NVIDIA Garak, Microsoft PyRIT, NeMo Guardrails, Pydantic v2 / Zod, Playwright MCP, GitHub Actions / Azure DevOps, Gitleaks, `AGENTS.md`

---

## 1. Problem Statement

Engineering teams deploying Generative AI systems (RAG pipelines, vector search, and tool-calling agents) operate on **non-deterministic software** that bypasses traditional unit and integration tests. Small changes to system prompts, chunking parameters, embedding models, or foundational LLM weights can silently degrade output quality with zero HTTP 500s or runtime crashes.

In day-to-day delivery, this creates three high-impact production failures:
- **Prompt Drift:** Subtle degradation in accuracy or relevance across model/prompt edits.
- **Hallucinations:** Plausible, authoritative-sounding facts invented outside the retrieved context.
- **Source Faithfulness Erosion:** Poor citation integrity and ungrounded responses across vector databases (Pinecone, Qdrant, Milvus, Chroma, `pgvector`, QMD).

Manual spot-checking cannot scale to pull-request velocity, while uncalibrated single-run LLM-as-a-Judge suites produce noisy false positives, high token bills, and blind spots around indirect prompt injection and MCP tool poisoning. Teams need **code-first, CI-native, vendor-agnostic quality gates** that catch regressions deterministically before merging.

---

## 2. Solution Overview (MVP)

The **AI Vector Validation Suite** is an open-source (MIT), self-hostable evaluation harness that enforces semantic, retrieval, trajectory, and adversarial quality gates inside CI/CD.

- **Deterministic-First Quality Gates:** Validates schemas (**Pydantic v2 / Zod**), exact citation chunks/URLs, policy regexes, and Information Retrieval metrics (`Recall@K`, `Precision@K`, `MRR`, `NDCG@K`) *before* invoking paid LLM judge models.
- **Core Semantic & RAG Harness:** Evaluates outputs in `pytest` (**DeepEval** + **RAGAS**) and YAML/TS (**Promptfoo**) with default CI-blocking thresholds:
  - Semantic Similarity $\ge 0.85$ (cosine distance)
  - Source Faithfulness $\ge 0.90$
  - Answer Relevance $\ge 0.88$
  - Hallucination Detection $= 0$ ungrounded entities/facts
- **Two-Tier CI/CD Execution:** Runs a fast, low-cost **PR Merge Gate** (deterministic checks + 30–50 case golden regression set) on every PR, plus a **Nightly / Pre-Release Sweep** (`pass@k` / `pass^k` consistency checks and multi-turn simulations) to control judge API spend.
- **Vendor-Agnostic Tracing & Stakeholder Scorecards:** Instruments LLM, vector, and MCP tool calls with **OpenTelemetry (OpenInference)**, exporting to self-hosted **Langfuse** and **Arize Phoenix** (embedding drift clustering), and generates Markdown/HTML/JSON scorecards on every CI run (pass rate, hallucination rate, trajectory accuracy, p95 latency, cost per task).
- **Adversarial & Guardrail Delta Checks:** Executes OWASP LLM / Agentic Top 10 and NIST AI RMF sweeps (**Promptfoo Red Team**, **DeepTeam**, **Garak**, **PyRIT**) and compares Attack Success Rate (ASR) vs. latency with and without **NeMo Guardrails**.

---

## 3. Success Metrics (MVP KPIs)

| Category | KPI | Target (MVP) | Measurement Source |
| --- | --- | --- | --- |
| **Execution / Quality** | PR Merge Gate runtime (deterministic + 30–50 golden cases) | **< 5 minutes** | GitHub Actions workflow timing |
| **Reliability / Trust** | LLM-as-a-Judge agreement vs. human-labeled calibration set | **≥ 85% agreement** | Calibration dataset evaluation report |
| **Cost Efficiency** | RAG regressions isolated deterministically pre-judge | **≥ 50% of misses** (`≥ 40%` judge token cost reduction) | CI run breakdown (IR/schema vs. LLM judge) |
| **Security & Hygiene** | Secrets leaked in repo / CI logs | **0 leaked secrets** | Gitleaks CI hook |
| **Adoption / Signal** | Reproducible clone-and-run green baseline + published scorecards | **100% reproducible CI** on default golden fixture | GitHub Actions badge + Step Summary artifacts |

---

## 4. Target Users (Summary)

1. **Senior Agentic SDET / AI QA Lead (Primary):** Extends traditional UI/E2E + API automation pyramids with deterministic retrieval, semantic, and trajectory gates inside CI/CD. *Pain point:* Cannot prove RAG/agent quality or block prompt drift automatically on PRs.
2. **AI / ML & Agent Engineer (Primary):** Ships RAG pipelines, embeddings, and MCP tool-calling agents daily. *Pain point:* Lacks fast, reproducible A/B benchmarks for chunking/hybrid retrieval and spends too much time debugging silent tool-call failures.
3. **Engineering Leader / Security & Hiring Evaluator (Secondary):** Reviews system reliability, OWASP LLM/Agentic coverage, and cost-per-task metrics in regulated or enterprise environments. *Pain point:* Needs clear stakeholder scorecards and vendor-agnostic governance without SaaS lock-in.
