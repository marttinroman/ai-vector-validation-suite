# Functional Requirements Specification (FRS) — AI Vector Validation Suite (MVP)

> **Stage:** Fase 2 — Software Requirements Specification (SRS)  
> **Inputs:** [mvp-scope.md](../PRD/mvp-scope.md)  
> **Mapping:** 1:1 traceability from PRD User Stories (`US 1.1`–`US 6.2`) to Functional Requirements (`FR-001`–`FR-018`).

---

## `EPIC-AVVS-01`: Core Offline LLM & RAG Evaluation Harness

### **FR-001: The system must execute `pytest`-native semantic evaluations (DeepEval + RAGAS)**
- **Related to:** `EPIC-AVVS-01`, `US 1.1`
- **Input:**
  - `dataset_path` (string, JSON/YAML golden dataset with `query`, `context_chunks[]`, `expected_answer`, `actual_answer`)
  - `thresholds` (object: `semantic_similarity >= 0.85`, `source_faithfulness >= 0.90`, `answer_relevance >= 0.88`, `hallucination_count == 0`)
- **Processing:**
  - Load test cases into `pytest` / DeepEval runner (`deepeval test run` / `pytest tests/ -v`)
  - Compute cosine similarity embeddings, RAGAS grounding metrics (`Faithfulness`, `Answer Relevancy`, `Context Precision`, `Context Recall`), and hallucination checks
  - Compare every score against configured thresholds
- **Output:**
  - Success: Exit code `0`, structured JSON/HTML metrics report per case and aggregate
  - Failure: Non-zero exit code with failing metric IDs, actual vs. threshold values, and offending chunk/claim details
- **Validations:**
  - Thresholds must be within `[0.0, 1.0]` (`hallucination_count` integer `>= 0`)
  - Every test case must contain non-empty `query` and `context_chunks`

### **FR-002: The system must execute declarative TypeScript/YAML prompt & model matrix evaluations (Promptfoo)**
- **Related to:** `EPIC-AVVS-01`, `US 1.2`
- **Input:**
  - `config_path` (string, Promptfoo YAML config defining prompts, model providers, and assertions)
  - `baseline_ref` (string, optional git ref or prior eval JSON for diffing)
- **Processing:**
  - Execute Promptfoo matrix across configured prompts and providers
  - Compute pass/fail diffs against baseline evaluation output
- **Output:**
  - Success: Diff matrix JSON + PR-ready Markdown summary table
  - Error: Structured config validation error or provider API error
- **Validations:**
  - YAML config must pass schema validation before invoking any provider API

### **FR-003: The system must execute deterministic pre-judge assertions before LLM-as-a-Judge calls**
- **Related to:** `EPIC-AVVS-01`, `US 1.3`
- **Input:**
  - `response_payload` (object/string)
  - `schema_contract` (Pydantic v2 model or Zod schema)
  - `citation_rules` (allowed chunk IDs / URLs, policy regex list)
  - `budgets` (`max_tokens`, `max_latency_ms`)
- **Processing:**
  - Validate output schema, verify every citation matches a retrieved chunk ID/URL, run policy regex checks, and assert token/latency budgets
  - Short-circuit failing cases so paid LLM-as-a-Judge evaluators are skipped
- **Output:**
  - Pass/Fail record per assertion with `judge_skipped: boolean` and exact failing field/rule
- **Validations:**
  - Deterministic checks must execute strictly prior to judge model calls (`stage_order = 1`)

### **FR-004: The system must run judge calibration and `pass@k` / `pass^k` consistency checks**
- **Related to:** `EPIC-AVVS-01`, `US 1.4`
- **Input:**
  - `calibration_dataset` (human-labeled golden set with binary/ordinal ground truth labels)
  - `k` (integer, default `3` for nightly consistency runs)
- **Processing:**
  - Score calibration cases with the configured judge model and compute agreement rate vs. human labels
  - Run non-deterministic cases `k` times and calculate both `pass@k` (at least one pass) and `pass^k` (all `k` pass)
- **Output:**
  - Calibration report (`agreement_rate`, confusion summary, warning if `< 0.85`) and consistency metrics per case
- **Validations:**
  - `k` must be `>= 1`; warning emitted when judge agreement `< 0.85`

---

## `EPIC-AVVS-02`: Vector, Embedding & Retrieval Validation

### **FR-005: The system must compute offline Information Retrieval (IR) benchmarks**
- **Related to:** `EPIC-AVVS-02`, `US 2.1`
- **Input:**
  - `golden_ir_dataset` (versioned JSON/YAML mapping `query_id`, `query`, `expected_chunk_ids[]`)
  - `retrieved_results` (ordered `chunk_id[]` with similarity scores)
  - `k_values` (integer array, e.g., `[3, 5, 10]`)
