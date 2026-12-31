# Fase 4 Execution Plan — Product Backlog (`plan-pbi-product-backlog.md`)

> **Role:** Senior Software Development Project Manager, Scrum Master & Product Owner (2026)  
> **Reference Prompts:** `.prompts/fase-4-specification/pbi-product-backlog.md`, `pbi-add-feature.md`, `README.md`  
> **Selected Tool:** **GitHub Projects v2 + GitHub Issues** (per `.prompts/fase-4-specification/fase-4-project-tool-eval.md`)  
> **Project Key:** `AVVS`  
> **Public Board:** `https://github.com/users/marttinroman/projects/3` (`PVT_kwHOBCjHJc4Bxr4g`)

---

## 1. Adaptation of `pbi-product-backlog.md` (Jira-First → GitHub-First)

To preserve 100% of the structural and context-engineering benefits of `pbi-product-backlog.md` while using GitHub Projects v2 + GitHub Issues:

| `pbi-product-backlog.md` Concept | AVVS GitHub-First Implementation |
| --- | --- |
| `PROJECT_KEY` (Paso 0) | `AVVS` (configured in `.agents/project.yaml` and used across all folder names) |
| Create Epic in Jira (MCP) → get `ISSUE_NUM` | `gh issue create --label "type:epic,mvp"` → returns real sequential GitHub Issue `#NUM` (referenced as `AVVS-{NUM}` / `#{NUM}`) |
| Create Story in Jira (MCP) → get `ISSUE_NUM` | `gh issue create --label "type:story,mvp"` referencing parent Epic `#{EPIC_NUM}` → returns real GitHub Issue `#NUM` |
| Jira Custom Fields (`customfield_10201` Gherkin AC, `10401` Scope, `10028` Story Points, `10202` Business Rules, `10500` Workflow) | Structured Markdown sections in every GitHub Issue body + local `story.md` (using the official non-UPEX fallback schema in `pbi-product-backlog.md`) |
| Epic ↔ Story Link | Parent Epic issue body updated with GitHub tasklist (`- [ ] #{STORY_NUM}`) + Story header linking `Epic: #{EPIC_NUM}` |
| Board Sync | Replace temporary `DraftIssue` epic cards in GitHub Project #3 with the 24 real GitHub Issues (6 Epics + 18 Stories), keeping merged PRs `#1`–`#4` in `Done` |
| Local Mirror Structure | `.context/PBI/epic-tree.md` + `.context/PBI/epics/EPIC-AVVS-{EPIC_NUM}-{slug}/epic.md` + `stories/STORY-AVVS-{STORY_NUM}-{slug}/story.md` |

---

## 2. Planned Backlog Scope (From `.context/PRD/mvp-scope.md` & `.context/SRS/functional-specs.md`)

**Total:** 6 Epics + 18 INVEST-validated User Stories (all `< 8` Story Points, mapped 1:1 to `FR-001`–`FR-018`).

| Planned Epic | Slug | Priority | Release Phase | Mapped Stories & FRs | Story Points |
| --- | --- | --- | --- | --- | --- |
| **Epic 1:** Core Offline LLM & RAG Evaluation Harness | `core-offline-eval-harness` | CRITICAL | Phase 1: Foundation | US 1.1 (`FR-001`, 5 SP), US 1.2 (`FR-002`, 3 SP), US 1.3 (`FR-003`, 3 SP), US 1.4 (`FR-004`, 5 SP) | **16 SP** |
| **Epic 2:** Vector, Embedding & Retrieval Validation | `vector-retrieval-validation` | CRITICAL | Phase 1: Foundation | US 2.1 (`FR-005`, 5 SP), US 2.2 (`FR-006`, 5 SP), US 2.3 (`FR-007`, 3 SP) | **13 SP** |
| **Epic 3:** Tracing, Trajectory Grading & Stakeholder Reporting | `tracing-trajectory-reporting` | HIGH | Phase 2: Core Observability | US 3.1 (`FR-008`, 3 SP), US 3.2 (`FR-009`, 5 SP), US 3.3 (`FR-010`, 3 SP) | **11 SP** |
| **Epic 4:** Adversarial Security, Red Teaming & Guardrail Validation | `adversarial-security-guardrails` | HIGH | Phase 3: Security & Safety | US 4.1 (`FR-011`, 5 SP), US 4.2 (`FR-012`, 5 SP), US 4.3 (`FR-013`, 3 SP) | **13 SP** |
| **Epic 5:** Two-Tier CI/CD Quality Gates & Repo Hygiene | `two-tier-cicd-hygiene` | CRITICAL | Phase 1: Foundation | US 5.1 (`FR-014`, 3 SP), US 5.2 (`FR-015`, 3 SP), US 5.3 (`FR-016`, 2 SP) | **8 SP** |
| **Epic 6:** Autonomous Failure Triage & MCP Integration | `autonomous-triage-mcp` | MEDIUM | Phase 3: Triage & Polish | US 6.1 (`FR-017`, 5 SP), US 6.2 (`FR-018`, 3 SP) | **8 SP** |

**Total MVP Effort:** **69 Story Points** across 18 stories (every story satisfies INVEST and `SP <= 5`).

---

## 3. Step-by-Step Execution Sequence

1. **Step 1 — Configure Project Metadata & GitHub Labels:**
   - Update `.agents/project.yaml` with `AVVS`, stack metadata, and `gh issue` tracker config.
   - Create standardized labels in `marttinroman/ai-vector-validation-suite` (`type:epic`, `type:story`, `mvp`, `priority:critical`, `priority:high`, `priority:medium`, `phase:1-foundation`, `phase:2-observability`, `phase:3-security-triage`).
2. **Step 2 — Incremental GitHub-First Issue Creation (6 Epics + 18 Stories):**
   - For each Epic (1 to 6):
     a. Create Epic Issue in GitHub → capture real `{EPIC_NUM}`.
     b. Create its child Story Issues in GitHub → capture real `{STORY_NUM}`s.
     c. Update Epic Issue body with linked checklist `- [ ] #{STORY_NUM}` for automatic sub-task progress tracking.
3. **Step 3 — Synchronize Public GitHub Project #3:**
   - Remove the 6 temporary `DraftIssue` placeholders so zero duplicate cards exist.
   - Add all 24 real Issues (6 Epics + 18 Stories) to Project #3 with `Status = Todo` (keeping merged PRs `#1`–`#4` as `Done`).
4. **Step 4 — Generate Local `.context/PBI/` Mirror:**
   - Write `.context/PBI/epic-tree.md` with all real `AVVS-{NUM}` (`#{NUM}`) keys, priorities, story points, and sprint/phase roadmap.
   - Write 6 `epic.md` files under `.context/PBI/epics/EPIC-AVVS-{EPIC_NUM}-{slug}/epic.md`.
   - Write 18 `story.md` files under `.../stories/STORY-AVVS-{STORY_NUM}-{slug}/story.md`, each containing >= 3 Gherkin scenarios (happy path + error + edge case), In/Out Scope, Business Rules, Workflow, Technical Notes, Dependencies, and DoD.
5. **Step 5 — Incremental Feature Protocol (`pbi-add-feature.md` Readiness):**
   - Any post-MVP feature added later follows `pbi-add-feature.md` complexity classification (Level 1: single Story Issue; Level 2: new Epic + Story Issues; Level 3: multi-epic split plan before creating issues) using `gh issue create` + Project #3 sync.
