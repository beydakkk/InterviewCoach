"""Liveness (`/healthz`) and readiness (`/readyz`) probes used by Docker and Fly.io."""

import asyncio
from typing import Annotated, Literal

from fastapi import APIRouter, Depends, Response, status
from pydantic import BaseModel

from app.api.deps import ReadinessCheck, SettingsDep, get_readiness_checks

router = APIRouter(tags=["ops"])

CHECK_TIMEOUT_S = 2.0


class HealthResponse(BaseModel):
    status: Literal["ok"] = "ok"
    service: str
    environment: str


class ReadinessResponse(BaseModel):
    status: Literal["ready", "degraded"]
    checks: dict[str, Literal["ok", "fail"]]


@router.get("/healthz", response_model=HealthResponse)
async def healthz(settings: SettingsDep) -> HealthResponse:
    return HealthResponse(service=settings.app_name, environment=settings.environment.value)


@router.get("/readyz", response_model=ReadinessResponse)
async def readyz(
    response: Response,
    checks: Annotated[dict[str, ReadinessCheck], Depends(get_readiness_checks)],
) -> ReadinessResponse:
    async def run(check: ReadinessCheck) -> Literal["ok", "fail"]:
        try:
            await asyncio.wait_for(check(), timeout=CHECK_TIMEOUT_S)
        except Exception:
            return "fail"
        return "ok"

    names = list(checks)
    outcomes = await asyncio.gather(*(run(checks[n]) for n in names))
    results = dict(zip(names, outcomes, strict=True))
    ready = all(v == "ok" for v in results.values())
    if not ready:
        response.status_code = status.HTTP_503_SERVICE_UNAVAILABLE
    return ReadinessResponse(status="ready" if ready else "degraded", checks=results)
