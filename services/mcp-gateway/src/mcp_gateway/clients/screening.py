"""The gateway's client for the screening vendor (resilience LLD §1, §6 layer 6, §8).

The vendor is an outside party: its calls are not signed and carry none of core-api's
headers. It has its own breaker, bulkhead and outbound quota, and it can be down without
anything else being down, so a screening that cannot be done now is *deferred*, not failed:
the client answers `Deferred` with why and when to ask again, and only a caller's mistake
(a rejected name) or a defect is an error.
"""

import logging
import math
import statistics
import time
from collections import deque
from collections.abc import Callable
from dataclasses import dataclass
from datetime import datetime
from http import HTTPStatus
from typing import Literal

import httpx
from pydantic import BaseModel, ConfigDict, ValidationError, field_validator

from kosha_domain.vocabulary import ListSource, ScreeningDecision
from kosha_resilience import (
    AttemptTimeout,
    BulkheadFull,
    CircuitBreaker,
    CircuitOpen,
    DeadlineExceeded,
    Policy,
    Retry,
)
from mcp_gateway.deadline import CURRENT
from mcp_gateway.errors import DeadlineExceededError, InternalError, InvalidArgumentError

logger = logging.getLogger(__name__)

SCREENING_SIM = "screening-sim"

DEFAULT_RETRY_AFTER_S = 5.0
"""When to ask again if the vendor failed without saying."""
BUSY_RETRY_AFTER_S = 1.0
"""Every slot toward the vendor is taken by calls that finish within seconds."""

_LATENCY_WINDOW = 20

_RETRIED_STATUSES = frozenset(
    {HTTPStatus.BAD_GATEWAY, HTTPStatus.SERVICE_UNAVAILABLE, HTTPStatus.GATEWAY_TIMEOUT}
)
_REJECTIONS = frozenset({HTTPStatus.BAD_REQUEST, HTTPStatus.UNPROCESSABLE_ENTITY})

type DeferralReason = Literal["vendor_unavailable", "circuit_open", "rate_limited", "busy"]


class _Vendor(BaseModel):
    """What the vendor sends: fields the gateway does not use are ignored."""

    model_config = ConfigDict(frozen=True, extra="ignore")


class VendorMatch(_Vendor):
    list_source: ListSource
    """The vendor names lists in capitals (``OFAC_SDN``); the domain's vocabulary is lower case."""
    matched_name: str
    match_score: float

    @field_validator("list_source", mode="before")
    @classmethod
    def _lower_case(cls, value: object) -> object:
        return value.lower() if isinstance(value, str) else value


class Screened(_Vendor):
    """The vendor's answer for one name."""

    vendor_ref: str
    decision: ScreeningDecision
    matches: list[VendorMatch]
    screened_at: datetime


@dataclass(frozen=True, slots=True)
class Deferred:
    """No answer now: ``reason`` says why, and ``retry_after_s`` when asking again may work."""

    reason: DeferralReason
    retry_after_s: float


class OutboundLimiter:
    """A token bucket toward the vendor: it never queues, it says how long until a token."""

    def __init__(self, rate_per_s: float, burst: int, *, clock: Callable[[], float]) -> None:
        self._rate_per_s = rate_per_s
        self._burst = burst
        self._clock = clock
        self._tokens = float(burst)
        self._updated_at = clock()

    def take(self) -> float:
        """``0.0`` when a token was taken; otherwise the seconds until one is free."""
        now = self._clock()
        self._tokens = min(self._burst, self._tokens + (now - self._updated_at) * self._rate_per_s)
        self._updated_at = now
        if self._tokens < 1:
            return (1 - self._tokens) / self._rate_per_s
        self._tokens -= 1
        return 0.0

    def give_back(self) -> None:
        """Return the token of a call that never reached the vendor."""
        self._tokens = min(self._burst, self._tokens + 1)


class _Failure(Exception):  # noqa: N818 (carries the vendor's failure through the policy)
    """The vendor failed in a way that counts against it: the policy sees this, callers never do.

    ``retry`` says whether another attempt could help (a ``503``, a timeout) or not (a ``500``).
    """

    def __init__(self, message: str, *, retry: bool, retry_after_s: float | None = None) -> None:
        super().__init__(message)
        self.retry = retry
        self.retry_after_s = retry_after_s


