"""The screening endpoint."""

import hashlib
from collections.abc import Awaitable, Callable
from datetime import datetime
from typing import Annotated, Any, Final

import anyio
from fastapi import APIRouter, Request
from pydantic import AwareDatetime, BaseModel, ConfigDict, StringConstraints

from screening_sim.chaos import ChaosState
from screening_sim.errors import ErrorResponse, InvalidArgumentError, UnavailableError
from screening_sim.matching import Decision, Match, decide, find_matches, normalise

HANG_SECONDS: Final = 3600
_ERRORS: dict[int | str, dict[str, Any]] = {
    400: {"model": ErrorResponse, "description": "Invalid argument"},
    503: {
        "model": ErrorResponse,
        "description": "The vendor is unavailable (chaos); retry shortly",
    },
}


async def _hang(request: Request, sleep: Callable[[float], Awaitable[None]]) -> None:
    """Wait for an hour, or until the client gives up, whichever comes first.

    A hung request must not outlive its caller: under uvicorn the shutdown would wait for it.
    (On Lambda the function timeout is the bound, and it is billed until then.)
    """
    async with anyio.create_task_group() as tasks:

        async def sleeping() -> None:
            await sleep(HANG_SECONDS)
            tasks.cancel_scope.cancel()

        async def watching() -> None:
            while (await request.receive())["type"] != "http.disconnect":
                pass
            tasks.cancel_scope.cancel()

        tasks.start_soon(sleeping)
        tasks.start_soon(watching)


class ScreenRequest(BaseModel):
    model_config = ConfigDict(extra="forbid", strict=True)

    name: Annotated[str, StringConstraints(strip_whitespace=True, min_length=1, max_length=200)]


class ScreenResponse(BaseModel):
    vendor_ref: Annotated[str, StringConstraints(pattern=r"^VND-[0-9a-f]{10}$")]
    decision: Decision
    matches: list[Match]
    screened_at: AwareDatetime


def build_router(
    clock: Callable[[], datetime],
    chaos: ChaosState,
    sleep: Callable[[float], Awaitable[None]],
    random: Callable[[], float],
) -> APIRouter:
    router = APIRouter(prefix="/v1", tags=["screening"])

    @router.post(
        "/screen",
        summary="Screen a name against the sanctions and PEP lists",
        responses=_ERRORS,
    )
    async def screen(body: ScreenRequest, request: Request) -> ScreenResponse:
        normalised = normalise(body.name)
        if not normalised:
            raise InvalidArgumentError("name has no letters or digits")
        knobs = chaos.knobs
        if knobs.latency_ms:
            await sleep(knobs.latency_ms / 1000)
        if knobs.hang:
            await _hang(request, sleep)
        elif random() < knobs.error_rate:
            raise UnavailableError("the screening vendor is unavailable")
        matches = find_matches(body.name)
        digest = hashlib.sha256(normalised.encode()).hexdigest()[:10]
        return ScreenResponse(
            vendor_ref=f"VND-{digest}",
            decision=decide(matches),
            matches=matches,
            screened_at=clock(),
        )

    return router
