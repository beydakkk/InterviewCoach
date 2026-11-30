"""Runs against real Postgres + Redis (CI service containers / docker compose)."""

import pytest
from asgi_lifespan import LifespanManager
from httpx import ASGITransport, AsyncClient

from app.core.config import Environment, Settings
from app.main import create_app

pytestmark = pytest.mark.integration


async def test_readyz_against_real_services() -> None:
    app = create_app(Settings(environment=Environment.TEST))
    async with LifespanManager(app):
        transport = ASGITransport(app=app)
        async with AsyncClient(transport=transport, base_url="http://test") as client:
            res = await client.get("/readyz")
    assert res.status_code == 200, res.text
    assert res.json()["status"] == "ready"