def counts_as_failure(exc: Exception) -> bool:
    """What the breaker counts: timeouts, connection errors and ``5xx``; never a ``4xx``."""
    return isinstance(exc, AttemptTimeout | _Failure)


def _classify(exc: Exception) -> Retry | None:
    """What the retrier may repeat: transient failures, and an attempt that ran out of time."""
    if isinstance(exc, _Failure) and exc.retry:
        return Retry()
    if isinstance(exc, AttemptTimeout):
        return Retry()
    return None


def _is_transient(exc: httpx.TransportError) -> bool:
    return isinstance(exc, httpx.TimeoutException | httpx.NetworkError | httpx.RemoteProtocolError)


def _retry_after(response: httpx.Response) -> float | None:
    try:
        return max(0.0, float(response.headers["Retry-After"]))
    except (KeyError, ValueError):
        return None


def _rejection(response: httpx.Response) -> str:
    """The vendor's message for a rejected name, if the body has the shape it promises."""
    try:
        body = response.json()
    except ValueError:
        return "the screening vendor rejected the name"
    match body:
        case {"error": {"message": str() as message}}:
            return message
        case _:
            return "the screening vendor rejected the name"


class ScreeningVendor:
    """Typed access to the screening vendor for one gateway instance."""

    def __init__(
        self,
        http: httpx.AsyncClient,
        *,
        policy: Policy,
        limiter: OutboundLimiter,
        circuit_retry_after_s: float,
        monotonic: Callable[[], float] = time.monotonic,
    ) -> None:
        self._http = http
        self._monotonic = monotonic
        self._latencies_s: deque[float] = deque(maxlen=_LATENCY_WINDOW)
        self._policy = policy
        self._limiter = limiter
        self._circuit_retry_after_s = circuit_retry_after_s

    @property
    def breaker(self) -> CircuitBreaker:
        return self._policy.breaker

    def latency_ms(self) -> int | None:
        """Median duration of the latest successful attempts, or ``None`` before the first."""
        if not self._latencies_s:
            return None
        return round(statistics.median(self._latencies_s) * 1000)

    async def screen(self, name: str) -> Screened | Deferred:
        """Screen ``name`` now, or say why it cannot be done now and when to ask again."""
        wait_s = self._limiter.take()
        if wait_s > 0:
            return Deferred("rate_limited", math.ceil(wait_s * 100) / 100)

        async def attempt() -> httpx.Response:
            started = self._monotonic()
            try:
                response = await self._http.post("/v1/screen", json={"name": name})
            except httpx.TransportError as exc:
                raise _Failure(
                    "the screening vendor could not be reached", retry=_is_transient(exc)
                ) from exc
            if response.is_success:
                self._latencies_s.append(self._monotonic() - started)
                return response
            status = response.status_code
            if status in _REJECTIONS:
                raise InvalidArgumentError(_rejection(response))  # the caller's mistake
            if status >= HTTPStatus.INTERNAL_SERVER_ERROR:
                raise _Failure(
                    f"the screening vendor answered {status}",
                    retry=status in _RETRIED_STATUSES,
                    retry_after_s=_retry_after(response),
                )
            logger.error("the screening vendor answered %s to the gateway's request", status)
            raise InternalError("the screening vendor refused the gateway's request")

        try:
            response = await self._policy.execute(
                attempt, classify=_classify, deadline=CURRENT.get()
            )
        except _Failure as failure:
            return Deferred("vendor_unavailable", failure.retry_after_s or DEFAULT_RETRY_AFTER_S)
        except AttemptTimeout:
            return Deferred("vendor_unavailable", DEFAULT_RETRY_AFTER_S)
        except CircuitOpen:
            self._limiter.give_back()
            return Deferred("circuit_open", self._circuit_retry_after_s)
        except BulkheadFull:
            self._limiter.give_back()
            return Deferred("busy", BUSY_RETRY_AFTER_S)
        except DeadlineExceeded as exc:
            self._limiter.give_back()
            msg = "the screening vendor could not be asked within the request's budget"
            raise DeadlineExceededError(msg) from exc
        try:
            return Screened.model_validate_json(response.content)
        except ValidationError:
            logger.exception("the screening vendor's answer broke the contract")
            raise InternalError("the screening vendor answered in an unexpected shape") from None
