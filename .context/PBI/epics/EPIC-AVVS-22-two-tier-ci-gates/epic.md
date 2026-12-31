# Two-Tier CI/CD Quality Gates & Repo Hygiene

**Tracker Key:** AVVS-22 ([GitHub Issue #22](https://github.com/marttinroman/ai-vector-validation-suite/issues/22))
**Status:** To Do
**Priority:** CRITICAL
**Phase:** Phase 1: Foundation (Sprint 1-3)
**Total Story Points:** 8 SP

---

## Epic Description

Wires the evaluation, retrieval, scorecard, and adversarial harnesses into a cost-controlled two-tier GitHub Actions pipeline backed by strict repository hygiene.

Building upon the Fase 3 `.github/workflows/eval.yml` and `.gitleaks.toml` skeleton, this epic activates the live **PR Merge Gate** (`< 5 min`, deterministic + 30–50 golden cases + Step Summary scorecard artifact upload), the **Nightly / Pre-Release Sweep** (`pass^k` + OWASP red-team + guardrail delta), and automated lockfile/version-pinning & secret-hygiene verification.

**Business Value:**
Delivers fast (< 5 min) PR regression protection without blowing monthly LLM judge budgets, while ensuring zero leaked API keys/MCP credentials and zero silent score drift from unpinned dependencies.

---

## User Stories

1. **AVVS-23** ([#23](https://github.com/marttinroman/ai-vector-validation-suite/issues/23)) — `FR-014` (3 SP) — As a Senior Agentic SDET (Mateo Silva), I want to a fast PR Merge Gate workflow in GitHub Actions executing deterministic schema/IR checks plus a 30–50 case golden regression set in `< 5 minutes` with automatic Step Summary scorecards, so that every Pull Request receives fast, cost-controlled regression blocking and human-readable KPIs.
2. **AVVS-24** ([#24](https://github.com/marttinroman/ai-vector-validation-suite/issues/24)) — `FR-015` (3 SP) — As a Senior Agentic SDET (Mateo Silva), I want to a scheduled Nightly / Pre-Release Sweep executing `pass^k` consistency runs, multi-turn simulations, OWASP red-team probes, and guardrail delta benchmarks under strict budget caps, so that deep stability and adversarial security risks are caught daily without slowing down every developer commit.
3. **AVVS-25** ([#25](https://github.com/marttinroman/ai-vector-validation-suite/issues/25)) — `FR-016` (2 SP) — As a Director of Engineering (Elena Vance), I want to automated CI verification of exact `==` pinned evaluation dependencies, Gitleaks secret scanning tests, and synchronized `AGENTS.md` / `CLAUDE.md` project contracts, so that silent metric score drift and accidental API key or MCP credential leaks are structurally prevented.

---

## Scope

### In Scope

- Production PR Merge Gate job executing deterministic + 30–50 golden regression cases in `< 5 minutes` and publishing `scorecard.md` to `$GITHUB_STEP_SUMMARY` + artifact upload.
- Production Nightly / Pre-Release Sweep job executing `pass^k`, multi-turn, red-team, and guardrail delta suites with bounded timeouts and token budgets.
- CI version-pinning verifier, Gitleaks secret enforcement, and finalized `AGENTS.md` / `CLAUDE.md` variable alignment.

### Out of Scope (Future)

- Deploying cloud Kubernetes clusters or managed CD pipelines for third-party web apps.

---

## Acceptance Criteria (Epic Level)

1. PR Merge Gate finishes in `< 5 minutes` on GitHub Actions, uploads `scorecard.{json,md,html}`, and writes the Markdown scorecard to `$GITHUB_STEP_SUMMARY`.
2. Nightly Sweep runs cleanly via `schedule` or `workflow_dispatch` (`tier: nightly`) within timeout/budget caps.
3. CI fails immediately if any dependency in `requirements.txt` is unpinned or if Gitleaks detects a secret.

---

## Related Functional Requirements

- **FR-014:** Execute a fast PR Merge Gate in GitHub Actions
- **FR-015:** Execute a scheduled Nightly / Pre-Release Sweep
- **FR-016:** Enforce pinned framework versions, Gitleaks, and agent contracts

See: `.context/SRS/functional-specs.md`

---

## Technical Considerations

- **Base Workflow:** Evolves `.github/workflows/eval.yml` and `.gitleaks.toml` created in Fase 3 (PR #4).
- **Deterministic CI Baseline:** Uses offline/deterministic fixture providers by default when external LLM secrets are absent on fork PRs, upgrading seamlessly when repo secrets are configured.
- **Step Summaries:** Appends `scorecard.md` and `triage-summary.md` directly to `$GITHUB_STEP_SUMMARY`.

---

## Dependencies

### External Dependencies

- GitHub Actions `ubuntu-latest` runners, `gitleaks/gitleaks-action@v2`

### Internal Dependencies

- Fase 3 `.github/workflows/eval.yml`, Epic 1, Epic 2, Epic 3, Epic 4

### Blocks

- **AVVS-26** ([#26](https://github.com/marttinroman/ai-vector-validation-suite/issues/26) — Autonomous Failure Triage & MCP Integration)

---

## Success Metrics

### Functional Metrics

- PR Merge Gate runtime `< 5 minutes`.
- `0` unpinned dependencies in `requirements.txt` and `0` leaked secrets.

### Business Metrics

- `100%` reproducible green CI runs on clean clones.

---

## Risks & Mitigations

| Risk | Impact | Probability | Mitigation |
| --- | --- | --- | --- |
| Fork PRs without repository secrets fail attempting live LLM API calls | Medium | High | Provide deterministic golden baseline mode when provider API keys are absent in CI env. |

---

## Testing Strategy

See: `.context/PBI/epics/EPIC-AVVS-22-two-tier-ci-gates/feature-test-plan.md` (created in Fase 5)

### Test Coverage Requirements

- **Unit Tests:** `> 80%` coverage on deterministic evaluators, calculators, schemas, and formatters.
- **Integration Tests:** Adapter contracts, golden dataset loaders, CLI & scorecard pipelines.
- **CI Quality Gate Validation:** End-to-end execution inside GitHub Actions (`pr-merge-gate` / `nightly-sweep`).

---

## Implementation Plan

See: `.context/PBI/epics/EPIC-AVVS-22-two-tier-ci-gates/feature-implementation-plan.md` (created in Fase 6)

### Recommended Story Order

1. **AVVS-23** — Wire fast PR Merge Gate (< 5 min) with 30-50 golden cases and Step Summary scorecard (3 SP)
2. **AVVS-24** — Wire scheduled Nightly / Pre-Release Sweep for pass^k and adversarial suites (3 SP)
3. **AVVS-25** — Enforce pinned eval versions, Gitleaks secret checks, and finalized AGENTS.md contracts (2 SP)

### Estimated Effort

- **Development:** 1 sprint
- **Testing & Calibration:** 0.5 sprint
- **Total:** 1.5 sprints (8 SP)

---

## Related Documentation

- **PRD:** `.context/PRD/executive-summary.md`, `.context/PRD/mvp-scope.md`
- **SRS:** `.context/SRS/functional-specs.md`
- **Architecture:** `.context/SRS/architecture-specs.md`
- **API Contracts:** `.context/SRS/api-contracts.yaml`
