# Fase 5 Execution Plan — Acceptance Test Plans (`plan-acceptance-test-plan.md`)

> **Role:** Senior QA Engineer — Shift-Left Testing, Test Case Design & Critical Analysis  
> **Reference Prompt:** `.prompts/fase-5-shift-left-testing/acceptance-test-plan.md` & `README.md`  
> **Selected PM Tool:** **GitHub Projects v2 + GitHub Issues** (`gh issue`, per `.prompts/fase-4-specification/fase-4-project-tool-eval.md`)  
> **Parent Context:** Informed by `.prompts/fase-5-shift-left-testing/plan-feature-test-plan.md` and each parent Epic's `feature-test-plan.md`.

---

## 1. Phase 0 Triage Matrix Across All 18 Stories

Every story executes **Phase 0 Triage** (Veto check → Risk Score → Data Feasibility) before test design:

| Story Key | GitHub `#` | FR | Veto / Risk Evaluation | Triage Decision |
| --- | --- | --- | --- | --- |
| **AVVS-6** | `#6` | `FR-001` | **REQUIRE Veto** (Calculations/formulas: cosine similarity, RAGAS grounding scores + External LLM judge integration) | **Full Testing + Extended Edge Cases** |
| **AVVS-7** | `#7` | `FR-002` | **REQUIRE Veto** (External provider matrix integrations + diff calculations) | **Full Testing** |
| **AVVS-8** | `#8` | `FR-003` | **REQUIRE Veto** (Data integrity & cost-gate short-circuit logic) | **Full Testing + Extended Edge Cases** |
| **AVVS-9** | `#9` | `FR-004` | **REQUIRE Veto** (Statistical calculations: human agreement rate, `pass@k`, `pass^k`) | **Full Testing + Extended Edge Cases** |
| **AVVS-11** | `#11` | `FR-005` | **REQUIRE Veto** (Calculations/formulas: `Recall@K`, `Precision@K`, `MRR`, `NDCG@K`) | **Full Testing + Extended Edge Cases** |
| **AVVS-12** | `#12` | `FR-006` | **REQUIRE Veto** (Calculations: RRF `k=60` fusion + Vector DB external integration) | **Full Testing + Extended Edge Cases** |
| **AVVS-13** | `#13` | `FR-007` | **REQUIRE Veto** (Drift distribution calculations + Arize Phoenix integration) | **Full Testing** |
| **AVVS-15** | `#15` | `FR-008` | **REQUIRE Veto** (Security/Auth token redaction in OTel spans + OTLP integration) | **Full Testing + Extended Edge Cases** |
| **AVVS-16** | `#16` | `FR-009` | **REQUIRE Veto** (Calculations: Tool-Call F1, loop detection, schema integrity) | **Full Testing + Extended Edge Cases** |
| **AVVS-17** | `#17` | `FR-010` | **REQUIRE Veto** (KPI aggregation formulas: p95 latency, pass/hallucination rates, WCAG HTML report) | **Full Testing + Extended Edge Cases** |
| **AVVS-19** | `#19` | `FR-011` | **REQUIRE Veto** (Security/Auth & target-isolation guard + ASR calculation) | **Full Testing + Extended Edge Cases** |
| **AVVS-20** | `#20` | `FR-012` | **REQUIRE Veto** (Security probes: MCP tool poisoning, indirect injection, turn-bound cost guard) | **Full Testing + Extended Edge Cases** |
| **AVVS-21** | `#21` | `FR-013` | **REQUIRE Veto** (Calculations: paired ASR reduction % vs. latency delta + parity check) | **Full Testing + Extended Edge Cases** |
| **AVVS-23** | `#23` | `FR-014` | **Risk Score = 9 (HIGH)** (Core product feature: CI PR gate orchestration, fail-fast cost guard, Step Summary output) | **Full Testing + Extended Edge Cases** |
| **AVVS-24** | `#24` | `FR-015` | **REQUIRE Veto** (Cost/budget cap enforcement stopping runaway LLM spend in nightly sweeps) | **Full Testing** |
| **AVVS-25** | `#25` | `FR-016` | **REQUIRE Veto** (Security credential-leak prevention via Gitleaks + dependency pin drift guard) | **Full Testing** |
| **AVVS-27** | `#27` | `FR-017` | **REQUIRE Veto** (Data integrity & delta clustering across canonical `FailureBucket`s) | **Full Testing + Extended Edge Cases** |
| **AVVS-28** | `#28` | `FR-018` | **Risk Score = 7 (MEDIUM)** (User-visible PR/Step Summary Markdown rendering + external `gh` fallback) | **Full Testing** |

---

## 2. Structure Enforced in Every `acceptance-test-plan.md`

1. **Phase 0: Triage & Data Feasibility Check** (Veto/Risk Score justification + AC Precondition Data Feasibility table using Discover / Modify / Generate synthetic golden fixtures).
2. **Step 1: Critical Analysis** (Affected Personas, Business Value/KPIs, Journey mapping, Technical Components, Complexity Analysis, and **Inherited Epic Context** from the parent `feature-test-plan.md`).
3. **Step 2: Story Quality Analysis** (Ambiguities identified, Missing Information/Gaps, **Uncovered Edge Cases**, and Testability Validation).
4. **Step 3: Refined Acceptance Criteria** (Concrete Gherkin scenarios with exact JSON payloads, threshold numbers, exit codes, plus newly discovered edge-case scenario flagged for PO/Dev confirmation).
5. **Step 4: Test Design**
   - Test Coverage Breakdown (Positive, Negative, Boundary, Integration/Security).
   - **Parametrization Matrix** (`@pytest.mark.parametrize` / Promptfoo data tables reducing test duplication).
   - **Test Outlines** strictly following the **`Should <BEHAVIOR> <CONDITION>`** naming standard, complete with Preconditions, Steps, Expected Result (CLI/Artifact/Schema/State), JSON Test Data, and Post-conditions.
6. **Step 5: QA Feedback Report** (Actionable pre-implementation recommendations for PO & Dev).

---

## 3. Git & GitHub Synchronization Protocol

- **Working Branch:** Consolidated Fase 5 Shift-Left review branch `test/fase-5-shift-left-testing` branched from `origin/main` (strictly documentation/test-plan artifacts — zero production code mutations), opened as a single reviewable PR against `main` (not auto-approved) and tracked in **GitHub Project #3**.
- **GitHub Issue Sync:** Every Story Issue (`#6`–`#9`, `#11`–`#13`, `#15`–`#17`, `#19`–`#21`, `#23`–`#25`, `#27`–`#28`) receives label `shift-left-reviewed` and a structured Acceptance Test Plan comment mirroring its local `acceptance-test-plan.md`.
