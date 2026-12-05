"""Resilience primitives for calls to a downstream dependency (resilience LLD).

Small, typed, async, and free of framework imports: a deadline, retry with full jitter and a
budget, a circuit breaker, a bulkhead, and the policy that composes them. Time, sleeping and
randomness are injected, so every behaviour is testable without waiting.
"""

from kosha_resilience.breaker import ALLOWED_TRANSITIONS, BreakerState, CircuitBreaker
from kosha_resilience.bulkhead import Bulkhead
from kosha_resilience.deadline import Deadline
from kosha_resilience.errors import (
    AttemptTimeout,
    BulkheadFull,
    CircuitOpen,
    DeadlineExceeded,
    ResilienceError,
)
from kosha_resilience.policy import Policy
from kosha_resilience.retry import Retrier, Retry, RetryBudget

__all__ = [
    "ALLOWED_TRANSITIONS",
    "AttemptTimeout",
    "BreakerState",
    "Bulkhead",
    "BulkheadFull",
    "CircuitBreaker",
    "CircuitOpen",
    "Deadline",
    "DeadlineExceeded",
    "Policy",
    "ResilienceError",
    "Retrier",
    "Retry",
    "RetryBudget",
]
