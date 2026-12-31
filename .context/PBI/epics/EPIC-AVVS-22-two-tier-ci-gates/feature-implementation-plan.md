# Feature Implementation Plan: AVVS-22 - Two-Tier CI/CD Quality Gates & Repo Hygiene

## Overview

Esta feature implementa **Two-Tier CI/CD Quality Gates & Repo Hygiene** dentro de AI Vector Validation Suite.

**Alcance**
- AVVS-23 (FR-014): As a Senior Agentic SDET (Mateo Silva), I want to a fast PR Merge Gate workflow in GitHub Actions executing deterministic schema/IR checks plus a 30–50 case golden regression set in `< 5 minutes` with automatic Step Summary scorecards, so that every Pull Request receives fast, cost-controlled regression blocking and human-readable KPIs.
- AVVS-24 (FR-015): As a Senior Agentic SDET (Mateo Silva), I want to a scheduled Nightly / Pre-Release Sweep executing `pass^k` consistency runs, multi-turn simulations, OWASP red-team probes, and guardrail delta benchmarks under strict budget caps, so that deep stability and adversarial security risks are caught daily without slowing down every developer commit.
- AVVS-25 (FR-016): As a Director of Engineering (Elena Vance), I want to automated CI verification of exact `==` pinned evaluation dependencies, Gitleaks secret scanning tests, and synchronized `AGENTS.md` / `CLAUDE.md` project contracts, so that silent metric score drift and accidental API key or MCP credential leaks are structurally prevented.

**Stack técnico**
- Backend: Python 3.11+, Pydantic v2, pytest
- TypeScript/YAML: Promptfoo and YAML configuration where applicable
- Data: Git-versioned fixtures and pluggable vector adapters
- Observability: OpenTelemetry/OpenInference, optional Langfuse/Phoenix
- Security: Gitleaks, bounded red-team runners, secret redaction
- CI: GitHub Actions/Azure DevOps
- Testing: pytest, pytest-cov, Ruff

## Technical Decisions

### Decision 1: Contract-first Pydantic v2
**Chosen:** Use canonical models in `src/avvs/schemas.py` and settings in `src/avvs/config.py`.

**Reasoning**
- ✅ Shared CLI, HTTP, pytest, and report contracts.
- ✅ Fail-fast validation before provider or database calls.
- ❌ Trade-off: External YAML/TypeScript contracts require explicit parity checks.

**Implementation notes**
- Use enums for stages, tiers, and failure buckets.
- Validate ranges, identifiers, timestamps, and collections.
- Serialize JSON with `model_dump(mode="json")`.

### Decision 2: Deterministic-first execution
**Chosen:** Run schema, citation, regex, budget, and IR checks before judge or adversarial stages.

**Reasoning**
- ✅ Reduces paid judge usage and latency.
- ✅ Provides exact `judge_skipped` and failure-bucket behavior.
- ❌ Trade-off: Requires an explicit stage orchestrator.

**Implementation notes**
- Respect `AVVS_FAIL_FAST_ON_DETERMINISTIC`.
- Do not classify provider/network failures as functional regressions.
- Flush artifacts before non-zero exit.

### Decision 3: Pinned dependencies and secrets
**Chosen:** Pin evaluation/core dependencies and source credentials only from environment variables or CI secrets.

**Reasoning**
- ✅ Prevents silent metric-score drift.
- ✅ Reproduces local and CI behavior.
- ❌ Trade-off: Upgrades require calibration fixtures and lockfile review.

### Decision 4: Artifact-first reporting
**Chosen:** Emit JSON, Markdown, HTML, and GitHub Step Summary output in CI.

**Reasoning**
- ✅ Machine-readable and human-reviewable evidence.
- ✅ Supports baseline and triage workflows.
- ❌ Trade-off: Formatter modules need a shared canonical result model.

## Types & Type Safety

Canonical types:
- `src/avvs/schemas.py`: `EvalRun`, `CaseResult`, `MetricScore`, `Scorecard`, `TriageCluster`
- `src/avvs/config.py`: `AVVSSettings`, `QualityThresholds`
- `.context/SRS/api-contracts.yaml`: HTTP request/response contracts

All stories must reuse these types, avoid ad hoc dictionaries, and update OpenAPI contracts for HTTP-facing changes.

## UI/UX Design Strategy

No graphical UI is required. User surfaces are CLI terminal output, GitHub Step Summary, Markdown/HTML/JSON reports, and optional PR comments.

Reporting must lead with status, list exact failed case IDs and metric deltas, separate infrastructure from functional/security failures, and redact secrets.

## Architecture & File Structure

```text
src/avvs/
├── config.py
├── schemas.py
├── cli.py
├── evaluators/
├── adapters/
├── reporting/
└── triage/
datasets/
artifacts/
tests/
.github/workflows/
```

Feature-specific logic stays in dedicated modules; shared orchestration, contracts, and formatters remain domain-neutral.

## Story Dependencies & Delivery Order
- AVVS-23: As a Senior Agentic SDET (Mateo Silva), I want to a fast PR Merge Gate workflow in GitHub Actions executing deterministic schema/IR checks plus a 30–50 case golden regression set in `< 5 minutes` with automatic Step Summary scorecards, so that every Pull Request receives fast, cost-controlled regression blocking and human-readable KPIs.
- AVVS-24: As a Senior Agentic SDET (Mateo Silva), I want to a scheduled Nightly / Pre-Release Sweep executing `pass^k` consistency runs, multi-turn simulations, OWASP red-team probes, and guardrail delta benchmarks under strict budget caps, so that deep stability and adversarial security risks are caught daily without slowing down every developer commit.
- AVVS-25: As a Director of Engineering (Elena Vance), I want to automated CI verification of exact `==` pinned evaluation dependencies, Gitleaks secret scanning tests, and synchronized `AGENTS.md` / `CLAUDE.md` project contracts, so that silent metric score drift and accidental API key or MCP credential leaks are structurally prevented.

## Shared Implementation Checklist
- [ ] Load and validate all configuration and datasets before external work.
- [ ] Implement stage ordering and canonical failure buckets.
- [ ] Add unit coverage for boundaries, malformed inputs, and edge cases.
- [ ] Add integration coverage for CLI and HTTP contracts.
- [ ] Add JSON/Markdown/HTML artifact assertions.
- [ ] Verify secret redaction and Gitleaks hygiene.
- [ ] Preserve PR/runtime and cost caps.
- [ ] Update child story plans and test traceability.

## Test Coverage Strategy
- Map every epic acceptance criterion to child stories.
- Keep 30–50-case PR datasets separate from heavy nightly suites.
- Mock external calls in unit and PR tests.
- Use seeded golden fixtures for reproducibility.
- Assert POSIX exit codes `0`/`1` and artifact presence on success and failure.

## NFRs & Risk Controls
- Reproducibility: pinned dependencies and versioned fixtures.
- Resilience: graceful optional-service/provider behavior.
- Security: no credentials in source, logs, spans, or artifacts.
- Performance: explicit task/job timeouts and tier budgets.
- Observability: run ID, git SHA, stage, latency, token/cost fields where available.

## Traceability
- Epic: `.context/PBI/epics/EPIC-AVVS-22-two-tier-ci-gates/epic.md`
- Feature test plan: `.context/PBI/epics/EPIC-AVVS-22-two-tier-ci-gates/feature-test-plan.md`
- SRS: `.context/SRS/functional-specs.md`
- Architecture: `.context/SRS/architecture-specs.md`
- API: `.context/SRS/api-contracts.yaml`