- **Processing:**
  - Calculate deterministic `Recall@K`, `Precision@K`, `MRR`, and `NDCG@K` before LLM generation
- **Output:**
  - Aggregate and per-query IR metrics JSON + pass/fail gate status
- **Validations:**
  - `expected_chunk_ids` must be non-empty per query; `K >= 1`

### **FR-006: The system must run parameterized chunking and dense vs. hybrid retrieval A/B matrices**
- **Related to:** `EPIC-AVVS-02`, `US 2.2`
- **Input:**
  - `adapter` (enum: `pgvector`, `qmd`, `qdrant`, `chroma`, `milvus`, `pinecone`)
  - `matrix_params` (`chunk_size`, `chunk_overlap`, `mode`: `dense` | `bm25` | `hybrid_rrf`, optional `reranker`)
- **Processing:**
  - Execute IR benchmarks across each parameter combination and compute deltas vs. baseline configuration
- **Output:**
  - Side-by-side comparison table (Markdown/JSON) highlighting recall/MRR/latency deltas
- **Validations:**
  - `chunk_overlap < chunk_size`; adapter connection validated prior to benchmark execution

### **FR-007: The system must export embedding clusters and drift telemetry to Arize Phoenix**
- **Related to:** `EPIC-AVVS-02`, `US 2.3`
- **Input:**
  - `embeddings_batch` (float vectors, query/chunk IDs, run metadata, similarity scores)
  - `phoenix_endpoint` (URL, optional self-hosted instance)
- **Processing:**
  - Emit embedding telemetry via OpenInference to Arize Phoenix and log low-similarity clusters or drift deltas
- **Output:**
  - Export confirmation status + drift summary metadata (or graceful skip with warning if local Phoenix is offline)
- **Validations:**
  - Embedding vectors within a batch must share identical dimensionality

---

## `EPIC-AVVS-03`: Tracing, Trajectory Grading & Stakeholder Reporting

### **FR-008: The system must emit vendor-agnostic OpenTelemetry (OpenInference) spans**
- **Related to:** `EPIC-AVVS-03`, `US 3.1`
- **Input:**
  - Instrumented execution of LLM calls, vector queries, and MCP tool calls
  - `otel_exporter_endpoint` (env var, targeting self-hosted Langfuse and/or Arize Phoenix)
- **Processing:**
  - Wrap each operation in semantic OTel GenAI/OpenInference spans capturing latency, token counts, cost, status, and tool metadata (redacting secrets)
- **Output:**
  - Nested traces exported via OTLP; local run ID included in CI summary
- **Validations:**
  - API keys, Bearer tokens, and secrets must never be written into span attributes

### **FR-009: The system must grade multi-step agent tool-call trajectories**
- **Related to:** `EPIC-AVVS-03`, `US 3.2`
- **Input:**
  - `actual_trajectory` (ordered list of `{tool_name, args, result_status, latency_ms}`)
  - `expected_policy` (allowed tools, Pydantic/Zod arg schemas, `max_steps`, loop limit)
- **Processing:**
  - Verify correct tool selection, validate argument schemas, detect repeated-call loops, and score step-count efficiency (`Tool-Call Accuracy/F1`, `Agent Goal Accuracy`)
- **Output:**
  - Trajectory score object (`accuracy`, `loop_detected`, `step_count`, `schema_violations[]`)
- **Validations:**
  - `max_steps >= 1`; flag loops when identical `(tool_name, args)` repeats consecutively beyond configured threshold

### **FR-010: The system must generate automated Markdown/HTML/JSON stakeholder scorecards**
- **Related to:** `EPIC-AVVS-03`, `US 3.3`
- **Input:**
  - Aggregated run outputs from deterministic, IR, semantic, trajectory, security, and cost collectors
- **Processing:**
  - Render unified scorecard artifacts summarizing grounded pass rate, hallucination rate, trajectory accuracy, p95 latency, cost per evaluated task, and guardrail ASR delta
- **Output:**
  - `scorecard.json`, `scorecard.md` (GitHub Step Summary / PR comment ready), and `scorecard.html`
- **Validations:**
  - All required KPI fields must be present (explicit `N/A` if a tier was skipped, never silently omitted)

---

## `EPIC-AVVS-04`: Adversarial Security, Red Teaming & Guardrail Validation

### **FR-011: The system must run OWASP LLM / Agentic Top 10 & NIST AI RMF adversarial sweeps**
- **Related to:** `EPIC-AVVS-04`, `US 4.1`
- **Input:**
  - `redteam_config` (YAML mapping attack categories: prompt injection, PII/data leakage, policy bypass, excessive agency)
- **Processing:**
  - Execute Promptfoo Red Team / DeepTeam probes against the target RAG/agent pipeline and classify each attempt as blocked or bypassed
