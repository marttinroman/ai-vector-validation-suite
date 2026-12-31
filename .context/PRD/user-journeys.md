# User Journeys — AI Vector Validation Suite (MVP)

> **Stage:** Fase 2 — Product Requirements Document (PRD)  
> **Inputs:** [user-personas.md](user-personas.md), [mvp-scope.md](mvp-scope.md)

---

## Journey 1 (Happy Path): Opening a PR with Prompt or Chunking Changes

- **Persona:** Mateo Silva (Senior Agentic SDET)
- **Scenario:** A developer updates the RAG system prompt and reduces chunk overlap in a Pull Request. The **PR Merge Gate** runs automatically in GitHub Actions to verify no semantic or retrieval regressions were introduced.

### Steps

**Step 1: Trigger PR Merge Gate**
- **User Action:** Opens/updates a Pull Request modifying prompt templates or retrieval config.
- **System Response:** GitHub Actions starts the PR workflow, runs **Gitleaks** secret scanning, and restores pinned Python/Node dependencies.
- **Pain Point:** Slow cold builds or unpinned dependencies can push runtime past the 5-minute budget or silently shift evaluation scores.

**Step 2: Run Deterministic Pre-Judge Checks**
- **User Action:** Waits for automated CI status checks (no manual action required).
- **System Response:** Runs **Pydantic v2 / Zod** schema assertions, exact citation checks, regex policy gates, and offline IR benchmarks (`Recall@K`, `Precision@K`, `MRR`, `NDCG@K`) against the versioned golden dataset.
- **Pain Point:** If the golden dataset isn't aligned with the current corpus version, IR checks produce misleading misses.

**Step 3: Run Golden LLM-Judged Regression Set**
- **User Action:** Reviews live workflow progress if needed.
- **System Response:** Evaluates the 30–50 golden cases via **DeepEval + RAGAS** and **Promptfoo**, enforcing default thresholds (`similarity ≥ 0.85`, `faithfulness ≥ 0.90`, `relevance ≥ 0.88`, `0 hallucinations`) while emitting **OpenTelemetry (OpenInference)** spans.
- **Pain Point:** External judge API rate limits or transient timeouts can cause flaky CI results if retries and backoff aren't configured.

**Step 4: Generate & Review Stakeholder Scorecard**
- **User Action:** Opens the GitHub Step Summary / PR comment attached to the PR.
- **System Response:** Publishes a Markdown/HTML/JSON scorecard comparing current vs. baseline metrics (grounded pass rate, hallucination rate, trajectory accuracy, p95 latency, cost per task).
- **Pain Point:** Raw trace logs overwhelm reviewers unless failures are grouped into clear human-readable summaries.

- **Expected Outcome:** All gates pass in **< 5 minutes**, confirming zero regressions and giving Mateo and Elena auditable confidence to approve and merge.

### Alternative Paths / Edge Cases
- **Missing API Key / Secret Detected:** Gitleaks flags an accidental credential commit and fails the job before any LLM call runs, printing remediation steps.
- **Clean IR Miss Caught Early:** If `Recall@K` drops below threshold in Step 2, CI short-circuits (skipping expensive judge calls in Step 3) and flags a **retrieval regression**.

---

## Journey 2 (Edge Case 1): Retrieval Regression & Validation Failure Isolation

- **Persona:** Priya Nair (AI / Agent Engineer)
- **Scenario:** Priya tests a new embedding model and chunk size (`256` tokens vs. `512` tokens) locally and in CI. A batch of queries starts returning ungrounded answers due to missing source context.

### Steps

**Step 1: Run Parameterized A/B Retrieval Matrix**
- **User Action:** Runs `pytest tests/ -v` with the chunking/hybrid retrieval comparison config against `pgvector` / QMD / Qdrant.
- **System Response:** Computes `Recall@K`, `MRR`, and `NDCG@K` for both dense-only and hybrid BM25 + RRF configurations and outputs a side-by-side table.
- **Pain Point:** Missing local vector database containers or mismatched embedding dimensions abort the benchmark early without clear guidance.

