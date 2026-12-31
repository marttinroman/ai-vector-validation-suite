# Product Backlog — Epic Tree (AI Vector Validation Suite)

## Overview

- **Total Epics:** 6
- **Total User Stories:** 18
- **Total Estimated Effort:** 69 Story Points
- **Project Key:** `AVVS`
- **Issue Tracker:** GitHub Issues (`marttinroman/ai-vector-validation-suite`)
- **Public Roadmap Board:** [AI Vector Validation Suite — Public Roadmap (#3)](https://github.com/users/marttinroman/projects/3)

---

## Epic Hierarchy

### EPIC 1: Core Offline LLM & RAG Evaluation Harness

- **Tracker Key:** **AVVS-5** ([GitHub Issue #5](https://github.com/marttinroman/ai-vector-validation-suite/issues/5))
- **Local Folder:** `.context/PBI/epics/EPIC-AVVS-5-core-eval-harness/`
- **Priority:** CRITICAL
- **Phase:** Phase 1: Foundation (Sprint 1-2)
- **Total Effort:** 16 SP (4 stories)
- **Description:** Establishes the code-first, offline semantic and RAG evaluation engine across both Python (`pytest` + DeepEval + RAGAS) and declarative TypeScript/YAML (`Promptfoo`).

**User Stories (4):**
1. **AVVS-6** ([#6](https://github.com/marttinroman/ai-vector-validation-suite/issues/6)) — `FR-001` (5 SP) — As a Senior Agentic SDET (Mateo Silva), I want to run `pytest`-native semantic evaluations (DeepEval + RAGAS) enforcing configurable default thresholds (`similarity >= 0.85`, `faithfulness >= 0.90`, `relevance >= 0.88`, `0 hallucinations`), so that regressed LLM/RAG outputs fail CI automatically with exact claim and chunk diagnostics.
2. **AVVS-7** ([#7](https://github.com/marttinroman/ai-vector-validation-suite/issues/7)) — `FR-002` (3 SP) — As a Senior Agentic SDET (Mateo Silva), I want to a declarative TypeScript/YAML matrix runner (Promptfoo) comparing prompt variants and model providers against a baseline, so that before-and-after evaluation diffs can be reviewed directly on Pull Requests.
3. **AVVS-8** ([#8](https://github.com/marttinroman/ai-vector-validation-suite/issues/8)) — `FR-003` (3 SP) — As a AI / Agent Engineer (Priya Nair), I want to deterministic assertions (Pydantic v2 / Zod schemas, exact citation ID/URL verification, policy regexes, and token/latency budgets) to execute strictly before LLM-as-a-Judge calls, so that obvious structural or grounding failures are caught in milliseconds without wasting paid judge tokens.
4. **AVVS-9** ([#9](https://github.com/marttinroman/ai-vector-validation-suite/issues/9)) — `FR-004` (5 SP) — As a Senior Agentic SDET (Mateo Silva), I want to a human-labeled golden calibration runner reporting judge agreement (`>= 85%`) alongside `pass@k` and `pass^k` multi-run consistency metrics, so that automated judge scores remain trustworthy and flaky non-deterministic regressions are exposed.

---

### EPIC 2: Vector, Embedding & Retrieval Validation

- **Tracker Key:** **AVVS-10** ([GitHub Issue #10](https://github.com/marttinroman/ai-vector-validation-suite/issues/10))
- **Local Folder:** `.context/PBI/epics/EPIC-AVVS-10-vector-retrieval-validation/`
- **Priority:** CRITICAL
- **Phase:** Phase 1: Foundation (Sprint 1-2)
- **Total Effort:** 13 SP (3 stories)
- **Description:** Validates the vector and retrieval layer deterministically *before* any LLM generation takes place, differentiating AVVS from generic prompt-testing harnesses.

**User Stories (3):**
1. **AVVS-11** ([#11](https://github.com/marttinroman/ai-vector-validation-suite/issues/11)) — `FR-005` (5 SP) — As a AI / Agent Engineer (Priya Nair), I want to deterministic offline IR benchmarks (`Recall@K`, `Precision@K`, `MRR`, `NDCG@K`) evaluated against versioned `(query -> expected_chunk_ids)` golden datasets, so that retrieval regressions are isolated before LLM generation or paid judge calls occur.
2. **AVVS-12** ([#12](https://github.com/marttinroman/ai-vector-validation-suite/issues/12)) — `FR-006` (5 SP) — As a AI / Agent Engineer (Priya Nair), I want to parameterized A/B comparison runs across chunk sizes/overlaps and dense vs. BM25 vs. hybrid Reciprocal Rank Fusion (RRF) retrieval over pluggable vector adapters, so that I can assert measurable recall and latency deltas when tuning retrieval pipelines.
3. **AVVS-13** ([#13](https://github.com/marttinroman/ai-vector-validation-suite/issues/13)) — `FR-007` (3 SP) — As a AI / Agent Engineer (Priya Nair), I want to embedding vectors, similarity distributions, and low-confidence cluster summaries exported to self-hosted Arize Phoenix, so that I can visually diagnose retrieval blind spots and embedding drift over time without SaaS lock-in.

---

### EPIC 3: Tracing, Trajectory Grading & Stakeholder Reporting

- **Tracker Key:** **AVVS-14** ([GitHub Issue #14](https://github.com/marttinroman/ai-vector-validation-suite/issues/14))
- **Local Folder:** `.context/PBI/epics/EPIC-AVVS-14-tracing-trajectory-reporting/`
- **Priority:** HIGH
- **Phase:** Phase 2: Core Observability & Reporting (Sprint 2-3)
- **Total Effort:** 11 SP (3 stories)
- **Description:** Provides full-stack vendor-agnostic observability, multi-step agent action grading, and executive-ready CI reporting.

**User Stories (3):**
1. **AVVS-15** ([#15](https://github.com/marttinroman/ai-vector-validation-suite/issues/15)) — `FR-008` (3 SP) — As a AI / Agent Engineer (Priya Nair), I want to every LLM call, vector query, and MCP tool call instrumented with vendor-agnostic OpenTelemetry (OpenInference) spans with automatic secret redaction, so that traces export seamlessly to self-hosted Langfuse or Arize Phoenix without risking credential leaks.
2. **AVVS-16** ([#16](https://github.com/marttinroman/ai-vector-validation-suite/issues/16)) — `FR-009` (5 SP) — As a AI / Agent Engineer (Priya Nair), I want to automated trajectory evaluation grading tool selection, argument schemas, consecutive loop detection, and step-count budgets, so that broken or looping multi-step agent behaviors are caught even when the final text answer sounds plausible.
3. **AVVS-17** ([#17](https://github.com/marttinroman/ai-vector-validation-suite/issues/17)) — `FR-010` (3 SP) — As a Director of Engineering (Elena Vance), I want to every evaluation run to generate structured Markdown, HTML, and JSON stakeholder scorecards reporting grounded pass rate, hallucination rate, trajectory accuracy, p95 latency, cost per task, and guardrail ASR delta, so that release readiness is auditable on one page without reading raw CI logs.

---

### EPIC 4: Adversarial Security, Red Teaming & Guardrail Validation

- **Tracker Key:** **AVVS-18** ([GitHub Issue #18](https://github.com/marttinroman/ai-vector-validation-suite/issues/18))
- **Local Folder:** `.context/PBI/epics/EPIC-AVVS-18-adversarial-security-guardrails/`
- **Priority:** HIGH
- **Phase:** Phase 3: Security, Guardrails & Triage (Sprint 3-4)
- **Total Effort:** 13 SP (3 stories)
- **Description:** Validates RAG and tool-calling agent resilience against adversarial attacks and quantifies the real-world effectiveness of guardrail layers.

**User Stories (3):**
1. **AVVS-19** ([#19](https://github.com/marttinroman/ai-vector-validation-suite/issues/19)) — `FR-011` (5 SP) — As a Director of Engineering (Elena Vance), I want to automated adversarial sweeps (Promptfoo Red Team / DeepTeam) mapped to OWASP LLM Top 10, OWASP Agentic Top 10, and NIST AI RMF, so that prompt injection, PII leakage, and policy bypass vulnerabilities are continuously measured before release.
2. **AVVS-20** ([#20](https://github.com/marttinroman/ai-vector-validation-suite/issues/20)) — `FR-012` (5 SP) — As a Senior Agentic SDET (Mateo Silva), I want to baseline CLI vulnerability probe adapters (NVIDIA Garak) and bounded multi-turn adaptive attack templates (Microsoft PyRIT) targeting indirect injection in retrieved chunks and MCP tool poisoning, so that sophisticated RAG and agentic attack surfaces are tested beyond single-turn jailbreaks.
3. **AVVS-21** ([#21](https://github.com/marttinroman/ai-vector-validation-suite/issues/21)) — `FR-013` (3 SP) — As a Director of Engineering (Elena Vance), I want to paired guardrail delta benchmarks executing the exact same adversarial suite with `guardrails_enabled = false` and `guardrails_enabled = true`, so that we can quantify actual Attack Success Rate (ASR) reduction against added p95 latency before enabling guardrails in production.

---

### EPIC 5: Two-Tier CI/CD Quality Gates & Repo Hygiene

- **Tracker Key:** **AVVS-22** ([GitHub Issue #22](https://github.com/marttinroman/ai-vector-validation-suite/issues/22))
- **Local Folder:** `.context/PBI/epics/EPIC-AVVS-22-two-tier-ci-gates/`
- **Priority:** CRITICAL
- **Phase:** Phase 1: Foundation (Sprint 1-3)
- **Total Effort:** 8 SP (3 stories)
- **Description:** Wires the evaluation, retrieval, scorecard, and adversarial harnesses into a cost-controlled two-tier GitHub Actions pipeline backed by strict repository hygiene.

**User Stories (3):**
1. **AVVS-23** ([#23](https://github.com/marttinroman/ai-vector-validation-suite/issues/23)) — `FR-014` (3 SP) — As a Senior Agentic SDET (Mateo Silva), I want to a fast PR Merge Gate workflow in GitHub Actions executing deterministic schema/IR checks plus a 30–50 case golden regression set in `< 5 minutes` with automatic Step Summary scorecards, so that every Pull Request receives fast, cost-controlled regression blocking and human-readable KPIs.
2. **AVVS-24** ([#24](https://github.com/marttinroman/ai-vector-validation-suite/issues/24)) — `FR-015` (3 SP) — As a Senior Agentic SDET (Mateo Silva), I want to a scheduled Nightly / Pre-Release Sweep executing `pass^k` consistency runs, multi-turn simulations, OWASP red-team probes, and guardrail delta benchmarks under strict budget caps, so that deep stability and adversarial security risks are caught daily without slowing down every developer commit.
3. **AVVS-25** ([#25](https://github.com/marttinroman/ai-vector-validation-suite/issues/25)) — `FR-016` (2 SP) — As a Director of Engineering (Elena Vance), I want to automated CI verification of exact `==` pinned evaluation dependencies, Gitleaks secret scanning tests, and synchronized `AGENTS.md` / `CLAUDE.md` project contracts, so that silent metric score drift and accidental API key or MCP credential leaks are structurally prevented.

---

### EPIC 6: Autonomous Failure Triage & MCP Integration

- **Tracker Key:** **AVVS-26** ([GitHub Issue #26](https://github.com/marttinroman/ai-vector-validation-suite/issues/26))
- **Local Folder:** `.context/PBI/epics/EPIC-AVVS-26-autonomous-failure-triage/`
- **Priority:** MEDIUM
- **Phase:** Phase 3: Security, Guardrails & Triage (Sprint 3-4)
- **Total Effort:** 8 SP (2 stories)
- **Description:** Automates failure correlation and root-cause reporting when CI evaluation runs regress.

**User Stories (2):**
1. **AVVS-27** ([#27](https://github.com/marttinroman/ai-vector-validation-suite/issues/27)) — `FR-017` (5 SP) — As a Senior Agentic SDET (Mateo Silva), I want to an automated triage engine correlating failing `EvalRun` results against the Last Known Good Build baseline and grouping regressions into canonical `FailureBucket` clusters, so that engineers immediately see whether a broken build came from a retrieval miss, prompt drift, schema error, security bypass, or tool timeout.
2. **AVVS-28** ([#28](https://github.com/marttinroman/ai-vector-validation-suite/issues/28)) — `FR-018` (3 SP) — As a Senior Agentic SDET (Mateo Silva), I want to structured root-cause Markdown summaries generated from `TriageCluster` results for GitHub Step Summaries and optional PR comments, so that reviewers can remediate regressions directly from the PR page without digging through raw pytest logs.

---

## Epic Prioritization & Delivery Roadmap

### Phase 1: Foundation & PR Gates (Sprint 1–2)
1. **AVVS-5** ([#5](https://github.com/marttinroman/ai-vector-validation-suite/issues/5)) — Core Offline LLM & RAG Evaluation Harness
2. **AVVS-10** ([#10](https://github.com/marttinroman/ai-vector-validation-suite/issues/10)) — Vector, Embedding & Retrieval Validation
3. **AVVS-22** ([#22](https://github.com/marttinroman/ai-vector-validation-suite/issues/22)) — Two-Tier CI/CD Quality Gates & Repo Hygiene

### Phase 2: Core Observability & Stakeholder Reporting (Sprint 2–3)
1. **AVVS-14** ([#14](https://github.com/marttinroman/ai-vector-validation-suite/issues/14)) — Tracing, Trajectory Grading & Stakeholder Reporting

### Phase 3: Adversarial Security, Guardrails & Autonomous Triage (Sprint 3–4)
1. **AVVS-18** ([#18](https://github.com/marttinroman/ai-vector-validation-suite/issues/18)) — Adversarial Security, Red Teaming & Guardrail Validation
2. **AVVS-26** ([#26](https://github.com/marttinroman/ai-vector-validation-suite/issues/26)) — Autonomous Failure Triage & MCP Integration

---

## Traceability Matrix (PRD -> SRS -> GitHub Issues -> Local PBI)

| PRD Story | SRS FR | Story Key | GitHub Issue | Parent Epic | Story Points | Local Path |
| --- | --- | --- | --- | --- | --- | --- |
| US 1.1 | `FR-001` | **AVVS-6** | [#6](https://github.com/marttinroman/ai-vector-validation-suite/issues/6) | **AVVS-5** ([#5](https://github.com/marttinroman/ai-vector-validation-suite/issues/5)) | 5 SP | `epics/EPIC-AVVS-5-core-eval-harness/stories/STORY-AVVS-6-pytest-semantic-evals/story.md` |
| US 1.2 | `FR-002` | **AVVS-7** | [#7](https://github.com/marttinroman/ai-vector-validation-suite/issues/7) | **AVVS-5** ([#5](https://github.com/marttinroman/ai-vector-validation-suite/issues/5)) | 3 SP | `epics/EPIC-AVVS-5-core-eval-harness/stories/STORY-AVVS-7-promptfoo-matrix-runner/story.md` |
| US 1.3 | `FR-003` | **AVVS-8** | [#8](https://github.com/marttinroman/ai-vector-validation-suite/issues/8) | **AVVS-5** ([#5](https://github.com/marttinroman/ai-vector-validation-suite/issues/5)) | 3 SP | `epics/EPIC-AVVS-5-core-eval-harness/stories/STORY-AVVS-8-deterministic-prejudge-gates/story.md` |
| US 1.4 | `FR-004` | **AVVS-9** | [#9](https://github.com/marttinroman/ai-vector-validation-suite/issues/9) | **AVVS-5** ([#5](https://github.com/marttinroman/ai-vector-validation-suite/issues/5)) | 5 SP | `epics/EPIC-AVVS-5-core-eval-harness/stories/STORY-AVVS-9-judge-calibration-consistency/story.md` |
| US 2.1 | `FR-005` | **AVVS-11** | [#11](https://github.com/marttinroman/ai-vector-validation-suite/issues/11) | **AVVS-10** ([#10](https://github.com/marttinroman/ai-vector-validation-suite/issues/10)) | 5 SP | `epics/EPIC-AVVS-10-vector-retrieval-validation/stories/STORY-AVVS-11-offline-ir-benchmarks/story.md` |
| US 2.2 | `FR-006` | **AVVS-12** | [#12](https://github.com/marttinroman/ai-vector-validation-suite/issues/12) | **AVVS-10** ([#10](https://github.com/marttinroman/ai-vector-validation-suite/issues/10)) | 5 SP | `epics/EPIC-AVVS-10-vector-retrieval-validation/stories/STORY-AVVS-12-hybrid-retrieval-matrix/story.md` |
| US 2.3 | `FR-007` | **AVVS-13** | [#13](https://github.com/marttinroman/ai-vector-validation-suite/issues/13) | **AVVS-10** ([#10](https://github.com/marttinroman/ai-vector-validation-suite/issues/10)) | 3 SP | `epics/EPIC-AVVS-10-vector-retrieval-validation/stories/STORY-AVVS-13-phoenix-embedding-drift/story.md` |
| US 3.1 | `FR-008` | **AVVS-15** | [#15](https://github.com/marttinroman/ai-vector-validation-suite/issues/15) | **AVVS-14** ([#14](https://github.com/marttinroman/ai-vector-validation-suite/issues/14)) | 3 SP | `epics/EPIC-AVVS-14-tracing-trajectory-reporting/stories/STORY-AVVS-15-otel-openinference-spans/story.md` |
| US 3.2 | `FR-009` | **AVVS-16** | [#16](https://github.com/marttinroman/ai-vector-validation-suite/issues/16) | **AVVS-14** ([#14](https://github.com/marttinroman/ai-vector-validation-suite/issues/14)) | 5 SP | `epics/EPIC-AVVS-14-tracing-trajectory-reporting/stories/STORY-AVVS-16-agent-trajectory-grading/story.md` |
| US 3.3 | `FR-010` | **AVVS-17** | [#17](https://github.com/marttinroman/ai-vector-validation-suite/issues/17) | **AVVS-14** ([#14](https://github.com/marttinroman/ai-vector-validation-suite/issues/14)) | 3 SP | `epics/EPIC-AVVS-14-tracing-trajectory-reporting/stories/STORY-AVVS-17-stakeholder-ci-scorecards/story.md` |
| US 4.1 | `FR-011` | **AVVS-19** | [#19](https://github.com/marttinroman/ai-vector-validation-suite/issues/19) | **AVVS-18** ([#18](https://github.com/marttinroman/ai-vector-validation-suite/issues/18)) | 5 SP | `epics/EPIC-AVVS-18-adversarial-security-guardrails/stories/STORY-AVVS-19-owasp-redteam-sweeps/story.md` |
| US 4.2 | `FR-012` | **AVVS-20** | [#20](https://github.com/marttinroman/ai-vector-validation-suite/issues/20) | **AVVS-18** ([#18](https://github.com/marttinroman/ai-vector-validation-suite/issues/18)) | 5 SP | `epics/EPIC-AVVS-18-adversarial-security-guardrails/stories/STORY-AVVS-20-garak-pyrit-attacks/story.md` |
| US 4.3 | `FR-013` | **AVVS-21** | [#21](https://github.com/marttinroman/ai-vector-validation-suite/issues/21) | **AVVS-18** ([#18](https://github.com/marttinroman/ai-vector-validation-suite/issues/18)) | 3 SP | `epics/EPIC-AVVS-18-adversarial-security-guardrails/stories/STORY-AVVS-21-guardrail-delta-benchmarks/story.md` |
| US 5.1 | `FR-014` | **AVVS-23** | [#23](https://github.com/marttinroman/ai-vector-validation-suite/issues/23) | **AVVS-22** ([#22](https://github.com/marttinroman/ai-vector-validation-suite/issues/22)) | 3 SP | `epics/EPIC-AVVS-22-two-tier-ci-gates/stories/STORY-AVVS-23-fast-pr-gate/story.md` |
| US 5.2 | `FR-015` | **AVVS-24** | [#24](https://github.com/marttinroman/ai-vector-validation-suite/issues/24) | **AVVS-22** ([#22](https://github.com/marttinroman/ai-vector-validation-suite/issues/22)) | 3 SP | `epics/EPIC-AVVS-22-two-tier-ci-gates/stories/STORY-AVVS-24-scheduled-nightly-sweep/story.md` |
| US 5.3 | `FR-016` | **AVVS-25** | [#25](https://github.com/marttinroman/ai-vector-validation-suite/issues/25) | **AVVS-22** ([#22](https://github.com/marttinroman/ai-vector-validation-suite/issues/22)) | 2 SP | `epics/EPIC-AVVS-22-two-tier-ci-gates/stories/STORY-AVVS-25-pinned-versions-gitleaks/story.md` |
| US 6.1 | `FR-017` | **AVVS-27** | [#27](https://github.com/marttinroman/ai-vector-validation-suite/issues/27) | **AVVS-26** ([#26](https://github.com/marttinroman/ai-vector-validation-suite/issues/26)) | 5 SP | `epics/EPIC-AVVS-26-autonomous-failure-triage/stories/STORY-AVVS-27-baseline-failure-clustering/story.md` |
| US 6.2 | `FR-018` | **AVVS-28** | [#28](https://github.com/marttinroman/ai-vector-validation-suite/issues/28) | **AVVS-26** ([#26](https://github.com/marttinroman/ai-vector-validation-suite/issues/26)) | 3 SP | `epics/EPIC-AVVS-26-autonomous-failure-triage/stories/STORY-AVVS-28-pr-triage-summaries/story.md` |

---

## Next Steps

1. **Fase 5 (Shift-Left Testing):** Generate `feature-test-plan.md` per Epic and `acceptance-test-plan.md` per Story inside `.context/PBI/epics/`.
2. **Fase 6 (Planning):** Generate `feature-implementation-plan.md` per Epic and `implementation-plan.md` per Story.
3. **Incremental Post-MVP Features:** Use `.prompts/fase-4-specification/pbi-add-feature.md` following the GitHub-First -> Project #3 -> Local Mirror protocol.
