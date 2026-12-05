"""The gateway's client for the screening vendor (resilience LLD §1, §6 layer 6, §8).

The vendor is an outside party: its calls are not signed and carry none of core-api's
headers. It has its own breaker, bulkhead and outbound quota, and it can be down without
anything else being down, so a screening that cannot be done now is *deferred*, not failed:
the client answers `Deferred` with why and when to ask again. Only a caller's mistake (a
rejected name), a defect, or a budget that ran out before the vendor could answer is an error
(`deadline_exceeded`): none of them says anything about the vendor.
"""

import logging
import math
import re
import statistics
import time
from collections import deque
from collections.abc import Callable
from dataclasses import dataclass
from datetime import UTC
from http import HTTPStatus
from typing import Annotated, Literal

import httpx
from pydantic import (
    AfterValidator,
    AwareDatetime,
    BaseModel,
    ConfigDict,
    Field,
    ValidationError,
    field_validator,
)

from kosha_domain.vocabulary import ListSource, ScreeningDecision
from kosha_resilience import (
    AttemptTimeout,
    BreakerState,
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
MAX_MATCHES = 20
MAX_NAME_CHARS = 200

type DeferralReason = Literal["vendor_unavailable", "circuit_open", "rate_limited", "busy"]


class _Vendor(BaseModel):
    """What the vendor sends, bounded: it is an outside party, so nothing it says is trusted
    to be in range. Fields the gateway does not use are ignored, and a failed check never
    puts what the vendor sent into an error or a log."""

    model_config = ConfigDict(frozen=True, extra="ignore", hide_input_in_errors=True)


class VendorMatch(_Vendor):
    list_source: ListSource
    """The vendor names lists in capitals (``OFAC_SDN``); the domain's vocabulary is lower case."""
    matched_name: str = Field(max_length=MAX_NAME_CHARS)
    match_score: float = Field(ge=0, le=1)  # this also refuses NaN

    @field_validator("list_source", mode="before")
    @classmethod
    def _lower_case(cls, value: object) -> object:
        return value.lower() if isinstance(value, str) else value


class Screened(_Vendor):
    """The vendor's answer for one name."""

    vendor_ref: str = Field(pattern=r"^VND-[0-9a-f]{10}$")
    decision: ScreeningDecision
    matches: list[VendorMatch] = Field(max_length=MAX_MATCHES)
    screened_at: Annotated[AwareDatetime, AfterValidator(lambda moment: moment.astimezone(UTC))]
    """A timestamp with no offset is refused; any other is converted to UTC."""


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


class _Throttled(Exception):  # noqa: N818 (carries the vendor's 429 through the policy)
    """The vendor asked the gateway to slow down: a deferral, which is neither retried nor
    counted against the vendor, since a vendor that limits us is working."""

    def __init__(self, retry_after_s: float | None) -> None:
        super().__init__("the screening vendor is limiting the gateway's requests")
        self.retry_after_s = retry_after_s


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
        return Retry(after_s=exc.retry_after_s)
    if isinstance(exc, AttemptTimeout):
        return Retry()
    return None


def _is_transient(exc: httpx.TransportError) -> bool:
    """Only a failure before the request was sent, or no answer at all, may be repeated: a
    connection that broke after sending may mean the vendor already screened the name."""
    return isinstance(exc, httpx.ConnectError | httpx.TimeoutException)


def _retry_after(response: httpx.Response, *, at_most_s: float) -> float | None:
    """The wait the vendor asked for, if it is a usable number, never more than ``at_most_s``."""
    try:
        asked_s = float(response.headers["Retry-After"])
    except (KeyError, ValueError):
        return None
    return min(max(0.0, asked_s), at_most_s) if math.isfinite(asked_s) else None


_PLAIN_CODE = re.compile(r"[a-z_]{1,40}")


def _log_rejection(response: httpx.Response) -> None:
    """Record the vendor's error code, if it is a plain one; nothing else it sent goes further.

    The code is the vendor's text too: logged as it came it could carry a screened name or a
    newline that forges a log line, so only something shaped like a code is kept.
    """
    try:
        body = response.json()
    except ValueError:
        body = None
    code = None
    match body:
        case {"error": {"code": str() as code}}:
            pass
        case _:
            pass
    plain = code if code is not None and _PLAIN_CODE.fullmatch(code) else "unrecognised"
    logger.info("the screening vendor rejected a name: %s", plain)


class ScreeningVendor:
    """Typed access to the screening vendor for one gateway instance."""

    def __init__(
        self,
        http: httpx.AsyncClient,
        *,
        policy: Policy,
        limiter: OutboundLimiter,
        max_retry_after_s: float,
        monotonic: Callable[[], float] = time.monotonic,
    ) -> None:
        self._http = http
        self._monotonic = monotonic
        self._latencies_s: deque[float] = deque(maxlen=_LATENCY_WINDOW)
        self._policy = policy
        self._limiter = limiter
        self._max_retry_after_s = max_retry_after_s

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
        breaker = self._policy.breaker
        await breaker.refresh()
        if breaker.state in (BreakerState.OPEN, BreakerState.FORCED_OPEN):
            return self._circuit_open()  # before the quota: no token is spent on a refusal
        wait_s = self._limiter.take()
        if wait_s > 0:
            return Deferred("rate_limited", math.ceil(wait_s * 100) / 100)

        started = False

        async def attempt() -> httpx.Response:
            nonlocal started
            started = True
            return await self._attempt(name)

        try:
            response = await self._policy.execute(
                attempt, classify=_classify, deadline=CURRENT.get()
            )
        except (_Failure, _Throttled, AttemptTimeout, CircuitOpen, BulkheadFull) as exc:
            return self._deferral(exc)
        except DeadlineExceeded as exc:
            if not started:
                self._limiter.give_back()  # only a screening that never reached the vendor is free
            msg = "the time allowed for this screening ran out"
            raise DeadlineExceededError(msg) from exc
        try:
            return Screened.model_validate_json(response.content)
        except ValidationError:
            logger.exception("the screening vendor's answer broke the contract")
            raise InternalError("the screening vendor answered in an unexpected shape") from None

    async def _attempt(self, name: str) -> httpx.Response:
        """One request to the vendor: its answer, or the failure the policy should judge."""
        started = self._monotonic()
        try:
            response = await self._http.post("/v1/screen", json={"name": name})
        except httpx.UnsupportedProtocol as exc:
            logger.error("the screening vendor's address is unusable: %s", exc)  # noqa: TRY400
            msg = "the screening vendor is misconfigured"
            raise InternalError(msg) from exc
        except httpx.TransportError as exc:
            raise _Failure(
                "the screening vendor could not be reached", retry=_is_transient(exc)
            ) from exc
        if response.is_success:
            self._latencies_s.append(self._monotonic() - started)
            return response
        status = response.status_code
        wait = _retry_after(response, at_most_s=self._max_retry_after_s)
        if status in _REJECTIONS:
            _log_rejection(response)
            msg = "the screening vendor rejected the name"
            raise InvalidArgumentError(msg)  # the caller's mistake
        if status == HTTPStatus.TOO_MANY_REQUESTS:
            raise _Throttled(wait)
        if status >= HTTPStatus.INTERNAL_SERVER_ERROR:
            raise _Failure(
                f"the screening vendor answered {status}",
                retry=status in _RETRIED_STATUSES,
                retry_after_s=wait,
            )
        # 401, 403, 404 and the like: the gateway's own configuration, not the vendor's health.
        logger.error("the screening vendor answered %s to the gateway's request", status)
        raise InternalError("the screening vendor refused the gateway's request")

    def _deferral(
        self, exc: _Failure | _Throttled | AttemptTimeout | CircuitOpen | BulkheadFull
    ) -> Deferred:
        """What the agent is told when the policy gave up or refused to start."""
        match exc:
            case CircuitOpen():
                self._limiter.give_back()  # refused by a half-open breaker's probe limit
                return self._circuit_open()
            case BulkheadFull():
                self._limiter.give_back()
                return Deferred("busy", BUSY_RETRY_AFTER_S)
            case _Throttled():
                wait = BUSY_RETRY_AFTER_S if exc.retry_after_s is None else exc.retry_after_s
                return Deferred("rate_limited", wait)
            case _Failure():
                wait = DEFAULT_RETRY_AFTER_S if exc.retry_after_s is None else exc.retry_after_s
                return Deferred("vendor_unavailable", wait)
            case AttemptTimeout():
                return Deferred("vendor_unavailable", DEFAULT_RETRY_AFTER_S)

    def _circuit_open(self) -> Deferred:
        """Why not now, and when the breaker next lets a call through (never under a second)."""
        wait_s = max(BUSY_RETRY_AFTER_S, self._policy.breaker.reopens_in_s())
        return Deferred("circuit_open", math.ceil(wait_s * 100) / 100)
