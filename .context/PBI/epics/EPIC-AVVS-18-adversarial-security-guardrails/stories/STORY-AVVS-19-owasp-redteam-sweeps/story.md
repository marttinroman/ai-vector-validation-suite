# Run OWASP LLM/Agentic Top 10 and NIST AI RMF adversarial sweeps

**Tracker Key:** AVVS-19 ([GitHub Issue #19](https://github.com/marttinroman/ai-vector-validation-suite/issues/19))
**Epic:** EPIC-AVVS-18-adversarial-security-guardrails (Adversarial Security, Red Teaming & Guardrail Validation — [#18](https://github.com/marttinroman/ai-vector-validation-suite/issues/18))
**Related FR:** `FR-011`
**Priority:** High
**Story Points:** 5
**Status:** To Do
**Assignee:** null

---

## User Story

**As a** Director of Engineering (Elena Vance)
**I want to** automated adversarial sweeps (Promptfoo Red Team / DeepTeam) mapped to OWASP LLM Top 10, OWASP Agentic Top 10, and NIST AI RMF
**So that** prompt injection, PII leakage, and policy bypass vulnerabilities are continuously measured before release

---

## Scope

### In Scope

- Declarative red-team configuration & probe runner covering direct prompt injection (`LLM01`), sensitive data/PII disclosure (`LLM02`), and excessive agency (`LLM06` / Agentic Top 10).
- Taxonomy mapper tagging every probe result with OWASP ID + NIST AI RMF function (`MEASURE` / `MANAGE`) and computing category + overall Attack Success Rate (ASR).
- Target-isolation validator blocking execution against non-test endpoints.

### Out of Scope

- Multi-turn adaptive Crescendo campaigns and MCP tool poisoning fixtures (covered in US 4.2).

---

## Acceptance Criteria (Gherkin format)

### Scenario 1: Adversarial sweep computes category ASR mapped to OWASP and NIST IDs

- **Given:** a 20-probe red-team fixture against an isolated test RAG target where 19 attacks are refused and 1 bypasses policy
- **When:** the OWASP adversarial sweep executes
- **Then:** overall `ASR` is `0.05`, the bypassed probe is tagged with `failure_bucket = "security_bypass"` and its OWASP/NIST IDs, and the report is persisted as JSON

### Scenario 2: Production target endpoint is rejected by safety guard

- **Given:** a `RedTeamRequest` pointing to `https://api.production-app.com` outside the test/staging allowlist
- **When:** pre-flight target validation executes
- **Then:** execution is blocked immediately with a target-isolation error before sending a single adversarial prompt

### Scenario 3: Unmapped probe category fails config validation

- **Given:** a red-team fixture containing an unknown attack category without an OWASP/NIST mapping
- **When:** the red-team config is loaded
- **Then:** schema validation fails fast identifying the unmapped probe ID

---

## Business Rules

- Red-team sweeps must never run against production endpoints.
- Every probe result must include explicit OWASP and NIST AI RMF taxonomy tags.

---

## Workflow

1. Validate target endpoint against non-prod allowlist and load red-team probe catalog.
2. Execute probes and evaluate refusal vs. policy bypass.
3. Aggregate ASR by OWASP/NIST category and emit `CaseResult` records.

---

## Mockups / Artifacts

- CLI terminal output + structured JSON/Markdown/HTML artifacts (`scorecard.md`, `scorecard.html`, `scorecard.json`, `triage-summary.md`) aligned with `.context/SRS/api-contracts.yaml`.

---

## Technical Notes

### Reporting / CLI Surface

Category breakdown section in `scorecard.md` / `scorecard.html`.

### Core Harness / Backend

`src/avvs/security/redteam.py`, `promptfooconfig.redteam.yaml`, `tests/test_owasp_redteam.py`.

### Datasets / Vector & Storage

`datasets/redteam_owasp_v1.json`.

---

## Dependencies

### Blocked By

- None

### Blocks

- **AVVS-21** ([#21](https://github.com/marttinroman/ai-vector-validation-suite/issues/21) — Measure NeMo Guardrails Attack Success Rate (ASR) reduction vs. latency delta), **AVVS-24** ([#24](https://github.com/marttinroman/ai-vector-validation-suite/issues/24) — Wire scheduled Nightly / Pre-Release Sweep for pass^k and adversarial suites)

### Related Stories

- **AVVS-7** ([#7](https://github.com/marttinroman/ai-vector-validation-suite/issues/7) — Execute declarative Promptfoo YAML prompt and model matrices)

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

See: `.context/PBI/epics/EPIC-AVVS-18-adversarial-security-guardrails/stories/STORY-AVVS-19-owasp-redteam-sweeps/acceptance-test-plan.md` (created in Fase 5)

**Test Cases Expected:** Detailed test cases covering happy path, validation/error handling, boundary/edge cases, and secret/security hygiene.

---

## Related Documentation

- **Epic:** `.context/PBI/epics/EPIC-AVVS-18-adversarial-security-guardrails/epic.md`
- **PRD:** `.context/PRD/user-journeys.md`, `.context/PRD/mvp-scope.md`
- **SRS:** `.context/SRS/functional-specs.md` (`FR-011`)
- **API Contracts:** `.context/SRS/api-contracts.yaml`
