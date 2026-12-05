"""The request's deadline, from the gateway's ``X-Request-Deadline`` header (resilience LLD §2).

A pure ASGI middleware reads the header and answers ``504`` itself when too little of the
budget is left to do any work, so a spent request never reaches the database. Otherwise it
publishes the deadline in a context variable, which the unit of work reads to shorten the
statement timeout; no route signature has to carry it.
"""

from contextvars import ContextVar
from typing import Final

from starlette.datastructures import Headers
from starlette.types import ASGIApp, Receive, Scope, Send

from core_api.errors import DeadlineExceededError, respond
from kosha_resilience import Deadline

HEADER: Final = "X-Request-Deadline"

# Time kept back for the response to travel home, and the least worth starting work for.
MARGIN_S: Final = 0.1
MIN_BUDGET_S: Final = 0.1

# Orchestrators probe with no budget in mind; a probe is never refused for one.
_PROBES: Final = frozenset({"/healthz", "/readyz"})

request_deadline: ContextVar[Deadline | None] = ContextVar("request_deadline", default=None)


class DeadlineMiddleware:
    def __init__(self, app: ASGIApp) -> None:
        self._app = app

    async def __call__(self, scope: Scope, receive: Receive, send: Send) -> None:
        if scope["type"] != "http" or scope["path"] in _PROBES:
            await self._app(scope, receive, send)
            return
        deadline = Deadline.from_header(Headers(scope=scope).get(HEADER))
        if deadline is not None and deadline.remaining() - MARGIN_S < MIN_BUDGET_S:
            response = respond(DeadlineExceededError("the request deadline has passed"))
            await response(scope, receive, send)
            return
        token = request_deadline.set(deadline)
        try:
            await self._app(scope, receive, send)
        finally:
            request_deadline.reset(token)
