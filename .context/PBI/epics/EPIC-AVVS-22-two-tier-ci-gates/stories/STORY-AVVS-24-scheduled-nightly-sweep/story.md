# Wire scheduled Nightly / Pre-Release Sweep for pass^k and adversarial suites

**Tracker Key:** AVVS-24 ([GitHub Issue #24](https://github.com/marttinroman/ai-vector-validation-suite/issues/24))
**Epic:** EPIC-AVVS-22-two-tier-ci-gates (Two-Tier CI/CD Quality Gates & Repo Hygiene — [#22](https://github.com/marttinroman/ai-vector-validation-suite/issues/22))
**Related FR:** `FR-015`
**Priority:** Medium
**Story Points:** 3
**Status:** To Do
**Assignee:** null

---

## User Story

**As a** Senior Agentic SDET (Mateo Silva)
**I want to** a scheduled Nightly / Pre-Release Sweep executing `pass^k` consistency runs, multi-turn simulations, OWASP red-team probes, and guardrail delta benchmarks under strict budget caps
**So that** deep stability and adversarial security risks are caught daily without slowing down every developer commit

---

## Scope

### In Scope

- Update `nightly-sweep` job in `.github/workflows/eval.yml` (cron `0 3 * * *` + manual `workflow_dispatch`) to execute calibration/consistency (`pass^k`), OWASP red-team, Garak/PyRIT fixtures, and guardrail delta benchmarks.
- Per-job timeout (`30 min`) and token/cost budget cap enforcement.
- Nightly scorecard + security artifact upload.

### Out of Scope

- PagerDuty/Slack commercial webhook integrations (uses GitHub Actions run status & artifacts).

---

## Acceptance Criteria (Gherkin format)

### Scenario 1: Scheduled nightly run executes full consistency and security sweep

- **Given:** the `0 3 * * *` cron schedule or manual `workflow_dispatch` with `tier = nightly`
- **When:** `nightly-sweep` runs
- **Then:** `pass^k`, OWASP red-team, and guardrail delta suites execute and publish a complete nightly scorecard artifact including `asr_delta`

### Scenario 2: Token/cost budget ceiling halts runaway nightly sweep safely

- **Given:** a nightly run configured with a strict `max_run_cost_usd` cap that is reached mid-sweep
- **When:** cumulative cost exceeds the configured budget ceiling
- **Then:** remaining non-executed cases abort cleanly, partial scorecard artifacts are preserved, and the job exits non-zero citing budget exhaustion

### Scenario 3: Pull request events do not incur nightly sweep execution cost

- **Given:** a standard `pull_request` event
- **When:** GitHub Actions evaluates job conditions
- **Then:** `nightly-sweep` does not execute paid nightly red-team probes on routine PR commits

---

## Business Rules

- Nightly runs must enforce both wall-clock timeout (`<= 30 min`) and cumulative token/cost ceilings.
- Partial artifacts must always be uploaded (`if: always()`) even when a security gate fails.

---

## Workflow

1. Trigger via cron or manual `workflow_dispatch (tier=nightly)`.
2. Run `pytest -m nightly` / CLI `--tier nightly` (calibration + `pass^k` + red-team + guardrail delta).
3. Publish nightly scorecard and security artifacts with `if: always()`.

---

## Mockups / Artifacts

- CLI terminal output + structured JSON/Markdown/HTML artifacts (`scorecard.md`, `scorecard.html`, `scorecard.json`, `triage-summary.md`) aligned with `.context/SRS/api-contracts.yaml`.

---

## Technical Notes

### Reporting / CLI Surface

GitHub Actions Nightly Step Summary + artifacts.

### Core Harness / Backend

`.github/workflows/eval.yml`, `src/avvs/cli.py`.

### Datasets / Vector & Storage

Nightly scorecard & red-team artifacts.

---

## Dependencies

### Blocked By

- **AVVS-9** ([#9](https://github.com/marttinroman/ai-vector-validation-suite/issues/9) — Validate LLM judge calibration agreement and pass@k / pass^k stability), **AVVS-19** ([#19](https://github.com/marttinroman/ai-vector-validation-suite/issues/19) — Run OWASP LLM/Agentic Top 10 and NIST AI RMF adversarial sweeps), **AVVS-20** ([#20](https://github.com/marttinroman/ai-vector-validation-suite/issues/20) — Execute Garak baseline scans and bounded PyRIT multi-turn RAG/MCP attacks), **AVVS-21** ([#21](https://github.com/marttinroman/ai-vector-validation-suite/issues/21) — Measure NeMo Guardrails Attack Success Rate (ASR) reduction vs. latency delta)

### Blocks

- None

### Related Stories

- **AVVS-23** ([#23](https://github.com/marttinroman/ai-vector-validation-suite/issues/23) — Wire fast PR Merge Gate (< 5 min) with 30-50 golden cases and Step Summary scorecard)

---

## Definition of Done

- [ ] Implementation complete and aligned with Pydantic v2 / TypeScript strict contracts
- [ ] Unit tests passing with `> 80%` coverage on deterministic logic
- [ ] Integration / golden fixture benchmark passing via `pytest` / Promptfoo
- [ ] Zero leaked secrets verified by Gitleaks (`.gitleaks.toml`)
- [ ] Pull Request reviewed and CI `pr-merge-gate` green
- [ ] Documentation and GitHub Project #3 status updated
- [ ] All Gherkin acceptance criteria scenarios verified

---

## Testing Strategy

See: `.context/PBI/epics/EPIC-AVVS-22-two-tier-ci-gates/stories/STORY-AVVS-24-scheduled-nightly-sweep/acceptance-test-plan.md` (created in Fase 5)

**Test Cases Expected:** Detailed test cases covering happy path, validation/error handling, boundary/edge cases, and secret/security hygiene.

---

## Related Documentation

- **Epic:** `.context/PBI/epics/EPIC-AVVS-22-two-tier-ci-gates/epic.md`
- **PRD:** `.context/PRD/user-journeys.md`, `.context/PRD/mvp-scope.md`
- **SRS:** `.context/SRS/functional-specs.md` (`FR-015`)
- **API Contracts:** `.context/SRS/api-contracts.yaml`
