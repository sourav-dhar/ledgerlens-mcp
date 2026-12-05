"""Chaos knobs: switches that make the simulated vendor slow, flaky or silent.

They act on `POST /v1/screen` only, never on the probes or on the admin routes themselves.
"""

from fastapi import APIRouter
from pydantic import BaseModel, ConfigDict, Field


class ChaosKnobs(BaseModel):
    model_config = ConfigDict(extra="forbid", frozen=True)

    latency_ms: int = Field(default=0, ge=0)
    error_rate: float = Field(default=0.0, ge=0.0, le=1.0)
    hang: bool = False


class ChaosState:
    """The knobs as currently set. One per app; the admin routes write it, screening reads it."""

    def __init__(self) -> None:
        self.knobs = ChaosKnobs()


def build_admin_router(state: ChaosState) -> APIRouter:
    router = APIRouter(prefix="/admin", tags=["admin"])

    @router.get("/chaos", summary="The current chaos knobs")
    async def get_chaos() -> ChaosKnobs:
        return state.knobs

    @router.put(
        "/chaos",
        summary="Set the chaos knobs (unset knobs return to their defaults)",
        responses={400: {"description": "Invalid argument"}},
    )
    async def put_chaos(knobs: ChaosKnobs) -> ChaosKnobs:
        state.knobs = knobs
        return state.knobs

    @router.delete("/chaos", summary="Switch every chaos knob off")
    async def delete_chaos() -> ChaosKnobs:
        state.knobs = ChaosKnobs()
        return state.knobs

    return router
