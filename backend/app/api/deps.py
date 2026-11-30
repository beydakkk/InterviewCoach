"""FastAPI dependencies. Every external resource is reached through a dependency so
tests can swap it out with `app.dependency_overrides`."""

from collections.abc import AsyncIterator, Awaitable, Callable
from typing import Annotated

from fastapi import Depends, Request
from redis.asyncio import Redis
from sqlalchemy import text
from sqlalchemy.ext.asyncio import AsyncSession

from app.core.config import Settings
from app.db.session import session_scope


def get_app_settings(request: Request) -> Settings:
    """Settings the app was built with (lets tests inject their own via create_app)."""
    settings: Settings = request.app.state.settings
    return settings


SettingsDep = Annotated[Settings, Depends(get_app_settings)]

ReadinessCheck = Callable[[], Awaitable[None]]


async def get_db(request: Request) -> AsyncIterator[AsyncSession]:
    async for session in session_scope(request.app.state.session_factory):
        yield session


def get_redis(request: Request) -> Redis:
    redis: Redis = request.app.state.redis
    return redis


DbDep = Annotated[AsyncSession, Depends(get_db)]
RedisDep = Annotated[Redis, Depends(get_redis)]


def get_readiness_checks(request: Request) -> dict[str, ReadinessCheck]:
    """Named checks run by /readyz. Each raises on failure."""

    async def check_db() -> None:
        async with request.app.state.session_factory() as session:
            await session.execute(text("SELECT 1"))

    async def check_redis() -> None:
        await request.app.state.redis.ping()

    return {"database": check_db, "redis": check_redis}
