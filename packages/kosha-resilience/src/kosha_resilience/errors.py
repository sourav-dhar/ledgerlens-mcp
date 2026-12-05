"""What the resilience layers raise when they refuse or give up (resilience LLD §1)."""


class ResilienceError(Exception):
    """Base of everything a policy raises of its own accord."""


class DeadlineExceeded(ResilienceError):  # noqa: N818 (the LLD's name for it)
    """The request budget is spent, so nothing further starts."""


class AttemptTimeout(ResilienceError):  # noqa: N818 (the LLD's name for it)
    """One attempt did not answer within its share of the budget."""