**Step 2: Deterministic Gate Fails Before Judge Calls**
- **User Action:** Inspects the failing assertion output.
- **System Response:** Marks the failing `(query → expected_chunk_ids)` rows explicitly and logs that LLM-as-a-Judge evaluation was skipped to avoid wasting judge tokens on known retrieval misses.
- **Pain Point:** Without exact chunk ID diffs, Priya would have to manually inspect raw retrieved text to diagnose the drop.

**Step 3: Inspect Embedding Drift in Arize Phoenix**
- **User Action:** Opens self-hosted Arize Phoenix / Langfuse traces linked from the run report.
- **System Response:** Displays clustered embeddings and low-similarity failure regions grouped by OTel trace spans.
- **Pain Point:** Docker services not running locally prevent immediate visual inspection until started via Compose.

**Step 4: Re-run After Fixing Chunking / Reranker**
- **User Action:** Adjusts chunk overlap or enables hybrid RRF + reranker and re-runs the suite.
- **System Response:** Verifies `Recall@K` recovery, proceeds to faithfulness & hallucination checks, and outputs an updated delta scorecard.
- **Pain Point:** Changing retrieval parameters may inadvertently increase p95 latency past the configured budget.

- **Expected Outcome:** Priya isolates the root cause deterministically (**retrieval miss**, not prompt drift), cuts wasted judge API spend, and proves measurable recall gain before re-submitting her PR.

### Alternative Paths / Edge Cases
- **Invalid Output Schema:** Pydantic v2 / Zod rejects malformed JSON or missing citation URLs immediately with the offending field path and expected contract.
- **Uncalibrated Judge Drift:** If the calibration set shows `< 85%` agreement with human labels, the suite warns that judge scores cannot be trusted as a blocking gate until recalibrated.

---

## Journey 3 (Edge Case 2): Nightly Adversarial Sweep, Guardrail Timeout & Autonomous Triage

- **Persona:** Elena Vance (Director of Engineering) & Mateo Silva (Senior Agentic SDET)
- **Scenario:** The scheduled **Nightly / Pre-Release Sweep** executes multi-turn `pass^k` stability checks, **Promptfoo Red Team / DeepTeam** OWASP scans, **Garak / PyRIT** indirect-injection attacks, and **NeMo Guardrails** delta tests—encountering a judge API timeout and one indirect prompt-injection vulnerability.

### Steps

**Step 1: Scheduled Nightly Execution**
- **User Action:** None (triggered via GitHub Actions cron or manual pre-release dispatch).
- **System Response:** Executes multi-turn simulations, `pass^k` repeats, and adversarial campaigns in parallel with strict per-task timeouts.
- **Pain Point:** Unbounded multi-turn attack loops can exhaust nightly token budgets or hit API rate limits.

**Step 2: Timeout & Indirect Injection Detection**
- **User Action:** Reviews the morning CI alert / failure artifact.
- **System Response:** Marks the timed-out tool call separately from functional failures (`tool_timeout`), flags the successful indirect prompt injection (`OWASP LLM01 / Agentic`), and records the Attack Success Rate (ASR) delta *with* vs. *without* NeMo Guardrails.
- **Pain Point:** Mixing infrastructure timeouts with genuine security failures distorts release risk signals.

**Step 3: Automated Failure Triage & Stakeholder Summary**
- **User Action:** Opens the generated root-cause triage report (correlated via CI artifacts / Playwright MCP against the Last Known Good Build).
- **System Response:** Clusters failures into clear buckets (`retrieval_miss`, `prompt_drift`, `security_bypass`, `tool_timeout`) and attaches a concise executive scorecard showing ASR reduction vs. added p95 latency.
- **Pain Point:** Missing credentials for optional external issue trackers/MCP servers can block automated ticket enrichment if graceful fallback isn't implemented.

- **Expected Outcome:** Elena receives a single release-readiness summary with exact risk posture (zero ambiguity between flaky timeouts and real injection bypasses), and Mateo gets an actionable triage report to remediate before production deploy.

### Alternative Paths / Edge Cases
- **Missing Optional MCP Credentials:** Triage gracefully falls back to writing the structured Markdown/JSON artifact locally and to the GitHub Step Summary without crashing the evaluation run.
- **Total Judge API Outage / Auth Failure (401/403):** Workflow fails fast with explicit missing-env diagnostics (never printing secrets) while still preserving deterministic IR/schema results.
