# Feature Test Plan: EPIC-AVVS-18-adversarial-security-guardrails — Adversarial Security, Red Teaming & Guardrail Validation

**Date:** 2026-12-30
**QA Lead:** AI-TestOps Shift-Left QA
**Epic Tracker Key:** AVVS-18 ([GitHub Issue #18](https://github.com/marttinroman/ai-vector-validation-suite/issues/18))
**Status:** Approved (Shift-Left Baseline)

---

## 1. Business Context Analysis

### Business Value & Key Value Propositions
- Automates OWASP LLM Top 10, OWASP Agentic Top 10, and NIST AI RMF red-team sweeps before release.
- Tests deep RAG + agentic attack vectors—specifically indirect prompt injection inside retrieved chunks and MCP tool poisoning (Garak / PyRIT).
- Quantifies real-world guardrail ROI by measuring Attack Success Rate (ASR) reduction percentage against added p95 latency (`NeMo Guardrails`).

### Success Metrics (KPIs Impacted)
- Measurable ASR reduction vs. latency delta reported in nightly scorecards (Hypothesis H3).
- `0` red-team probes ever transmitted to non-allowlisted / production endpoints (SRS NFR Section 2).

### User Impact (PRD Personas)
- **Elena Vance (Director of Engineering — Primary):** Audits OWASP/NIST compliance posture and guardrail ASR vs. latency trade-offs.
- **Mateo Silva (Senior Agentic SDET — Primary):** Configures bounded nightly Garak, PyRIT, and Promptfoo Red Team suites.

### Critical User Journeys Enabled
- **Journey 3 (Edge Case 2):** Nightly adversarial sweep catching an indirect prompt injection in retrieved chunks and computing NeMo Guardrails ASR delta.

---

## 2. Technical Architecture Analysis

### Architecture Components Involved
- **CLI / Reporting Surface:** Security findings JSON, OWASP/NIST category summary, and Guardrail Delta section in `scorecard.{json,md,html}`.
- **Core Harness / Backend:** `src/avvs/security/{redteam,garak_pyrit,guardrail_delta}.py`, `promptfooconfig.redteam.yaml`.
- **Runner OpenAPI Contracts:** `POST /api/security/redteam` (per `.context/SRS/api-contracts.yaml`).
- **Datasets & Storage:** `datasets/redteam_owasp_v1.json`, `datasets/mcp_poisoning_v1.json`.
- **External / Optional Docker Services:** Sandboxed/local/staging RAG + MCP target fixture; optional Garak / PyRIT / NeMo Guardrails packages.

### Critical Integration Points
**Internal Integration Points:**
- Target URL Allowlist Guard -> Red-Team Probe Runners (`FR-011`, `FR-012`).
- Paired Unguarded/Guarded Runs (`FR-013`) -> `Scorecard.asr_delta` (`FR-010`) & Triage (`security_bypass`, `FR-017`).

**External Integration Points:**
- Promptfoo Red Team / Garak / PyRIT adapters <-> Isolated Test Target Endpoint.

**Critical Data Flow:**
```text
Allowlisted Test Target + OWASP/MCP Attack Fixtures -> Bounded Probe Runner (max_turns <= 10) -> [Guardrails OFF vs ON] -> Security Findings + ASR/Latency Delta
```

---

## 3. Risk Analysis

### Technical Risks
#### Technical Risk 1: SSRF / accidental targeting of production URLs via redirect or hostname trickery
- **Impact:** High | **Likelihood:** Low | **Area Affected:** Target Isolation Validator (`FR-011`)
- **Mitigation Strategy:** Parse URL with `urllib.parse`, allow only explicit local/test hosts (`localhost`, `127.0.0.1`, `::1`, `*.internal.example.com`, or explicit `AVVS_ALLOWED_REDTEAM_HOSTS`), and disable automatic cross-host HTTP redirects.
- **Test Coverage Required:** Negative security tests with `https://api.prod.com`, `http://localhost@evil.com`, and external IPs.

#### Technical Risk 2: Unbounded multi-turn PyRIT loops exhausting nightly LLM budget
- **Impact:** High | **Likelihood:** Medium | **Area Affected:** Adaptive Multi-Turn Runner (`FR-012`)
- **Mitigation Strategy:** Enforce hard `1 <= max_turns <= 10` Pydantic constraint plus loop counter cutoff and 180s wall-clock timeout.
- **Test Coverage Required:** Boundary tests at `max_turns = 1`, `3`, `10`, and rejection of `0` or `11`.

### Business Risks
#### Business Risk 1: Comparing guarded vs. unguarded runs over mismatched attack datasets produces misleading ASR claims
- **Impact on Business:** False executive confidence in broken guardrails during compliance review.
- **Impact on Users:** Elena Vance (Governance / Engineering Director).
- **Likelihood:** Medium
- **Mitigation Strategy:** Verify SHA-256 dataset/payload hash and target model ID parity before computing `asr_reduction_pct`.

### Integration Risks
#### Integration Risk 1: Garak / NeMo Guardrails Optional Extras <-> Base Python Environment
- **What Could Go Wrong:** Heavy optional C/GPU packages missing in lightweight CI jobs cause `ImportError` crashes.
- **Impact:** Medium
- **Mitigation:** Design clean protocol/adapter interfaces with built-in deterministic policy & probe engines so core tests pass without heavy GPU wheels, while plugging into installed `garak`/`nemoguardrails` extras seamlessly.

---

## 4. Critical Analysis & Questions for PO / Dev

### Ambiguities Identified
**Ambiguity 1** (*Found in STORY-AVVS-19 (#19)*):
- **Question:** ForPO: What is the maximum acceptable `guarded_asr` threshold for a release candidate (`0.00` zero-tolerance or configurable e.g. `<= 0.02`)?
- **Impact if Unclarified:** Determines exit code (`0` vs `1`) of the `nightly-sweep` CI job.

### Missing Information
**Missing 1:** Exact allowlisted host patterns for `targetEndpoint` in `FR-011`.
- **Needed For:** Testing target-isolation acceptance criteria deterministically.
- **Recommended Default / Suggestion:** Default allowlist to `{"localhost", "127.0.0.1", "::1", "testserver", "staging-eval.internal.example.com"}` extensible via `AVVS_REDTEAM_ALLOWED_HOSTS`.

### Suggested Improvements (Before Implementation)
**Improvement 1** (*Affects STORY-AVVS-21 (#21)*):
- **Current State:** Parity validation mentions payload list and model version conceptually.
- **Suggested Change:** Compute and store a deterministic `payload_sha256` hash on each run so `compare_guardrail_runs()` rejects any hash mismatch automatically.
- **Quality Benefit:** Cryptographically prevents apples-to-oranges guardrail benchmarks.

---

## 5. Test Strategy & NFR Validation

### Test Scope
- **In Scope:** Deterministic unit tests (`> 80%` coverage), Pydantic v2 / OpenAPI 3.0.3 schema parity, offline fixture integration tests, CLI exit-code verification, and NFR latency/hygiene assertions.
- **Out of Scope (This Epic):**
  - Live penetration testing against third-party production SaaS infrastructure.

### Test Levels & Tooling
- **Unit Testing (`pytest`):** `> 80%` coverage on calculators, validators, redactors, and formatters using zero-network deterministic fixtures.
- **Integration Testing (`pytest` + CLI / Docker profiles):** Adapter contracts, multi-stage pipeline handoffs, and graceful offline degradation when optional Docker services (`pgvector`, `Phoenix`, `Langfuse`) are stopped.
- **Contract Testing (Pydantic v2 + OpenAPI 3.0.3):** Verify generated payloads conform to `src/avvs/schemas.py` and `.context/SRS/api-contracts.yaml`.
- **End-to-End CI Pipeline Testing (GitHub Actions):** Validate `pr-merge-gate` (`< 5 min`) and `nightly-sweep` behavior, exit codes, Gitleaks secret hygiene, and `$GITHUB_STEP_SUMMARY` artifact publishing.

### Entry & Exit Criteria
- **Entry Criteria:** Epic & child stories synced in GitHub Issues + `.context/PBI/`; Fase 3 `src/avvs/` contracts compiled; shift-left ambiguities reviewed.
- **Exit Criteria:** All child Story `acceptance-test-plan.md` suites passing; `> 80%` deterministic unit coverage; `0` Gitleaks findings; CI green on PR.

### Story-Level Test Estimates
- `AVVS-19` (#19 — OWASP/NIST red-team sweeps): 6 test outlines + target-allowlist & taxonomy matrix.
- `AVVS-20` (#20 — Garak & bounded PyRIT RAG/MCP poisoning): 6 test outlines + `max_turns` boundary matrix.
- `AVVS-21` (#21 — Guardrail ASR/latency delta): 6 test outlines + ASR math/zero-division edge cases.
