# User Personas — AI Vector Validation Suite (MVP)

> **Stage:** Fase 2 — Product Requirements Document (PRD)  
> **Inputs:** [executive-summary.md](executive-summary.md), [business-model.md](../idea/business-model.md)

---

## Persona 1: Mateo Silva — Senior Agentic SDET / AI QA Lead

- **AI Image Prompt / Description:** 34-year-old Latin American male software engineer wearing smart-casual dark sweater and glasses, working at a dual-monitor desk showing terminal CI test runs and vector cluster plots, warm office lighting, realistic editorial photography style.
- **Demographics:**
  - **Age:** 34
  - **Occupation:** Senior QA Automation Engineer / Agentic SDET
  - **Location:** Remote (Santiago, Chile / serving US-EU product teams)
  - **Education:** B.S. in Computer Science / Systems Engineering
- **Goals:**
  - Extend existing Playwright E2E and API test suites with a reproducible AI/Vector validation layer.
  - Block prompt drift, hallucinations, and ungrounded citations automatically on every GitHub Pull Request.
  - Produce crisp Markdown/HTML/JSON scorecards that non-technical stakeholders immediately understand.
  - Maintain full CI traceability without vendor lock-in or runaway LLM judge bills.
- **Pain Points:**
  - Traditional assertions (`assertEqual`) fail on non-deterministic LLM outputs; manual spot-checking misses regressions before release.
  - Uncalibrated LLM-as-a-Judge checks generate flaky CI failures that developers quickly learn to ignore.
  - Eval frameworks evolve rapidly, causing silent metric score drift when versions aren't pinned.
  - Running full multi-turn and adversarial evaluations on every PR blows past monthly API budgets.
- **Tech Savviness:** **Early Adopter** — Daily user of Python (`pytest`), TypeScript (Playwright, MCP), GitHub Actions, Docker, Claude Code / Codex, Cursor, DeepEval, RAGAS, and Promptfoo.
- **Quote:**
  > *"I don't need another pretty dashboard that forces us into SaaS lock-in—I need a `pytest` and CI gate that breaks the build when faithfulness drops below 0.90 and tells me exactly which chunk caused it."*

---

## Persona 2: Priya Nair — AI / Agent Engineer

- **AI Image Prompt / Description:** 29-year-old South Asian female machine learning engineer in a modern minimalist tech office, reviewing RAG pipeline diagrams and OpenTelemetry trace spans on a laptop with coffee beside her, natural daylight, realistic photography style.
- **Demographics:**
  - **Age:** 29
  - **Occupation:** Senior AI / Agent Engineer (RAG & Tool-Calling Systems)
  - **Location:** Austin, Texas (USA)
  - **Education:** M.S. in Data Science / Machine Learning
- **Goals:**
  - Run deterministic A/B experiments comparing chunk sizes, embedding models, and dense vs. hybrid BM25/RRF retrieval.
  - Isolate retrieval misses (`Recall@K`, `MRR`, `NDCG@K`) before blaming the LLM or paying for judge calls.
  - Grade agent tool-call trajectories (correct tool, valid schema, no infinite loops) across repeated runs (`pass@k` / `pass^k`).
  - Reproduce failing production traces locally using self-hosted Langfuse or Arize Phoenix.
- **Pain Points:**
  - Spending hours manually inspecting traces to figure out whether a bad answer came from retrieval, prompt phrasing, or a malformed MCP tool argument.
  - No standardized golden `(query → expected_chunk_ids)` dataset to measure real improvement when swapping vector stores (`pgvector`, Qdrant, QMD).
  - Hard to balance speed of iteration with consistency across non-deterministic LLM responses.
  - Fragmented tooling where tracing, retrieval metrics, and prompt evals live in disconnected scripts.
- **Tech Savviness:** **Early Adopter** — Python 3.11+, Pydantic v2, PostgreSQL/`pgvector`, Qdrant, Langfuse, Arize Phoenix, OpenTelemetry, GitHub Actions, Jupyter, VS Code.
- **Quote:**
  > *"Half the time someone thinks the LLM hallucinated, our retriever just missed the right chunk. Show me `Recall@K` and the trace span before I spend a single token on an LLM judge."*

---

## Persona 3: Elena Vance — Director of Engineering & AI Governance Evaluator

- **AI Image Prompt / Description:** 45-year-old European female engineering executive in a tailored blazer, reviewing printed AI risk summary scorecards and a laptop displaying OWASP LLM compliance gates in a bright glass conference room, realistic corporate portrait style.
- **Demographics:**
  - **Age:** 45
  - **Occupation:** Director of Engineering / Technical Hiring & Governance Lead (Regulated Fintech / Enterprise SaaS)
  - **Location:** Madrid, Spain / London, UK (hybrid)
  - **Education:** M.Eng. in Software Engineering + MBA
- **Goals:**
  - Ensure production RAG and agentic workflows meet OWASP LLM Top 10, OWASP Agentic Top 10, and NIST AI RMF baselines.
  - Track business-ready KPIs per release: grounded pass rate, hallucination rate, p95 latency, and cost per evaluated task.
  - Validate that adding guardrails measurably lowers Attack Success Rate (ASR) without unacceptable latency spikes.
  - Identify engineering leads who ship disciplined, auditable, open-source AI-TestOps pipelines.
- **Pain Points:**
  - Teams report anecdotal "looks good to me" demos instead of repeatable release metrics.
  - Vendor SaaS platforms introduce data-residency, cost-scaling, and lock-in risks in regulated environments.
  - Cannot tell whether security controls (prompt-injection / PII filters) actually work or just slow responses down.
  - Lacks concise executive summaries tied directly to CI/CD release gates.
- **Tech Savviness:** **Mainstream (Technical Leader)** — Reviews GitHub Actions PR summaries, Grafana/HTML scorecards, Azure DevOps pipelines, Jira/Confluence reports, and executive architecture docs; does not write evaluation scripts daily.
- **Quote:**
  > *"Before we approve a release to production, I want one page showing grounded pass rate, zero ungrounded hallucinations, our prompt-injection delta, and what each evaluated task actually costs."*
