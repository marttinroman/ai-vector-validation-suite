# Feature Test Plan: EPIC-AVVS-26-autonomous-failure-triage — Autonomous Failure Triage & MCP Integration

**Date:** 2026-12-30
**QA Lead:** AI-TestOps Shift-Left QA
**Epic Tracker Key:** AVVS-26 ([GitHub Issue #26](https://github.com/marttinroman/ai-vector-validation-suite/issues/26))
**Status:** Approved (Shift-Left Baseline)

---

## 1. Business Context Analysis

### Business Value & Key Value Propositions
- Automatically diffs failing runs against the Last Known Good Build baseline and clusters regressions into 5 actionable root-cause buckets.
- Strictly separates transient infrastructure/API timeouts (`tool_timeout`) from real model/retrieval/security regressions.
- Delivers PR-ready `triage-summary.md` remediation reports with 100% offline fallback when optional MCP or GitHub tokens are absent.

### Success Metrics (KPIs Impacted)
- `< 1 second` triage clustering & summary generation on 500-case `EvalRun` diffs.
- `100%` separation accuracy between `tool_timeout` and functional/security buckets (SRS NFR Section 4).

### User Impact (PRD Personas)
- **Mateo Silva (Senior Agentic SDET — Primary):** Uses automated triage summaries on PRs instead of manually diffing JSON logs.
- **Priya Nair (AI / Agent Engineer — Secondary):** Immediately sees whether to fix chunking (`retrieval_miss`) or prompt instructions (`prompt_drift`).

### Critical User Journeys Enabled
- **Journey 3 (Step 3):** Autonomous triage correlating nightly/PR failures against the Last Known Good Build and degrading gracefully when optional MCP credentials are absent.

---

## 2. Technical Architecture Analysis

### Architecture Components Involved
- **CLI / Reporting Surface:** `artifacts/triage.json`, `artifacts/triage-summary.md`, `$GITHUB_STEP_SUMMARY` block, optional `gh pr comment`.
- **Core Harness / Backend:** `src/avvs/reporting/triage.py`, `src/avvs/schemas.py` (`TriageCluster`, `FailureBucket`).
- **Runner OpenAPI Contracts:** `POST /api/evaluations/{runId}/triage` (per `.context/SRS/api-contracts.yaml`).
- **Datasets & Storage:** Current `EvalRun` JSON + optional baseline `EvalRun` JSON.
- **External / Optional Docker Services:** Optional `gh` CLI / Playwright MCP context (graceful offline fallback mandatory).

### Critical Integration Points
**Internal Integration Points:**
- `EvalRun.results` (`CaseResult[]`) + Baseline `EvalRun` -> Baseline Delta & `TriageCluster` Engine (`FR-017`).
- `TriageCluster[]` -> GFM Markdown Renderer (`triage-summary.md`, `FR-018`).

**External Integration Points:**
- Optional PR Comment Poster <-> `gh pr comment` / GitHub REST API.

**Critical Data Flow:**
```text
Current EvalRun JSON + Optional Baseline EvalRun JSON -> Regression Diff (new vs persistent vs recovered) -> Bucket Clusterer (5 canonical buckets) -> triage.json + triage-summary.md
```

---

## 3. Risk Analysis

### Technical Risks
#### Technical Risk 1: Failed `CaseResult` missing an explicit `failure_bucket` (`None`) causes silent drop during clustering
- **Impact:** High | **Likelihood:** Medium | **Area Affected:** Failure Clusterer (`FR-017`)
- **Mitigation Strategy:** Infer deterministic fallback bucket from `CaseResult.stage` (`deterministic -> schema_violation`, `semantic -> prompt_drift`, `adversarial -> security_bypass`) if `failure_bucket` is `None`, ensuring `sum(cluster.case_count) == total_failed_cases`.
- **Test Coverage Required:** Unit test passing a failed `CaseResult(passed=False, failure_bucket=None)` and asserting zero dropped failures.

#### Technical Risk 2: Oversized failure lists exceed GitHub Step Summary / PR comment `64 KB` size limit
- **Impact:** Medium | **Likelihood:** Low | **Area Affected:** Triage Markdown Formatter (`FR-018`)
- **Mitigation Strategy:** Cap inline listed `case_ids` per cluster (e.g., top 15 + `"... and N more in triage.json"`) to guarantee compact `< 64 KB` Markdown.
- **Test Coverage Required:** Boundary test with 500 failing cases asserting `len(markdown.encode("utf-8")) < 65536`.

### Business Risks
#### Business Risk 1: Persistent pre-existing failures mixed indistinctly with newly introduced PR regressions
- **Impact on Business:** Developers waste time chasing pre-existing issues or ignore noisy triage comments.
- **Impact on Users:** Mateo Silva & Priya Nair.
- **Likelihood:** Medium
- **Mitigation Strategy:** Explicitly tag each failing case as `newly_regressed` (passed in baseline -> failed now) vs `persistent_failure` (failed in both).

### Integration Risks
#### Integration Risk 1: Optional PR Commenter <-> GitHub CLI / Token Permissions on Fork PRs
- **What Could Go Wrong:** Read-only `GITHUB_TOKEN` on fork PR returns HTTP 403 and fails the entire CI job.
- **Impact:** Medium
- **Mitigation:** Wrap optional comment posting in non-fatal error handler that logs info notice and preserves local `triage-summary.md` + Step Summary.

---

## 4. Critical Analysis & Questions for PO / Dev

### Ambiguities Identified
**Ambiguity 1** (*Found in STORY-AVVS-27 (#27)*):
- **Question:** ForPO: If a case failed in the baseline with `retrieval_miss` and still fails in the current run with `security_bypass`, should it be highlighted as a *bucket shift / new regression*?
- **Impact if Unclarified:** Treating it solely as a persistent failure could hide a newly introduced security vulnerability.

### Missing Information
**Missing 1:** Canonical ordering of `TriageCluster` entries in `triage-summary.md` (`FR-018`).
- **Needed For:** Deterministic snapshot/golden Markdown testing.
- **Recommended Default / Suggestion:** Order clusters by severity priority: `security_bypass` -> `retrieval_miss` -> `schema_violation` -> `prompt_drift` -> `tool_timeout`.

### Suggested Improvements (Before Implementation)
**Improvement 1** (*Affects STORY-AVVS-27 (#27)*):
- **Current State:** Distinguishes newly regressed vs persistent failures only by pass/fail boolean.
- **Suggested Change:** Treat a `failure_bucket` change (e.g., `retrieval_miss -> security_bypass`) as a newly surfaced regression in the target bucket.
- **Quality Benefit:** Prevents masked root-cause shifts across commits.

---

## 5. Test Strategy & NFR Validation

### Test Scope
- **In Scope:** Deterministic unit tests (`> 80%` coverage), Pydantic v2 / OpenAPI 3.0.3 schema parity, offline fixture integration tests, CLI exit-code verification, and NFR latency/hygiene assertions.
- **Out of Scope (This Epic):**
  - Autonomous LLM code-patch generation or automatic PR merging.

### Test Levels & Tooling
- **Unit Testing (`pytest`):** `> 80%` coverage on calculators, validators, redactors, and formatters using zero-network deterministic fixtures.
- **Integration Testing (`pytest` + CLI / Docker profiles):** Adapter contracts, multi-stage pipeline handoffs, and graceful offline degradation when optional Docker services (`pgvector`, `Phoenix`, `Langfuse`) are stopped.
- **Contract Testing (Pydantic v2 + OpenAPI 3.0.3):** Verify generated payloads conform to `src/avvs/schemas.py` and `.context/SRS/api-contracts.yaml`.
- **End-to-End CI Pipeline Testing (GitHub Actions):** Validate `pr-merge-gate` (`< 5 min`) and `nightly-sweep` behavior, exit codes, Gitleaks secret hygiene, and `$GITHUB_STEP_SUMMARY` artifact publishing.

### Entry & Exit Criteria
- **Entry Criteria:** Epic & child stories synced in GitHub Issues + `.context/PBI/`; Fase 3 `src/avvs/` contracts compiled; shift-left ambiguities reviewed.
- **Exit Criteria:** All child Story `acceptance-test-plan.md` suites passing; `> 80%` deterministic unit coverage; `0` Gitleaks findings; CI green on PR.

### Story-Level Test Estimates
- `AVVS-27` (#27 — Baseline failure clustering): 6 test outlines + 5-bucket/baseline-diff parametrization.
- `AVVS-28` (#28 — PR triage Markdown summaries): 5 test outlines + `64 KB` truncation & token-fallback checks.
