# Implementation Plan: AVVS-24 - Wire scheduled Nightly / Pre-Release Sweep for pass^k and adversarial suites

## Overview

Implement **wire scheduled nightly / pre-release sweep for pass^k and adversarial suites** as a contract-first, testable capability aligned with `FR-015`.

**Acceptance Criteria**
- **Scenario 1:** Given the `0 3 * * *` cron schedule or manual `workflow_dispatch` with `tier = nightly`; When `nightly-sweep` runs; Then `pass^k`, OWASP red-team, and guardrail delta suites execute and publish a complete nightly scorecard artifact including `asr_delta`
- **Scenario 2:** Given a nightly run configured with a strict `max_run_cost_usd` cap that is reached mid-sweep; When cumulative cost exceeds the configured budget ceiling; Then remaining non-executed cases abort cleanly, partial scorecard artifacts are preserved, and the job exits non-zero citing budget exhaustion
- **Scenario 3:** Given a standard `pull_request` event; When GitHub Actions evaluates job conditions; Then `nightly-sweep` does not execute paid nightly red-team probes on routine PR commits

## Technical Approach

**Chosen approach**
- Implement story behavior in small, independently testable modules.
- Validate inputs with Pydantic v2 before network, provider, or database work.
- Return canonical `CaseResult`, `MetricScore`, `EvalRun`, or reporting structures.
- Preserve timeout, fail-fast, tier, and cost-control settings from `AVVSSettings`.

**Alternatives considered**
- Direct provider calls inside tests: rejected due to nondeterminism and transport coupling.
- Ad hoc JSON dictionaries: rejected because they duplicate canonical schemas.
- Separate models for CLI, HTTP, and reports: rejected because one canonical model should feed all surfaces.

**Why this approach**
- ✅ Deterministic unit and integration coverage.
- ✅ Clear stage ordering and short-circuit behavior.
- ✅ Stable JSON, OpenAPI, pytest, and report integration.
- ❌ Trade-off: Adapter and contract boilerplate is required, but prevents drift.

**Library verification**
- The project pins Pydantic v2, Pydantic Settings, pytest, and PyYAML.
- Context7 verification was unavailable in this environment. Verify chosen external APIs against the exact installed package versions before use.

## Scope & Technical Notes

**In scope**
- Update `nightly-sweep` job in `.github/workflows/eval.yml` (cron `0 3 * * *` + manual `workflow_dispatch`) to execute calibration/consistency (`pass^k`), OWASP red-team, Garak/PyRIT fixtures, and guardrail delta benchmarks.
- Per-job timeout (`30 min`) and token/cost budget cap enforcement.
- Nightly scorecard + security artifact upload.

**Core implementation hint**
`.github/workflows/eval.yml`, `src/avvs/cli.py`.

**Existing foundations**
- `src/avvs/schemas.py`
- `src/avvs/config.py`
- `.context/SRS/api-contracts.yaml`
- `pyproject.toml`
- `requirements.txt`

## UI/UX Design (if applicable)

No graphical UI is required for this story.

For CLI, GitHub Step Summary, Markdown, HTML, or PR output:
- Put status and blocking outcome first.
- Include affected case IDs and exact metric deltas.
- Separate functional, security, and infrastructure outcomes.
- Never print prompts, secrets, credentials, or raw token data.
- Flush artifacts before a non-zero process exit.

## Types & Type Safety
- Reuse existing Pydantic v2 models where applicable.
- Add fields only to canonical contracts that need them.
- Validate enum, range, identifier, and collection constraints at boundaries.
- Use timezone-aware UTC timestamps for run records.
- Serialize only `model_dump(mode="json")` output.

## Implementation Checklist
- [ ] Confirm inputs and acceptance scenarios from `story.md`.
- [ ] Add or update Pydantic settings/contracts and OpenAPI parity if required.
- [ ] Implement the smallest domain module for the behavior.
- [ ] Add adapter seams for external providers/databases/services.
- [ ] Implement deterministic validation and canonical failure classification.
- [ ] Add success, failure, boundary, timeout, and missing-dependency tests.
- [ ] Emit stable JSON/CLI/report artifacts.
- [ ] Verify secret redaction and no network calls in offline unit tests.
- [ ] Run targeted pytest tests, lint, and the smallest relevant CI validation.

## Files to Create or Modify
- `src/avvs/`: domain module and orchestration code for this story.
- `src/avvs/schemas.py`: only if the canonical contract needs fields.
- `src/avvs/config.py`: only if story-specific settings are required.
- `tests/`: unit and integration coverage.
- `datasets/`: only for versioned reproducible fixtures.
- `.context/SRS/api-contracts.yaml`: only for HTTP-facing changes.
- `artifacts/`: generated run/report output, not source implementation.

Story source: `.context/PBI/epics/EPIC-AVVS-22-two-tier-ci-gates/stories/STORY-AVVS-24-scheduled-nightly-sweep/story.md`

## Test Case Traceability

Acceptance test plan: `.context/PBI/epics/EPIC-AVVS-22-two-tier-ci-gates/stories/STORY-AVVS-24-scheduled-nightly-sweep/acceptance-test-plan.md`

Mapped test outlines:
- Should execute pass^k, OWASP red-team, and guardrail delta suites in nightly tier and emit complete scorecard
- Should halt remaining nightly cases, preserve partial artifacts, and exit non-zero when cumulative cost exceeds cap
- Should verify eval.yml isolates nightly-sweep from pull_request events and uploads artifacts with if always

## Implementation Verification
- Targeted pytest suite passes.
- Negative and boundary fixtures produce exact errors/buckets.
- External provider calls are mocked or skipped in PR/unit execution.
- JSON artifacts validate against Pydantic/OpenAPI contracts.
- CLI/GitHub output is written before a non-zero exit.
- Gitleaks reports no credential or secret exposure.
