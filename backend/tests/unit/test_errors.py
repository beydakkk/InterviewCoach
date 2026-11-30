from fastapi import FastAPI
from httpx import AsyncClient

from app.core.errors import QuotaExceededError


async def test_unknown_route_uses_error_envelope(client: AsyncClient) -> None:
    res = await client.get("/does-not-exist")
    assert res.status_code == 404
    assert res.json()["error"]["code"] == "NOT_FOUND"


async def test_app_error_is_translated(app: FastAPI, client: AsyncClient) -> None:
    @app.get("/boom")
    async def boom() -> None:
        raise QuotaExceededError("Daily limit reached", details={"limit": 3})

    res = await client.get("/boom")
    assert res.status_code == 429
    assert res.json() == {
        "error": {
            "code": "QUOTA_EXCEEDED",
            "message": "Daily limit reached",
            "details": {"limit": 3},
        }
    }


async def test_validation_error_envelope(app: FastAPI, client: AsyncClient) -> None:
    @app.get("/needs-int")
    async def needs_int(n: int) -> dict[str, int]:
        return {"n": n}

    res = await client.get("/needs-int", params={"n": "abc"})
    assert res.status_code == 422
    assert res.json()["error"]["code"] == "VALIDATION_ERROR"
