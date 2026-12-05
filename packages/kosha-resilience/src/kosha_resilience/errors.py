"""What the resilience layers raise when they refuse or give up (resilience LLD §1)."""


class ResilienceError(Exception):
    """Base of everything a policy raises of its own accord."""


class DeadlineExceeded(ResilienceError):  # noqa: N818 (the LLD's name for it)
    """The request budget is spent, so nothing further starts."""


class AttemptTimeout(ResilienceError):  # noqa: N818 (the LLD's name for it)
    """One attempt did not answer within its share of the budget."""


class CircuitOpen(ResilienceError):  # noqa: N818 (the LLD's name for it)
    """The breaker for this dependency is open, so the call was not made."""

    def __init__(self, message: str, *, forced: bool = False) -> None:
        super().__init__(message)
        self.forced = forced  # an operator forced it open, rather than failures tripping it


class BulkheadFull(ResilienceError):  # noqa: N818 (the LLD's name for it)
    """Every slot for this dependency is taken, so the call was refused rather than queued."""