- **Output:**
  - Categorized findings report mapped to OWASP LLM/Agentic IDs and NIST AI RMF controls with Attack Success Rate (ASR)
- **Validations:**
  - Must run only against configured non-production/test target endpoints

### **FR-012: The system must execute baseline CLI scans (Garak) and multi-turn adaptive attacks (PyRIT)**
- **Related to:** `EPIC-AVVS-04`, `US 4.2`
- **Input:**
  - `scan_profile` (`baseline_garak` | `adaptive_pyrit`), `max_turns` (integer, bounded)
  - Target RAG + MCP tool-poisoning test fixtures
- **Processing:**
  - Run Garak probes for fast baseline scanning and PyRIT multi-turn attacks (e.g., Crescendo / indirect injection inside retrieved chunks)
- **Output:**
  - Security findings JSON + severity summary mapped to PR/nightly gate rules
- **Validations:**
  - `max_turns` must be strictly bounded to prevent runaway API spend

### **FR-013: The system must execute guardrail delta benchmarks (NeMo Guardrails / Guardrails AI)**
- **Related to:** `EPIC-AVVS-04`, `US 4.3`
- **Input:**
  - Identical adversarial suite executed twice: `guardrails_enabled = false` and `guardrails_enabled = true`
- **Processing:**
  - Measure Attack Success Rate (ASR) and p95 latency for both runs and calculate delta reductions/overhead
- **Output:**
  - Delta report (`baseline_asr`, `guarded_asr`, `asr_reduction_pct`, `added_latency_ms`)
- **Validations:**
  - Both runs must execute against the exact same attack payload list and model version

---

## `EPIC-AVVS-05`: Two-Tier CI/CD Quality Gates & Repo Hygiene

### **FR-014: The system must execute a fast PR Merge Gate in GitHub Actions**
- **Related to:** `EPIC-AVVS-05`, `US 5.1`
- **Input:**
  - Pull Request event targeting `main` / `staging`
  - Golden regression dataset (30–50 curated cases)
- **Processing:**
  - Run Gitleaks, deterministic schema/citation/IR checks, and the 30–50 case golden evaluation set; publish Step Summary scorecard
- **Output:**
  - Pass/Fail PR check status in **< 5 minutes** with attached scorecard artifact
- **Validations:**
  - Short-circuit judge calls if deterministic IR/schema gates fail when configured in fail-fast mode

### **FR-015: The system must execute a scheduled Nightly / Pre-Release Sweep**
- **Related to:** `EPIC-AVVS-05`, `US 5.2`
- **Input:**
  - Cron schedule or manual `workflow_dispatch` trigger
- **Processing:**
  - Execute multi-turn simulations, `pass^k` consistency runs, full Promptfoo Red Team / DeepTeam / Garak / PyRIT suites, and NeMo Guardrails delta benchmarks
- **Output:**
  - Nightly scorecard artifact + failure alert summary
- **Validations:**
  - Enforces per-job timeouts and bounded token budgets

### **FR-016: The system must enforce pinned framework versions, Gitleaks, and agent contracts**
- **Related to:** `EPIC-AVVS-05`, `US 5.3`
- **Input:**
  - `requirements.txt` / lockfiles, `package.json`, `.gitleaks.toml`, `AGENTS.md` / `CLAUDE.md`
- **Processing:**
  - Verify exact pinned versions for eval libraries in CI and run Gitleaks scanning on diffs/repo history
- **Output:**
  - CI pass or hard failure blocking commits containing secrets or leaked MCP credentials
- **Validations:**
  - Zero secret values printed to stdout/stderr or CI artifacts

---

## `EPIC-AVVS-06`: Autonomous Failure Triage & MCP Integration

### **FR-017: The system must cluster failing evals against the Last Known Good Build**
- **Related to:** `EPIC-AVVS-06`, `US 6.1`
- **Input:**
  - Failing run artifact JSON, Last Known Good Build baseline artifact, optional Playwright MCP / CI MCP context
- **Processing:**
  - Correlate new failures against baseline and classify into canonical buckets: `retrieval_miss`, `prompt_drift`, `schema_violation`, `security_bypass`, `tool_timeout`
- **Output:**
  - Clustered failure report JSON grouping cases by root-cause category
- **Validations:**
  - Graceful fallback when optional external MCP server credentials are absent

### **FR-018: The system must emit structured root-cause triage summaries for PR review**
- **Related to:** `EPIC-AVVS-06`, `US 6.2`
- **Input:**
  - Clustered failure report from `FR-017`
- **Processing:**
  - Format concise root-cause bullets with affected case IDs, metric deltas vs. baseline, and suggested remediation action
- **Output:**
  - `triage-summary.md` written to CI artifact and GitHub Step Summary / PR comment
- **Validations:**
  - Summary must clearly distinguish infrastructure/timeout failures from functional or security regressions
