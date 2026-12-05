"""The request's deadline, from the gateway's ``X-Request-Deadline`` header (resilience LLD §2).

A pure ASGI middleware reads the header and answers ``504`` itself when the budget is spent
(``core_api.budget.is_spent``), so a spent request never reaches the database. Otherwise it
publishes the deadline in a context variable, which the unit of work reads to shorten the
statement timeout; no route signature has to carry it.
"""

from typing import Final

from starlette.datastructures import Headers
from starlette.types import ASGIApp, Receive, Scope, Send

from core_api.budget import is_spent, request_deadline
from core_api.errors import DeadlineExceededError, respond
from kosha_resilience import Deadline

HEADER: Final = "X-Request-Deadline"

# Orchestrators probe with no budget in mind; a probe is never refused for one.
_PROBES: Final = frozenset({"/healthz", "/readyz"})


class DeadlineMiddleware:
    def __init__(self, app: ASGIApp) -> None:
        self._app = app

    async def __call__(self, scope: Scope, receive: Receive, send: Send) -> None:
        if scope["type"] != "http" or scope["path"] in _PROBES:
            await self._app(scope, receive, send)
            return
        deadline = Deadline.from_header(Headers(scope=scope).get(HEADER))
        if deadline is not None and is_spent(deadline):
            response = respond(DeadlineExceededError("the request deadline has passed"))
            await response(scope, receive, send)
            return
        token = request_deadline.set(deadline)
        try:
            await self._app(scope, receive, send)
        finally:
            request_deadline.reset(token)
