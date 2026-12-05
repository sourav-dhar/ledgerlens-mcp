"""The request budget as an absolute instant (resilience LLD §2)."""

import time
from collections.abc import Callable
from dataclasses import dataclass
from typing import Self

from kosha_resilience.errors import DeadlineExceeded

# Epoch milliseconds have 13 digits until the year 2286; a longer value is not a timestamp.
_MAX_HEADER_DIGITS = 16


@dataclass(frozen=True, slots=True)
class Deadline:
    """An absolute point in time (epoch seconds) by which the whole request must be answered."""

    at: float
    clock: Callable[[], float] = time.time

    @classmethod
    def after(cls, budget_s: float, *, clock: Callable[[], float] = time.time) -> Self:
        return cls(at=clock() + budget_s, clock=clock)

    @classmethod
    def from_header(
        cls, value: str | None, *, clock: Callable[[], float] = time.time
    ) -> Self | None:
        """The deadline an ``X-Request-Deadline`` value names, or ``None`` when it is unusable.

        The header arrives from the network: anything but a plain count of epoch milliseconds
        is ignored rather than allowed to fail the request.
        """
        if value is None or not (value.isascii() and value.isdecimal()):
            return None
        if len(value) > _MAX_HEADER_DIGITS or int(value) == 0:
            return None
        return cls(at=int(value) / 1000, clock=clock)

    def remaining(self) -> float:
        return self.at - self.clock()

    def attempt_timeout(self, *, cap_s: float, margin_s: float) -> float:
        """The time one attempt may take: ``min(remaining - margin, cap)`` (LLD §1)."""
        timeout_s = min(self.remaining() - margin_s, cap_s)
        if timeout_s <= 0:
            msg = "the request budget is spent"
            raise DeadlineExceeded(msg)
        return timeout_s

    def header_value(self, *, margin_s: float) -> str:
        """The ``X-Request-Deadline`` value for the next hop: epoch milliseconds, less a margin."""
        return str(round((self.at - margin_s) * 1000))
