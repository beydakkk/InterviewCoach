from fastapi import FastAPI
from httpx import AsyncClient

from app.api.deps import ReadinessCheck, get_readiness_checks


async def _ok() -> None:
    return None


async def _boom() -> None:
    raise ConnectionError("down")


def _override(app: FastAPI, checks: dict[str, ReadinessCheck]) -> None:
    app.dependency_overrides[get_readiness_checks] = lambda: checks


async def test_healthz_reports_service(client: AsyncClient) -> None:
    res = await client.get("/healthz")
    assert res.status_code == 200
    assert res.json() == {"status": "ok", "service": "InterviewCoach API", "environment": "test"}


async def test_readyz_all_checks_pass(app: FastAPI, client: AsyncClient) -> None:
    _override(app, {"database": _ok, "redis": _ok})
    res = await client.get("/readyz")
    assert res.status_code == 200
    assert res.json() == {"status": "ready", "checks": {"database": "ok", "redis": "ok"}}


async def test_readyz_degraded_when_a_dependency_fails(app: FastAPI, client: AsyncClient) -> None:
    _override(app, {"database": _ok, "redis": _boom})
    res = await client.get("/readyz")
    assert res.status_code == 503
    assert res.json()["checks"] == {"database": "ok", "redis": "fail"}
