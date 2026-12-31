# Infrastructure Setup — AI Vector Validation Suite (Fase 3)

> **Plan Reference:** [.prompts/fase-3-infrastructure/fase-3-plan.md](../.prompts/fase-3-infrastructure/fase-3-plan.md)  
> **Architecture Reference:** [.context/SRS/architecture-specs.md](SRS/architecture-specs.md)

---

## 1. Local Self-Hosted Services (`docker-compose.yml`)

All services are profile-gated and optional (`$0/mo` fixed cost):

| Profile | Service | Ports | Purpose |
| --- | --- | --- | --- |
| `vector` | `pgvector/pgvector:pg16` | `5432` | Local PostgreSQL + `pgvector` retrieval benchmarks |
| `phoenix` | `arizephoenix/phoenix:latest` | `6006` (UI), `4317` (OTLP) | Embedding clustering, drift detection & OTel traces |
| `langfuse` | `langfuse/langfuse:2` + `postgres:16-alpine` | `3000` (UI) | Nested trace inspection, prompt versions & cost telemetry |

```bash
# Start only what you need
docker compose --profile vector up -d
docker compose --profile phoenix up -d
docker compose --profile langfuse up -d
```

---

## 2. Environment Variables (`AVVS_*`)

Loaded via Pydantic v2 `AVVSSettings` in [src/avvs/config.py](../src/avvs/config.py):

| Variable | Default | Description |
| --- | --- | --- |
| `AVVS_ENVIRONMENT` | `local` | Execution environment (`local` \| `ci` \| `staging`) |
| `AVVS_VECTOR_ADAPTER` | `pgvector` | Active adapter (`pgvector` \| `qmd` \| `qdrant` \| `chroma` \| `milvus` \| `pinecone`) |
| `AVVS_TARGET_ENDPOINT` | `http://localhost:8000` | Target RAG/agent endpoint under evaluation |
| `AVVS_OTEL_EXPORTER_ENDPOINT` | `None` | Optional OTLP exporter URL (Langfuse / Phoenix) |
| `AVVS_LANGFUSE_HOST` | `None` | Optional self-hosted Langfuse URL |
| `AVVS_PHOENIX_ENDPOINT` | `None` | Optional self-hosted Arize Phoenix URL |
| `AVVS_FAIL_FAST_ON_DETERMINISTIC` | `true` | Skip LLM judge calls when deterministic gates fail |
| `AVVS_TASK_TIMEOUT_SECONDS` | `30` | Per-task LLM/tool call timeout bound |
| `AVVS_REDTEAM_MAX_TURNS` | `3` | Bounded turn limit for multi-turn adaptive attacks |

> **Security:** Never commit real API keys or MCP credentials. `.gitleaks.toml` and the `secret-scan` CI job enforce zero leaked secrets.

---

## 3. Two-Tier CI/CD Pipeline (`.github/workflows/eval.yml`)

- **`secret-scan`**: Runs **Gitleaks** on full git history before any evaluation job starts.
- **`pr-merge-gate`**: Fast PR gate (`timeout-minutes: 10`) installing pinned `requirements.txt`, compiling `src/`, verifying Pydantic config imports, and running `pytest -m "deterministic or pr_gate"`.
- **`nightly-sweep`**: Scheduled cron (`0 3 * * *`) or manual dispatch (`timeout-minutes: 30`) for `pytest -m "nightly"` (`pass^k`, multi-turn, and red-team suites).

---

## 4. Dual-Runner Configuration

- **Python (`pyproject.toml` + `requirements.txt`):** Pinned core dependencies (`pydantic`, `pydantic-settings`, `PyYAML`, `pytest`, `pytest-cov`, `ruff`) plus optional extras (`eval`, `observability`, `security`, `dev`).
- **TypeScript / YAML (`promptfooconfig.yaml`):** Base declarative runner skeleton ready to extend during Fase 7 implementation.
