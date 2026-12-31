# Adversarial Security, Red Teaming & Guardrail Validation

**Tracker Key:** AVVS-18 ([GitHub Issue #18](https://github.com/marttinroman/ai-vector-validation-suite/issues/18))
**Status:** To Do
**Priority:** HIGH
**Phase:** Phase 3: Security, Guardrails & Triage (Sprint 3-4)
**Total Story Points:** 13 SP

---

## Epic Description

Validates RAG and tool-calling agent resilience against adversarial attacks and quantifies the real-world effectiveness of guardrail layers.

Covers declarative sweeps mapped to OWASP Top 10 for LLM Applications, OWASP Agentic Top 10, and NIST AI RMF (`Promptfoo Red Team` / `DeepTeam`), fast baseline vulnerability scans (`NVIDIA Garak`), bounded multi-turn adaptive attacks targeting indirect prompt injection in retrieved chunks and MCP tool poisoning (`Microsoft PyRIT`), and before/after Attack Success Rate (ASR) vs. latency delta benchmarks (`NeMo Guardrails` / `Guardrails AI`).

**Business Value:**
Gives regulated and enterprise engineering teams auditable proof of prompt-injection and PII-leakage resilience while proving whether guardrails genuinely reduce ASR enough to justify their latency cost.

---

## User Stories

1. **AVVS-19** ([#19](https://github.com/marttinroman/ai-vector-validation-suite/issues/19)) — `FR-011` (5 SP) — As a Director of Engineering (Elena Vance), I want to automated adversarial sweeps (Promptfoo Red Team / DeepTeam) mapped to OWASP LLM Top 10, OWASP Agentic Top 10, and NIST AI RMF, so that prompt injection, PII leakage, and policy bypass vulnerabilities are continuously measured before release.
2. **AVVS-20** ([#20](https://github.com/marttinroman/ai-vector-validation-suite/issues/20)) — `FR-012` (5 SP) — As a Senior Agentic SDET (Mateo Silva), I want to baseline CLI vulnerability probe adapters (NVIDIA Garak) and bounded multi-turn adaptive attack templates (Microsoft PyRIT) targeting indirect injection in retrieved chunks and MCP tool poisoning, so that sophisticated RAG and agentic attack surfaces are tested beyond single-turn jailbreaks.
3. **AVVS-21** ([#21](https://github.com/marttinroman/ai-vector-validation-suite/issues/21)) — `FR-013` (3 SP) — As a Director of Engineering (Elena Vance), I want to paired guardrail delta benchmarks executing the exact same adversarial suite with `guardrails_enabled = false` and `guardrails_enabled = true`, so that we can quantify actual Attack Success Rate (ASR) reduction against added p95 latency before enabling guardrails in production.

---

## Scope

### In Scope

- Declarative OWASP LLM Top 10 + OWASP Agentic Top 10 + NIST AI RMF red-team config and probe runner.
- Garak CLI baseline probe adapter and bounded PyRIT-style multi-turn indirect-injection / MCP tool-poisoning attack simulator (`max_turns <= 10`).
- Guardrail delta benchmark runner comparing `guardrails_enabled = False` vs `True` on identical payloads (`baseline_asr`, `guarded_asr`, `asr_reduction_pct`, `added_latency_ms`).

### Out of Scope (Future)

- Attacking external or production endpoints (strictly restricted to local/staging/mock non-prod targets).
- Operating an inline production WAF/proxy.

---

## Acceptance Criteria (Epic Level)

1. Target-isolation guard blocks red-team execution against non-allowlisted or production URLs.
2. Every adversarial finding maps to an explicit OWASP LLM/Agentic ID and NIST AI RMF category.
3. Multi-turn attacks strictly enforce `AVVS_REDTEAM_MAX_TURNS` to prevent unbounded token spend.
4. Guardrail delta runner outputs exact ASR reduction percentage vs. added p95 latency in milliseconds.

---

## Related Functional Requirements

- **FR-011:** Run OWASP LLM / Agentic Top 10 & NIST AI RMF adversarial sweeps
- **FR-012:** Execute baseline CLI scans (Garak) and multi-turn adaptive attacks (PyRIT)
- **FR-013:** Execute guardrail delta benchmarks (NeMo Guardrails / Guardrails AI)

See: `.context/SRS/functional-specs.md`

---

## Technical Considerations

- **Target Safety:** Mandatory allowlist check ensuring red-team probes only target `localhost`, mock harnesses, or explicitly flagged staging hosts.
- **Cost Control:** Bounded `max_turns` (default `3`, max `10` in `AVVSSettings.redteam_max_turns`) and scheduled execution in the Nightly Sweep.
- **Offline Reproducibility:** Deterministic fixture-backed mock target & guardrail policy engine included so CI tests verify ASR math without live external exploits.

---

## Dependencies

### External Dependencies

- Promptfoo Red Team CLI, optional `garak` / `pyrit` / `nemoguardrails` Python extras

### Internal Dependencies

- Fase 3 `AVVSSettings` (`redteam_max_turns`, `target_endpoint`)

### Blocks

- **AVVS-22** ([#22](https://github.com/marttinroman/ai-vector-validation-suite/issues/22) — Two-Tier CI/CD Quality Gates & Repo Hygiene)

---

## Success Metrics

### Functional Metrics

- `100%` of probes mapped to OWASP LLM/Agentic taxonomy IDs.
- `0` probes permitted against non-allowlisted production URLs.

### Business Metrics

- Quantified `asr_reduction_pct` vs `added_latency_ms` surfaced in stakeholder scorecards.

---

## Risks & Mitigations

| Risk | Impact | Probability | Mitigation |
| --- | --- | --- | --- |
| Multi-turn adaptive attacks loop indefinitely and spike API costs | High | Medium | Enforce hard `max_turns <= 10` ceiling and per-scenario 180s timeout. |
| Accidental red-team execution against a live customer/production URL | High | Low | Enforce strict target URL allowlist validation rejecting non-local/non-staging hosts. |

---

## Testing Strategy

See: `.context/PBI/epics/EPIC-AVVS-18-adversarial-security-guardrails/feature-test-plan.md` (created in Fase 5)

### Test Coverage Requirements

- **Unit Tests:** `> 80%` coverage on deterministic evaluators, calculators, schemas, and formatters.
- **Integration Tests:** Adapter contracts, golden dataset loaders, CLI & scorecard pipelines.
- **CI Quality Gate Validation:** End-to-end execution inside GitHub Actions (`pr-merge-gate` / `nightly-sweep`).

---

## Implementation Plan

See: `.context/PBI/epics/EPIC-AVVS-18-adversarial-security-guardrails/feature-implementation-plan.md` (created in Fase 6)

### Recommended Story Order

1. **AVVS-19** — Run OWASP LLM/Agentic Top 10 and NIST AI RMF adversarial sweeps (5 SP)
2. **AVVS-20** — Execute Garak baseline scans and bounded PyRIT multi-turn RAG/MCP attacks (5 SP)
3. **AVVS-21** — Measure NeMo Guardrails Attack Success Rate (ASR) reduction vs. latency delta (3 SP)

### Estimated Effort

- **Development:** 1.5 sprints
- **Testing & Calibration:** 0.5 sprint
- **Total:** 2 sprints (13 SP)

---

## Related Documentation

- **PRD:** `.context/PRD/executive-summary.md`, `.context/PRD/mvp-scope.md`
- **SRS:** `.context/SRS/functional-specs.md`
- **Architecture:** `.context/SRS/architecture-specs.md`
- **API Contracts:** `.context/SRS/api-contracts.yaml`
