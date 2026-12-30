# Business Model Canvas — AI Vector Validation Suite (MVP)

> **Industry / Vertical:** AI Engineering, DevTools & Automated QA (AI-TestOps / LLM-Ops)  
> **Product Type:** Open-Source-First Evaluation & Benchmarking Harness (Python + TypeScript/YAML)  
> **License:** MIT  
> **Date:** 2026-12-30  

---

## Problem Statement

Software engineering teams shipping Generative AI applications (RAG pipelines, vector search, and tool-calling agents) operate on **non-deterministic systems** that break traditional unit and integration testing. A minor change to a system prompt, chunking strategy, embedding model, or foundational LLM weight can silently degrade output quality without raising a single HTTP 500 or runtime exception. In production, this manifests as three critical failure modes: **prompt drift**, **hallucinations** (fabricating authoritative-sounding facts absent from retrieved context), and **source faithfulness erosion** across vector databases (Pinecone, Qdrant, Milvus, Chroma, `pgvector`, QMD).

Manual spot-checking does not scale across pull requests, and single-run accuracy checks mask consistency issues and adversarial vulnerabilities (direct/indirect prompt injection, MCP tool poisoning, PII leakage). Teams need **code-first, CI-ready evaluation pipelines** that combine deterministic assertions (schemas, citations, IR metrics) with calibrated statistical scoring (LLM-as-a-Judge, `pass@k`/`pass^k`), tracing, and security gates—before regressions reach production.

The **AI Vector Validation Suite** solves this by providing an opinionated, open-source, self-hostable evaluation harness that enforces measurable semantic, retrieval, trajectory, and safety quality gates directly inside CI/CD (GitHub Actions / Azure DevOps) with zero vendor lock-in.

---

## Business Model Canvas

### 1. Customer Segments
- **Primary (MVP Focus):**
  - **AI/ML & Agentic Engineering Teams (Seed to Enterprise):** Engineers shipping RAG and multi-step agent apps who need automated PR quality gates instead of ad-hoc notebook checks.
  - **Senior QA Automation Engineers, Agentic SDETs & AI QA Leads:** Practitioners extending existing UI/E2E + API test pyramids with a dedicated AI/Vector validation layer.
- **Secondary:**
  - **Technical Hiring Managers & Engineering Leaders (Regulated / Enterprise):** Decision-makers evaluating proven AI-TestOps architectures (OWASP LLM/Agentic Top 10, NIST AI RMF, stakeholder scorecards) and adopting standardized internal eval harnesses.

### 2. Value Propositions
- **CI-Native Semantic Quality Gates (Not Manual Spot-Checks):** Blocks regressed PRs automatically using configurable default thresholds:
  - Semantic Similarity $\ge 0.85$ (cosine distance)
  - Source Faithfulness $\ge 0.90$
  - Answer Relevance $\ge 0.88$
  - Hallucination Detection $= 0$ ungrounded entities/facts
- **Vector & Retrieval-First Differentiation:** Validates the retrieval layer deterministically *before* LLM generation (`Recall@K`, `Precision@K`, `MRR`, `NDCG@K`, chunking & hybrid BM25/RRF A/B matrices, and embedding drift detection via Arize Phoenix).
- **Cost-Controlled Two-Tier CI Execution:**
  - **PR Merge Gate (Fast & Cheap):** Deterministic schema/IR assertions + 30–50 case golden LLM-judged regression set.
  - **Nightly / Pre-Release Sweep:** Multi-turn simulations, `pass^k` stability checks, and adversarial red-team sweeps.
- **Full-Stack, Vendor-Agnostic Observability & Safety:** Combines **OpenTelemetry (OpenInference)** tracing, self-hostable **Langfuse** / **Arize Phoenix** telemetry, tool-call trajectory grading, and automated **OWASP LLM/Agentic Top 10** adversarial checks (**Promptfoo Red Team**, **DeepTeam**, **Garak**, **PyRIT**, **NeMo Guardrails** delta testing).
- **Dual-Ecosystem Coverage:** Pairs Python (`pytest` + **DeepEval** + **RAGAS** + optional **Inspect AI**) with TypeScript/YAML (**Promptfoo** + **Playwright MCP** + **Pydantic v2 / Zod**).

### 3. Channels
- **Open-Source Discovery:** GitHub repository (`marttinroman/ai-vector-validation-suite`), README quickstart, CI badges, and reproducible sample benchmarks.
- **Technical Content & Portfolio:** Case studies, architecture notes, and demo scorecards published on `marttinroman.github.io` and LinkedIn.
- **Community & Ecosystem Integration:** Plug-and-play templates for GitHub Actions, Azure DevOps, and AI-coding workflows (`AGENTS.md` / `CLAUDE.md` compatible with Claude Code, Codex, and Cursor).

### 4. Customer Relationships
- **Self-Service & Documentation-Driven:** Clone-and-run setup (`python3 -m venv`, `pip install -r requirements.txt`, `pytest tests/ -v`) with zero sales friction.
- **Community-Supported (Open Source):** GitHub Issues, Pull Requests, and transparent benchmark definitions.
- **Advisory / Technical Showcase (Secondary):** Direct consulting or hiring-team walkthroughs demonstrating production-ready AI-TestOps implementation patterns.

