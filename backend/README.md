# InterviewCoach — backend

FastAPI API + ARQ worker. Layering: `api/` (routers) → `services/` → `repositories/`,
with external systems (storage, STT, LLM) behind interfaces in `providers/`.

```bash
uv sync                                   # install
uv run uvicorn app.main:app --reload      # API on :8000, docs at /api/v1/docs
uv run arq app.worker.settings.WorkerSettings
uv run pytest -m "not integration"        # unit tests (no infra needed)
uv run ruff check . && uv run mypy app tests
```
