# Feature Test Plan: EPIC-AVVS-22-two-tier-ci-gates — Two-Tier CI/CD Quality Gates & Repo Hygiene

**Date:** 2026-12-30
**QA Lead:** AI-TestOps Shift-Left QA
**Epic Tracker Key:** AVVS-22 ([GitHub Issue #22](https://github.com/marttinroman/ai-vector-validation-suite/issues/22))
**Status:** Approved (Shift-Left Baseline)

---

## 1. Business Context Analysis

### Business Value & Key Value Propositions
- Enforces fast (`< 5 min`) PR regression blocking on 30–50 golden cases while shifting expensive `pass^k` and red-team sweeps to nightly schedules.
- Prevents silent metric drift through strict `==` dependency version-pinning hygiene checks.
- Guarantees zero leaked API keys or MCP credentials via Gitleaks and masked configuration serialization.

### Success Metrics (KPIs Impacted)
- PR Merge Gate runtime `< 5 minutes` (MVP KPI #1).
- `0` leaked secrets across commits, logs, and artifacts (MVP KPI #4).
- `100%` reproducible green baseline on clean clones (MVP KPI #5).

### User Impact (PRD Personas)
- **Mateo Silva (Senior Agentic SDET — Primary):** Maintains `.github/workflows/eval.yml`, PR golden dataset caps, and artifact publishing.
- **Elena Vance (Director of Engineering — Secondary):** Relies on Gitleaks and pinned versions for supply-chain and governance auditability.

### Critical User Journeys Enabled
- **Journey 1 (Happy Path):** PR Merge Gate completing in `< 5 min` and posting `$GITHUB_STEP_SUMMARY`.
- **Journey 3 (Step 1):** Scheduled Nightly Sweep running under bounded timeouts and cost ceilings.

---

## 2. Technical Architecture Analysis

### Architecture Components Involved
- **CLI / Reporting Surface:** `python -m avvs.cli run --tier pr_gate|nightly`, `$GITHUB_STEP_SUMMARY` Markdown output, CI artifacts.
- **Core Harness / Backend:** `.github/workflows/eval.yml`, `.gitleaks.toml`, `src/avvs/cli.py`, `requirements.txt`, `AGENTS.md`, `.agents/project.yaml`.
- **Runner OpenAPI Contracts:** CLI / CI orchestration layer backing `/api/evaluations` tiers (`pr_gate` | `nightly`).
- **Datasets & Storage:** `datasets/golden_pr_gate_v1.json` (30–50 curated cases) + CI run artifacts.
- **External / Optional Docker Services:** GitHub Actions `ubuntu-latest` runners & `gitleaks/gitleaks-action@v2`.

### Critical Integration Points
**Internal Integration Points:**
- `avvs.cli` -> Stage-1 Deterministic + IR -> Stage-2 Golden Semantic / Nightly Security -> Scorecard & Triage writers.
- `tests/test_repo_hygiene.py` -> `requirements.txt`, `.gitignore`, `.gitleaks.toml`, `.agents/project.yaml`.

**External Integration Points:**
- GitHub Actions workflow <-> `$GITHUB_STEP_SUMMARY` & `actions/upload-artifact@v4`.

**Critical Data Flow:**
```text
Git Push / PR / Cron -> Gitleaks Secret Scan -> Tier Router (pr_gate vs nightly) -> Budget-Bounded Eval CLI -> Artifacts + $GITHUB_STEP_SUMMARY
```

---

## 3. Risk Analysis

### Technical Risks
#### Technical Risk 1: External contributor / fork PRs lack repository LLM API secrets and fail CI unexpectedly
- **Impact:** Medium | **Likelihood:** High | **Area Affected:** GitHub Actions `pr-merge-gate` (`FR-014`)
- **Mitigation Strategy:** Default offline fixture evaluation mode works deterministically with zero external API keys, upgrading to live provider calls when secrets are configured.
- **Test Coverage Required:** CI test executing `python -m avvs.cli run --tier pr_gate` with clean environment (`unset OPENAI_API_KEY`).

#### Technical Risk 2: Failing nightly security gate skips artifact upload unless `if: always()` is set
- **Impact:** High | **Likelihood:** Medium | **Area Affected:** GitHub Actions `nightly-sweep` (`FR-015`)
- **Mitigation Strategy:** Configure artifact upload and `$GITHUB_STEP_SUMMARY` steps with `if: always()` in `.github/workflows/eval.yml`.
- **Test Coverage Required:** Workflow YAML structural audit test verifying `if: always()` on reporting steps.

### Business Risks
#### Business Risk 1: Unpinned transitive or direct eval dependency alters faithfulness scores overnight
- **Impact on Business:** Causes phantom CI breakages across open PRs and invalidates historical baseline comparisons.
- **Impact on Users:** All engineering teams.
- **Likelihood:** High
- **Mitigation Strategy:** Automated `test_repo_hygiene.py` failing CI if any package line in `requirements.txt` lacks exact `==` pinning.

### Integration Risks
#### Integration Risk 1: CLI Summary Writer <-> GitHub `$GITHUB_STEP_SUMMARY` file path
- **What Could Go Wrong:** Unset `$GITHUB_STEP_SUMMARY` locally or >1MB output causes crash or GitHub truncation.
- **Impact:** Low
- **Mitigation:** Write to `$GITHUB_STEP_SUMMARY` only when env var exists and is writable; cap rendered Markdown under `64 KB`.

---

## 4. Critical Analysis & Questions for PO / Dev

### Ambiguities Identified
**Ambiguity 1** (*Found in STORY-AVVS-23 (#23)*):
- **Question:** ForPO: When `datasets/golden_pr_gate_v1.json` exceeds `AVVS_PR_GOLDEN_MAX_CASES` (50), should the PR gate hard-fail config validation or truncate to the first 50 cases with a warning?
- **Impact if Unclarified:** Hard-fail enforces dataset curation discipline; truncation could silently skip newly added cases.

### Missing Information
**Missing 1:** Default `max_run_cost_usd` budget cap for `nightly-sweep` in `AVVSSettings` (`FR-015`).
- **Needed For:** Testing budget-exhaustion circuit breaker deterministically.
- **Recommended Default / Suggestion:** Add `nightly_max_cost_usd: float = 5.00` to `AVVSSettings` (`AVVS_NIGHTLY_MAX_COST_USD`).

### Suggested Improvements (Before Implementation)
**Improvement 1** (*Affects STORY-AVVS-23 (#23)*):
- **Current State:** Behavior on `> 50` PR golden cases says "enforces or warns".
- **Suggested Change:** Hard-fail validation when `len(cases) > pr_golden_max_cases` (or `< 30` in official PR golden file) so engineers explicitly move extra cases to the nightly dataset.
- **Quality Benefit:** Prevents silent omission of test cases while strictly protecting the `< 5 min` PR SLA.

---

## 5. Test Strategy & NFR Validation

### Test Scope
- **In Scope:** Deterministic unit tests (`> 80%` coverage), Pydantic v2 / OpenAPI 3.0.3 schema parity, offline fixture integration tests, CLI exit-code verification, and NFR latency/hygiene assertions.
- **Out of Scope (This Epic):**
  - Azure DevOps hosted pipeline execution (GitHub Actions is primary MVP runner; CLI remains CI-agnostic).

### Test Levels & Tooling
- **Unit Testing (`pytest`):** `> 80%` coverage on calculators, validators, redactors, and formatters using zero-network deterministic fixtures.
- **Integration Testing (`pytest` + CLI / Docker profiles):** Adapter contracts, multi-stage pipeline handoffs, and graceful offline degradation when optional Docker services (`pgvector`, `Phoenix`, `Langfuse`) are stopped.
- **Contract Testing (Pydantic v2 + OpenAPI 3.0.3):** Verify generated payloads conform to `src/avvs/schemas.py` and `.context/SRS/api-contracts.yaml`.
- **End-to-End CI Pipeline Testing (GitHub Actions):** Validate `pr-merge-gate` (`< 5 min`) and `nightly-sweep` behavior, exit codes, Gitleaks secret hygiene, and `$GITHUB_STEP_SUMMARY` artifact publishing.

### Entry & Exit Criteria
- **Entry Criteria:** Epic & child stories synced in GitHub Issues + `.context/PBI/`; Fase 3 `src/avvs/` contracts compiled; shift-left ambiguities reviewed.
- **Exit Criteria:** All child Story `acceptance-test-plan.md` suites passing; `> 80%` deterministic unit coverage; `0` Gitleaks findings; CI green on PR.

### Story-Level Test Estimates
- `AVVS-23` (#23 — Fast PR Merge Gate): 6 test outlines + CLI/Step Summary integration checks.
- `AVVS-24` (#24 — Scheduled Nightly Sweep): 5 test outlines + cost-cap circuit-breaker tests.
- `AVVS-25` (#25 — Pinned versions & Gitleaks hygiene): 6 test outlines + pin/secret-masking parametrization.
