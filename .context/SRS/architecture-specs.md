# Architecture Specification — AI Vector Validation Suite (MVP)

> **Stage:** Fase 2 — Software Requirements Specification (SRS)  
> **Inputs:** [PRD/*.md](../PRD/mvp-scope.md), [functional-specs.md](functional-specs.md), [AI-Validation-techs.md](../../docs/architectures/AI-Validation-techs.md)

---

## 1. System Architecture (C4 Level 1–2)

```mermaid
flowchart TB
    Actor["SDET / AI Engineer / CI Trigger"]

    subgraph Repo ["AI Vector Validation Suite (Local & CI)"]
        direction TB
        CI["Two-Tier CI Pipeline\n(GitHub Actions / Azure DevOps + Gitleaks)"]
        DetGate["Stage 1: Deterministic Gate\n(Pydantic v2 / Zod, Citations, IR Metrics)"]
        PyRunner["Python Eval Runner\n(pytest + DeepEval + RAGAS + optional Inspect AI)"]
        TSRunner["TS/YAML Eval Runner\n(Promptfoo + Playwright MCP Triage)"]
        SecRunner["Adversarial & Guardrail Runner\n(Promptfoo Red Team, DeepTeam, Garak, PyRIT, NeMo Guardrails)"]
        OTel["OpenTelemetry / OpenInference\nInstrumentation Layer"]
        Reporter["Scorecard & Triage Generator\n(Markdown / HTML / JSON)"]
    end

    subgraph Data ["Vector & Storage Layer"]
        Golden["Versioned Golden Datasets\n(IR + Calibration + Red-Team Fixtures)"]
        VecDB["Vector DB Adapters\n(pgvector / QMD / Qdrant / Chroma / Milvus / Pinecone)"]
    end

    subgraph Obs ["Self-Hosted Observability (Optional Docker)"]
        Langfuse["Langfuse\n(Traces, Cost, Prompts)"]
        Phoenix["Arize Phoenix\n(Embedding Drift & Clusters)"]
    end

    subgraph External ["System Under Test & Models"]
        SUT["Target RAG / Agent Pipeline\n& MCP Tools"]
        LLM["LLM & Embedding Providers\n(Under Test & Judge Models)"]
    end

    Actor --> CI
    CI --> DetGate
    Golden --> DetGate
    DetGate -->|"pass / IR baseline"| PyRunner
    DetGate -->|"pass"| TSRunner
    CI -->|"nightly / pre-release"| SecRunner
    DetGate --> VecDB
    PyRunner --> SUT
    TSRunner --> SUT
    SecRunner --> SUT
    SUT --> LLM
    PyRunner --> OTel
    TSRunner --> OTel
    SecRunner --> OTel
    OTel --> Langfuse
    OTel --> Phoenix
    DetGate --> Reporter
    PyRunner --> Reporter
    TSRunner --> Reporter
    SecRunner --> Reporter
    Reporter --> Actor
```

---

## 2. Logical Data Model (ERD)

> *Note:* AVVS stores versioned golden datasets in Git (JSON/YAML) and exports traces/metrics to self-hosted **Langfuse** / **Arize Phoenix** (and optional `pgvector` test fixtures). No static SQL schema is hardcoded here; runtime schemas are managed by the respective adapters and Pydantic v2 / Zod contracts.

```mermaid
erDiagram
    EVAL_RUN ||--o{ CASE_RESULT : produces
    EVAL_RUN ||--o| SCORECARD : summarizes
    EVAL_RUN ||--o{ TRIAGE_CLUSTER : groups
    GOLDEN_DATASET ||--o{ GOLDEN_CASE : contains
    GOLDEN_DATASET ||--o{ EVAL_RUN : validates
    CASE_RESULT ||--o{ METRIC_SCORE : records
    CASE_RESULT ||--o{ TRAJECTORY_STEP : traces

    GOLDEN_DATASET {
        string dataset_id PK
        string version
        string dataset_type "ir | regression | calibration | redteam"
        string corpus_hash
    }

    GOLDEN_CASE {
        string case_id PK
        string dataset_id FK
        string query
        string expected_chunk_ids
        string expected_answer
        string owasp_category
    }

    EVAL_RUN {
        string run_id PK
        string dataset_id FK
        string tier "pr_gate | nightly"
        string git_sha
        boolean guardrails_enabled
        int total_tokens
        float total_cost_usd
        datetime started_at
    }

    CASE_RESULT {
        string result_id PK
        string run_id FK
        string case_id FK
        string stage "deterministic | semantic | adversarial"
        boolean passed
        boolean judge_skipped
        string failure_bucket "retrieval_miss | prompt_drift | schema_violation | security_bypass | tool_timeout"
        int latency_ms
    }

    METRIC_SCORE {
        string score_id PK
        string result_id FK
        string metric_name "recall_at_k | mrr | ndcg | similarity | faithfulness | relevance"
        float value
        float threshold
        boolean passed
    }

    TRAJECTORY_STEP {
        string step_id PK
        string result_id FK
        int step_index
        string tool_name
        boolean schema_valid
        boolean loop_detected
        int latency_ms
    }

    SCORECARD {
        string scorecard_id PK
        string run_id FK
        float grounded_pass_rate
        float hallucination_rate
        float trajectory_accuracy
        float p95_latency_ms
        float cost_per_task_usd
        float asr_delta
    }

    TRIAGE_CLUSTER {
        string cluster_id PK
        string run_id FK
        string bucket
        int case_count
        string root_cause_summary
    }
```

---

## 3. Tech Stack Justification

- **Python 3.11+ & `pytest` (Core Runner):**
  - ✅ Native fit for AI/ML, vector embeddings, and scientific tooling.
  - ✅ Familiar developer ergonomics (`pytest tests/ -v`, fixtures, markers, CI exit codes).
  - ❌ Trade-off: Requires managing a dual runtime alongside Node/Bun for Promptfoo and Playwright MCP.

- **DeepEval + RAGAS (Offline LLM & RAG Evals):**
  - ✅ DeepEval (Apache 2.0) provides `pytest`-native assertions, G-Eval rubrics, and agent tracing.
  - ✅ RAGAS (Apache 2.0) specializes in retrieval/grounding quartet and agentic tool-call accuracy.
  - ❌ Trade-off: Rapid upstream releases require strict version pinning to avoid silent score drift.

- **Promptfoo (TypeScript / YAML CLI, MIT):**
  - ✅ Ideal declarative matrix runner for prompt/model A/B comparisons and PR diffs.
  - ✅ Built-in Red Team workflows aligned with OWASP LLM/Agentic Top 10.
  - ❌ Trade-off: Separate Node/TS ecosystem from the Python harness.

- **Pydantic v2 & Zod (Deterministic Validation Layer):**
  - ✅ Strict, zero-LLM-cost schema validation catching malformed payloads before paid judge calls.
  - ✅ Single source of truth for golden dataset, trajectory, and scorecard contracts.
  - ❌ Trade-off: Dual schemas must stay aligned when shared across Python and TypeScript runners.

- **Vector Adapters (`pgvector`, QMD, Qdrant, Chroma, Milvus, Pinecone):**
  - ✅ Enables offline IR benchmarks (`Recall@K`, `MRR`, `NDCG@K`) and dense vs. hybrid BM25/RRF A/B tests.
  - ❌ Trade-off: Maintaining adapter parity across multiple vector engines adds light wrapper maintenance.

- **OpenTelemetry (OpenInference) + Langfuse + Arize Phoenix:**
  - ✅ Vendor-agnostic spans with 100% self-hostable Docker Compose options ($0 fixed SaaS cost).
  - ✅ Phoenix surfaces embedding clusters/drift; Langfuse tracks nested traces, prompts, and cost.
  - ❌ Trade-off: Local Docker resource footprint when both services run simultaneously.

- **Adversarial & Safety Stack (`Garak`, `PyRIT`, `DeepTeam`, `NeMo Guardrails`):**
  - ✅ Combines fast baseline scans (Garak), multi-turn adaptive attacks (PyRIT), and guardrail ASR delta metrics.
  - ❌ Trade-off: Heavy runtime and token usage — mitigated by running in the scheduled Nightly Sweep.

- **CI/CD & Hygiene (`GitHub Actions`, `Azure DevOps`, `Playwright MCP`, `Gitleaks`, `AGENTS.md`):**
  - ✅ Enforces two-tier execution, secret scanning, and agent-friendly repo contracts out of the box.
  - ❌ Trade-off: External PR/issue-tracker MCP integrations require optional secrets and graceful fallback.

---

## 4. Data Flow (PR Merge Gate Evaluation)

1. Engineer opens/updates a PR touching prompts, chunking config, or retrieval/agent code.
2. GitHub Actions triggers **Stage 0 (Hygiene)**: Gitleaks secret scan + lockfile check.
3. **Stage 1 (Deterministic Gate)**: Loads versioned golden dataset, validates output schemas (Pydantic v2 / Zod), verifies exact citation IDs/URLs, and runs offline IR benchmarks (`Recall@K`, `Precision@K`, `MRR`, `NDCG@K`).
4. Failing deterministic cases short-circuit with `judge_skipped = true` and `failure_bucket = retrieval_miss | schema_violation`.
5. **Stage 2 (Semantic & RAG Judge)**: Passing cases run through DeepEval + RAGAS (and Promptfoo matrix if configured), enforcing `similarity >= 0.85`, `faithfulness >= 0.90`, `relevance >= 0.88`, `0 hallucinations`.
6. All LLM, vector, and MCP tool calls emit redacted OpenTelemetry/OpenInference spans (exported if Langfuse/Phoenix endpoint is configured).
7. **Stage 3 (Reporting & Triage)**: Aggregator produces `scorecard.json`, `scorecard.md`, `scorecard.html`, and `triage-summary.md` comparing against the Last Known Good Build.
8. GitHub Actions posts the Step Summary / PR comment and exits `0` (pass) or `1` (regression blocked).

---

## 5. Security Architecture

```mermaid
flowchart LR
    Dev["Developer Commit / PR"] --> Hooks["Pre-Commit & CI Gitleaks Scan"]
    Hooks --> Env["Env Vars / CI Secrets\n(No hardcoded keys)"]
    Env --> Target["Isolated Test / Staging RAG + MCP Target\n(Never Prod)"]
    Target --> Guard["NeMo Guardrails / Policy Checks\n(ASR Delta Benchmark)"]
    Guard --> Redact["OTel Span Redactor\n(Strip tokens/PII)"]
    Redact --> Store["Self-Hosted Langfuse / Phoenix\nor Local CI Artifacts"]
```

- **Secret Protection:** Gitleaks runs on every PR; credentials injected exclusively via env vars / CI secrets.
- **Span Redaction:** OTel exporters strip `Authorization`, API keys, and sensitive tokens prior to export.
- **Adversarial Containment:** Red-team suites execute strictly against sandboxed/test fixtures with bounded `max_turns` and timeouts.
- **Contract-First Validation:** All external tool arguments and LLM responses pass Pydantic v2 / Zod validation before downstream execution.
