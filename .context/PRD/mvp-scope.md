# MVP Scope — AI Vector Validation Suite (AVVS)

> **Stage:** Fase 2 — Product Requirements Document (PRD)  
> **Inputs:** [executive-summary.md](executive-summary.md), [user-personas.md](user-personas.md), [business-model.md](../idea/business-model.md)

---

## 1. In Scope (Must Have — MVP)

Organized into **6 balanced epics** covering all 5 technology layers from Fase 1.

### `EPIC-AVVS-01`: Core Offline LLM & RAG Evaluation Harness
- **US 1.1:** As an **Agentic SDET**, I want to run `pytest`-native semantic evaluations (DeepEval + RAGAS) enforcing default thresholds (`similarity ≥ 0.85`, `faithfulness ≥ 0.90`, `relevance ≥ 0.88`, `0 hallucinations`), so that regressed outputs fail CI automatically.
- **US 1.2:** As an **Agentic SDET**, I want a declarative TypeScript/YAML matrix runner (Promptfoo) comparing prompts and models, so that before-and-after evaluation diffs can be reviewed on Pull Requests.
- **US 1.3:** As an **AI/Agent Engineer**, I want deterministic assertions (Pydantic v2 / Zod schemas, exact citation checks, policy regexes, token/latency budgets) to execute *before* LLM-as-a-Judge checks, so that obvious failures are caught cheaply.
- **US 1.4:** As an **Agentic SDET**, I want a small human-labeled golden calibration dataset reporting judge agreement (`≥ 85%`) alongside `pass@k` / `pass^k` consistency runs, so that automated scores remain trustworthy.

### `EPIC-AVVS-02`: Vector, Embedding & Retrieval Validation
- **US 2.1:** As an **AI/Agent Engineer**, I want deterministic offline IR benchmarks (`Recall@K`, `Precision@K`, `MRR`, `NDCG@K`) against versioned `(query → expected_chunk_ids)` golden datasets, so that retrieval quality is validated prior to LLM generation.
- **US 2.2:** As an **AI/Agent Engineer**, I want parameterized A/B comparison runs across chunking strategies and dense vs. hybrid BM25/RRF retrieval (supporting pluggable adapters for `pgvector`, QMD, or Qdrant), so that I can assert measurable recall gains.
- **US 2.3:** As an **AI/Agent Engineer**, I want embedding clustering and drift telemetry exported to self-hosted Arize Phoenix, so that I can visually spot retrieval blind spots and confidence drift over time.

### `EPIC-AVVS-03`: Tracing, Trajectory Grading & Stakeholder Reporting
- **US 3.1:** As an **AI/Agent Engineer**, I want every LLM call, vector query, and MCP tool call instrumented with OpenTelemetry (OpenInference) spans, so that observability stays vendor-agnostic across Langfuse and Arize Phoenix.
- **US 3.2:** As an **AI/Agent Engineer**, I want automated trajectory evaluation grading tool selection, argument schemas, loop prevention, and step-count efficiency, so that multi-step agent failures are caught even when final text looks plausible.
- **US 3.3:** As a **Director of Engineering**, I want every CI run to generate structured Markdown/HTML/JSON stakeholder scorecards (grounded pass rate, hallucination rate, trajectory accuracy, p95 latency, cost per task), so that release readiness is auditable at a glance.

### `EPIC-AVVS-04`: Adversarial Security, Red Teaming & Guardrail Validation
- **US 4.1:** As a **Director of Engineering**, I want automated adversarial sweeps (Promptfoo Red Team / DeepTeam) mapped to OWASP LLM Top 10, OWASP Agentic Top 10, and NIST AI RMF, so that prompt injection, PII leakage, and policy bypass risks are tested continuously.
- **US 4.2:** As an **Agentic SDET**, I want baseline CLI vulnerability scans (NVIDIA Garak) and multi-turn adaptive attack templates (Microsoft PyRIT) targeting RAG + MCP tool poisoning, so that indirect injections in retrieved chunks are caught.
- **US 4.3:** As a **Director of Engineering**, I want guardrail delta benchmarks (with vs. without NeMo Guardrails), so that the team can quantify Attack Success Rate (ASR) reduction versus added latency.

### `EPIC-AVVS-05`: Two-Tier CI/CD Quality Gates & Repo Hygiene
- **US 5.1:** As an **Agentic SDET**, I want a fast PR Merge Gate workflow (GitHub Actions) executing deterministic schema/IR checks plus a 30–50 case golden regression set in **< 5 minutes**, so that PRs receive quick, cost-controlled feedback.
- **US 5.2:** As an **Agentic SDET**, I want a scheduled Nightly / Pre-Release Sweep running multi-turn simulations, `pass^k` stability checks, and full red-team suites, so that heavy judge-model costs stay off every commit.
- **US 5.3:** As an **Engineering Leader**, I want pinned evaluation framework versions and automated **Gitleaks** secret scanning in CI alongside `AGENTS.md` / `CLAUDE.md` engineering contracts, so that score drift and credential leaks are prevented.

### `EPIC-AVVS-06`: Autonomous Failure Triage & MCP Integration
- **US 6.1:** As an **Agentic SDET**, I want a triage helper leveraging Playwright MCP / CI artifacts to correlate failing evals against the last known good run, so that failure modes are automatically clustered (retrieval miss vs. prompt drift vs. tool timeout).
- **US 6.2:** As an **Agentic SDET**, I want structured root-cause summaries formatted for PR comments and GitHub Step Summaries, so that engineers resolve regressions without sifting through raw logs.

---

## 2. Out of Scope (Nice to Have — v2+)

- **Managed Multi-Tenant SaaS Cloud / Billing:** User signup, RBAC, Stripe subscriptions, and hosted UI hosting are excluded; MVP is 100% open-source, self-hostable, and CLI/CI-first.
- **Real-Time Production Inline Firewall / Proxy:** MVP validates offline and pre-release in CI/CD (with NeMo Guardrails delta tests), not as a live production API gateway.
- **Full Sandboxed Shell/Browser Benchmarks via Inspect AI:** Treated as an optional extension module once core `pytest` + Promptfoo pipelines are green.
- **Custom Fine-Tuning of Judge Models:** MVP relies on calibrated off-the-shelf judge models validated against a small human-labeled golden set.
- **Native Jira/Xray Bidirectional Sync for Every Eval Case:** Optional enterprise integration deferred beyond MVP.

---

## 3. MVP Success Criteria

The MVP is considered **complete and validated** when all of the following conditions pass:
- [ ] All 6 Must-Have epics (`EPIC-AVVS-01` through `EPIC-AVVS-06`) have working, reproducible implementations runnable via `pytest` / Promptfoo / GitHub Actions.
- [ ] Default PR Merge Gate completes in **< 5 minutes** on the 30–50 case golden dataset with **0 leaked secrets** (Gitleaks).
- [ ] Deterministic pre-judge checks isolate **≥ 50%** of seeded retrieval/schema regressions without invoking judge models.
- [ ] Judge calibration report achieves **≥ 85% agreement** against the human-labeled golden calibration set.
- [ ] Every CI run emits a Markdown/HTML/JSON stakeholder scorecard covering grounded pass rate, hallucination rate, trajectory accuracy, p95 latency, cost per task, and guardrail ASR delta.
- [ ] Complete setup documented for self-hosted **Langfuse** and **Arize Phoenix** via Docker Compose (local `$0/mo` fixed cost).
