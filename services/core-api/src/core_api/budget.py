"""What is left of a request's budget, framework-free (resilience LLD §2).

The gateway sends ``X-Request-Deadline`` less its own 150 ms hop margin; this service keeps
a further ``MARGIN_S`` for the response to travel home and refuses only when nothing is left
after it. That one definition serves both the middleware (before routing) and the unit of
work (before and after taking a connection), so the two can never disagree.
"""

from contextvars import ContextVar
from typing import Final

from kosha_resilience import Deadline

MARGIN_S: Final = 0.1

request_deadline: ContextVar[Deadline | None] = ContextVar("request_deadline", default=None)
"""The current request's deadline; ``None`` when it sent no usable one."""


def is_spent(deadline: Deadline) -> bool:
    """True when the margin alone would use up what remains: no work should start."""
    return deadline.remaining() <= MARGIN_S


def statement_timeout_ms(deadline: Deadline, *, cap_ms: int) -> int:
    """The database statement timeout the budget allows, in whole milliseconds.

    ``min(remaining - margin, cap)``, floored at 1 ms because a timeout of 0 means none.
    """
    return min(cap_ms, max(1, int((deadline.remaining() - MARGIN_S) * 1000)))
