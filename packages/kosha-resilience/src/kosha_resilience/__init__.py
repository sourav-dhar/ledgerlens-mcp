"""Resilience primitives for calls to a downstream dependency (resilience LLD).

Small, typed, async, and free of framework imports: a deadline, retry with full jitter and a
budget, a circuit breaker, a bulkhead, and the policy that composes them. Time, sleeping and
randomness are injected, so every behaviour is testable without waiting.
"""