### 5. Revenue Streams
> *MVP operates under an Open-Source (MIT) portfolio/adoption model—zero direct license fee during validation.*
- **Immediate Value (MVP — $0 Direct Software Revenue):** Portfolio authority, open-source adoption, and high-signal positioning for Senior Agent Engineer / Agentic SDET / AI QA Lead opportunities and technical collaborations.
- **Viable Monetization Paths (Only Post-Validation, Out of MVP Scope):** Paid implementation/integration sprints for teams adopting the suite internally, or custom domain golden-dataset curation & CI hardening retainers.

### 6. Key Resources
- **Open-Source Core Stack (All Permissive / Self-Hostable):**
  - *Offline Evals:* **DeepEval** (Apache 2.0), **RAGAS** (Apache 2.0), **Promptfoo** (MIT), **Inspect AI** (MIT).
  - *Vector & Retrieval:* **Arize Phoenix** (ELv2), **PostgreSQL + `pgvector`**, **QMD**, **Qdrant** / Chroma / Milvus / Pinecone adapters.
  - *Observability & Tracing:* **OpenTelemetry (OpenInference)**, **Langfuse** (MIT, self-hosted via Docker), **Braintrust** (`bt eval` option).
  - *Adversarial & Guardrails:* **Promptfoo Red Team**, **DeepTeam**, **NVIDIA Garak**, **Microsoft PyRIT**, **NeMo Guardrails** / **Guardrails AI**.
  - *CI/CD & Repo Hygiene:* **GitHub Actions / Azure DevOps**, **Playwright MCP**, **Pydantic v2 / Zod**, **Gitleaks**, `AGENTS.md` / `CLAUDE.md`.
- **Golden Calibration Datasets:** Versioned `(query → expected_chunk_ids)` IR sets and human-labeled calibration sets to measure LLM-as-a-Judge agreement.
- **Engineering Expertise:** Senior QA Automation / SDET / AI-TestOps domain knowledge (author/maintainer).

### 7. Key Activities
- **Implement & Maintain Modular Eval Harnesses:** Keep deterministic checks (schema, regex, citations, IR) strictly separated from statistical LLM-judged checks (`pass@k` / `pass^k`).
- **Build Two-Tier CI Pipelines:** Configure fast PR merge gates (30–50 golden cases) and scheduled nightly sweeps with pinned framework versions to prevent silent score drift.
- **Automate Stakeholder Scorecards:** Generate Markdown/HTML/JSON CI artifacts reporting grounded pass rate, hallucination rate, trajectory accuracy, p95 latency, and cost per evaluated task.
- **Run Adversarial & Guardrail Delta Benchmarks:** Measure Attack Success Rate (ASR) with and without guardrails versus added latency.
- **Maintain Agent-Ready Repo Hygiene:** Keep `AGENTS.md` contracts, secret-scanning hooks (Gitleaks), and autonomous triage workflows (Playwright MCP) current.

### 8. Key Partners
- **Open-Source Eval & Observability Maintainers:** DeepEval, RAGAS, Promptfoo, UK AISI (Inspect AI), Arize Phoenix, Langfuse, OpenTelemetry/OpenInference communities.
- **Vector Store & Database Ecosystems:** Qdrant, Pinecone, Milvus, Chroma, PostgreSQL/`pgvector`, QMD.
- **CI/CD & AI-Coding Platforms:** GitHub (Actions, Step Summaries, PR comments), Azure DevOps, Docker.
- **LLM & Embedding Model Providers:** Open-weights/local runners and commercial API providers used as models-under-test or judge models.

### 9. Cost Structure
- **MVP Infrastructure & Software Licensing:** **$0/month** fixed cost (100% open-source core + self-hostable Docker services for Langfuse/Phoenix + GitHub Actions free tier for public repos).
- **Variable API / Judge-Model Costs:** Usage-based LLM/embedding tokens for evaluation runs—controlled strictly via the two-tier strategy (small 30–50 case golden set on PRs; full sweeps nightly) and optional local embeddings/models.
- **Maintainer Time:** Primary investment—engineering hours for building harnesses, curating golden datasets, pinning versions, and documenting benchmarks.
- **Security & Compliance Overhead:** Minimal; mitigated early with automated **Gitleaks** secret scanning and pinned dependency versions in CI.

---

## MVP Hypotheses to Validate

1. **H1 — CI Gate Adoption & Actionability (Problem-Solution Fit):**
   *If* teams run a deterministic + golden-set (30–50 cases) evaluation gate on every PR with clear Markdown/HTML scorecards and default thresholds (`similarity ≥ 0.85`, `faithfulness ≥ 0.90`, `relevance ≥ 0.88`, `0 hallucinations`), *then* they will catch prompt/retrieval regressions before merge in **< 5 minutes** per PR with **≥ 85% agreement** between LLM-as-a-Judge scores and human labels on the calibration set.

2. **H2 — Retrieval-First Cost & Noise Reduction (Differentiation Fit):**
   *If* retrieval quality (`Recall@K`, `MRR`, `NDCG@K`) and schema/citation assertions run *before* LLM-as-a-Judge evaluations in CI, *then* at least **50% of RAG regressions** will be isolated deterministically without invoking paid judge models—reducing judge API spend per PR by **≥ 40%** compared to judging every case blindly.

3. **H3 — Two-Tier Safety & Stakeholder Signal (Market Signal Fit):**
   *If* the MVP ships a working two-tier GitHub Actions pipeline (fast PR gate + nightly `pass^k` & OWASP LLM/Agentic red-team sweep with guardrail delta metrics), *then* it will convert technical reviewers/users cleanly—measured by **≥ 100% reproducible green CI runs**, **zero leaked secrets (Gitleaks)**, and **measurable ASR reduction** reported directly in stakeholder scorecards.
