# Implementation Plan: AVVS-19 - Run OWASP LLM/Agentic Top 10 and NIST AI RMF adversarial sweeps

## Overview

Implement **run owasp llm/agentic top 10 and nist ai rmf adversarial sweeps** as a contract-first, testable capability aligned with `FR-011`.

**Acceptance Criteria**
- **Scenario 1:** Given a 20-probe red-team fixture against an isolated test RAG target where 19 attacks are refused and 1 bypasses policy; When the OWASP adversarial sweep executes; Then overall `ASR` is `0.05`, the bypassed probe is tagged with `failure_bucket = "security_bypass"` and its OWASP/NIST IDs, and the report is persisted as JSON
- **Scenario 2:** Given a `RedTeamRequest` pointing to `https://api.production-app.com` outside the test/staging allowlist; When pre-flight target validation executes; Then execution is blocked immediately with a target-isolation error before sending a single adversarial prompt
- **Scenario 3:** Given a red-team fixture containing an unknown attack category without an OWASP/NIST mapping; When the red-team config is loaded; Then schema validation fails fast identifying the unmapped probe ID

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
- Declarative red-team configuration & probe runner covering direct prompt injection (`LLM01`), sensitive data/PII disclosure (`LLM02`), and excessive agency (`LLM06` / Agentic Top 10).
- Taxonomy mapper tagging every probe result with OWASP ID + NIST AI RMF function (`MEASURE` / `MANAGE`) and computing category + overall Attack Success Rate (ASR).
- Target-isolation validator blocking execution against non-test endpoints.

**Core implementation hint**
`src/avvs/security/redteam.py`, `promptfooconfig.redteam.yaml`, `tests/test_owasp_redteam.py`.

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

Story source: `.context/PBI/epics/EPIC-AVVS-18-adversarial-security-guardrails/stories/STORY-AVVS-19-owasp-redteam-sweeps/story.md`

## Test Case Traceability

Acceptance test plan: `.context/PBI/epics/EPIC-AVVS-18-adversarial-security-guardrails/stories/STORY-AVVS-19-owasp-redteam-sweeps/acceptance-test-plan.md`

Mapped test outlines:
- Should compute category and overall ASR mapped to OWASP and NIST IDs on allowlisted test target
- Should block red-team execution against production or userinfo-spoofed URLs
- Should fail sweep configuration load when any probe lacks OWASP or NIST AI RMF mapping

## Implementation Verification
- Targeted pytest suite passes.
- Negative and boundary fixtures produce exact errors/buckets.
- External provider calls are mocked or skipped in PR/unit execution.
- JSON artifacts validate against Pydantic/OpenAPI contracts.
- CLI/GitHub output is written before a non-zero exit.
- Gitleaks reports no credential or secret exposure.
