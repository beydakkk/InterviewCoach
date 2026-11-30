"""ARQ worker entrypoint: `arq app.worker.settings.WorkerSettings`.

M1 ships a heartbeat task so the worker container is real and observable; the
`evaluate_attempt` pipeline and the audio-expiry cron land in M4/M5.
"""

from typing import Any, ClassVar

import structlog
from arq.connections import RedisSettings

from app.core.config import get_settings
from app.core.logging import configure_logging

log = structlog.get_logger()


async def ping(ctx: dict[str, Any]) -> str:
    log.info("worker.ping", job_try=ctx.get("job_try"))
    return "pong"


async def startup(_: dict[str, Any]) -> None:
    settings = get_settings()
    configure_logging(settings.log_level, json=settings.is_production)
    log.info("worker.startup", environment=settings.environment.value)


class WorkerSettings:
    functions: ClassVar[list[Any]] = [ping]
    on_startup = startup
    redis_settings = RedisSettings.from_dsn(str(get_settings().redis_url))
    max_jobs = 2  # STT is CPU-heavy; keep concurrency low per worker
    job_timeout = 300
