"""The gateway's resilience policies for its downstreams (resilience LLD §1).

One breaker per dependency, shared by that dependency's reads and writes, so an outage seen
by either is seen by both; each kind of call has its own bulkhead, attempt cap and attempts.
"""

import asyncio
import time
from collections.abc import Awaitable, Callable
from dataclasses import dataclass

from kosha_resilience import Bulkhead, CircuitBreaker, Policy, Retrier
from mcp_gateway.clients.core_api import CORE_API, counts_as_failure
from mcp_gateway.clients.screening import SCREENING_SIM
from mcp_gateway.clients.screening import counts_as_failure as vendor_counts_as_failure
from mcp_gateway.settings import Settings


@dataclass(frozen=True, slots=True)
class CoreApiPolicies:
    reads: Policy
    writes: Policy

    @property
    def breaker(self) -> CircuitBreaker:
        return self.reads.breaker


def core_api_policies(
    settings: Settings,
    *,
    clock: Callable[[], float] = time.time,
    sleep: Callable[[float], Awaitable[None]] = asyncio.sleep,
    override: Callable[[], Awaitable[bool]] | None = None,
) -> CoreApiPolicies:
    """The read and write policies for core-api, built from the settings."""
    breaker = CircuitBreaker(
        CORE_API,
        window=settings.core_api_breaker_window,
        failure_threshold=settings.core_api_breaker_failure_threshold,
        open_for_s=settings.core_api_breaker_open_for_s,
        clock=clock,
        is_failure=counts_as_failure,
        override=override,
        override_ttl_s=settings.breaker_override_ttl_s,
    )
    return CoreApiPolicies(
        reads=Policy(
            bulkhead=Bulkhead(f"{CORE_API} reads", limit=settings.core_api_read_bulkhead),
            breaker=breaker,
            retrier=Retrier(
                max_attempts=settings.core_api_read_attempts,
                attempt_cap_s=settings.core_api_read_attempt_cap_s,
                base_s=settings.core_api_retry_base_s,
                cap_s=settings.core_api_retry_cap_s,
                sleep=sleep,
            ),
        ),
        writes=Policy(
            bulkhead=Bulkhead(f"{CORE_API} writes", limit=settings.core_api_write_bulkhead),
            breaker=breaker,
            retrier=Retrier(
                max_attempts=settings.core_api_write_attempts,
                attempt_cap_s=settings.core_api_write_attempt_cap_s,
                base_s=settings.core_api_retry_base_s,
                cap_s=settings.core_api_retry_cap_s,
                sleep=sleep,
            ),
        ),
    )


def screening_policy(
    settings: Settings,
    *,
    clock: Callable[[], float] = time.time,
    sleep: Callable[[float], Awaitable[None]] = asyncio.sleep,
    override: Callable[[], Awaitable[bool]] | None = None,
) -> Policy:
    """The policy for the screening vendor: its own breaker, bulkhead and attempts."""
    return Policy(
        bulkhead=Bulkhead(SCREENING_SIM, limit=settings.screening_bulkhead),
        breaker=CircuitBreaker(
            SCREENING_SIM,
            window=settings.screening_breaker_window,
            failure_threshold=settings.screening_breaker_failure_threshold,
            open_for_s=settings.screening_breaker_open_for_s,
            clock=clock,
            is_failure=vendor_counts_as_failure,
            override=override,
            override_ttl_s=settings.breaker_override_ttl_s,
        ),
        retrier=Retrier(
            max_attempts=settings.screening_attempts,
            attempt_cap_s=settings.screening_attempt_cap_s,
            base_s=settings.screening_retry_base_s,
            cap_s=settings.screening_retry_cap_s,
            sleep=sleep,
        ),
    )
