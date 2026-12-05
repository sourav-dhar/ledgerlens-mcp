"""The gateway's client for core-api (ADR 0001, ADR 0013, system design §8).

Every request is signed for the principal the gateway authenticated, over the final
percent-encoded target, so core-api can trust who it acts for. core-api's errors become the
gateway's taxonomy, and its payloads never reach the caller. A transient failure (connect
error, timeout, ``503``, ``504``) is retried; a write only ever with its original
idempotency key, so a response lost after core-api committed comes back as the stored
replay rather than as a second write.

Each call goes through a resilience ``Policy`` (LLD §1): reads and writes have their own
bulkhead, attempt cap and attempts, and share one breaker for core-api.
"""

import logging
import statistics
import time
from collections import deque
from collections.abc import Callable, Generator, Mapping, Sequence
from dataclasses import dataclass
from http import HTTPStatus

import httpx
from pydantic import BaseModel, ValidationError

from kosha_domain.signing import Principal, SignedRequest, sign
from kosha_resilience import (
    AttemptTimeout,
    BulkheadFull,
    CircuitOpen,
    DeadlineExceeded,
    Policy,
    Retry,
)
from mcp_gateway.deadline import (
    CORE_API_STATEMENT_CAP_S,
    CURRENT,
    DEADLINE_HEADER,
    HOP_MARGIN_S,
    START_FLOOR_S,
)
from mcp_gateway.errors import (
    ConflictError,
    DeadlineExceededError,
    DependencyUnavailableError,
    GatewayError,
    InternalError,
    InvalidArgumentError,
    NotFoundError,
    OverloadedError,
)

logger = logging.getLogger(__name__)

CORE_API = "core-api"
IDEMPOTENCY_KEY = "Idempotency-Key"
REPLAYED = "Idempotent-Replayed"

type QueryValue = str | int | bool | Sequence[str]
type QueryParams = Mapping[str, QueryValue | None]

_LATENCY_WINDOW = 20

_TRANSIENT_STATUSES = frozenset({HTTPStatus.SERVICE_UNAVAILABLE, HTTPStatus.GATEWAY_TIMEOUT})


class _SignedFor(httpx.Auth):
    """Signs each attempt afresh, so a retry carries a current timestamp."""

    requires_request_body = True

    def __init__(self, key: bytes, principal: Principal, clock: Callable[[], float]) -> None:
        self._key = key
        self._principal = principal
        self._clock = clock

    def auth_flow(self, request: httpx.Request) -> Generator[httpx.Request, httpx.Response]:
        ceiling = self._principal.kb_ceiling
        signed = SignedRequest(
            method=request.method,
            target=request.url.raw_path.decode("ascii"),
            actor=self._principal.actor,
            kb_ceiling=None if ceiling is None else ceiling.value,
            body=request.content,
        )
        request.headers.update(sign(self._key, signed, timestamp=int(self._clock())))
        yield request


@dataclass(frozen=True, slots=True)
class Written[M: BaseModel]:
    """The outcome of a write; ``replayed`` when core-api returned the stored response."""

    value: M
    replayed: bool


def _query(params: QueryParams | None) -> tuple[tuple[str, str], ...]:
    """Query pairs without the unset ones; a sequence repeats its parameter."""
    pairs: list[tuple[str, str]] = []
    for name, value in (params or {}).items():
        match value:
            case None:
                continue
            case bool():
                pairs.append((name, "true" if value else "false"))
            case str() | int():
                pairs.append((name, str(value)))
            case _:
                pairs.extend((name, item) for item in value)
    return tuple(pairs)


def _upstream_message(response: httpx.Response) -> str | None:
    """core-api's caller-facing message, if the body has the shape it promises (LLD §7)."""
    try:
        body = response.json()
    except ValueError:
        return None
    match body:
        case {"error": {"message": str() as message}}:
            return message
        case _:
            return None


def _retry_after(response: httpx.Response) -> float | None:
    try:
        return max(0.0, float(response.headers["Retry-After"]))
    except (KeyError, ValueError):
        return None


_CALLER_ERRORS: dict[int, tuple[type[GatewayError], str]] = {
    400: (InvalidArgumentError, "core-api rejected the request"),
    # FastAPI's own parsing errors: never the shape core-api promises, so never its message.
    422: (InvalidArgumentError, "core-api rejected the request as malformed"),
    404: (NotFoundError, "not found"),
    409: (ConflictError, "the request conflicts with the current state"),
}


def _from_response(response: httpx.Response) -> GatewayError:
    status = response.status_code
    if status in _CALLER_ERRORS:
        error, fallback = _CALLER_ERRORS[status]
        return error(_upstream_message(response) or fallback)
    if status == HTTPStatus.TOO_MANY_REQUESTS:
        return DependencyUnavailableError(
            "core-api is limiting the gateway's requests; retry shortly",
            dependency=CORE_API,
            retry_after_s=_retry_after(response),
        )
    if status == HTTPStatus.SERVICE_UNAVAILABLE:
        return DependencyUnavailableError(
            "core-api is unavailable; retry shortly",
            dependency=CORE_API,
            retry_after_s=_retry_after(response),
        )
    if status == HTTPStatus.GATEWAY_TIMEOUT:
        return DeadlineExceededError("core-api did not answer within its deadline")
    if status >= HTTPStatus.INTERNAL_SERVER_ERROR:
        logger.warning("core-api answered %s to %s", status, response.request.url.path)
        return DependencyUnavailableError("core-api failed", dependency=CORE_API)
    # 401 means core-api could not verify our signature: a key mismatch, not the caller's
    # fault. Any other status is one this client never expects.
    logger.error("core-api answered %s to %s", status, response.request.url.path)
    return InternalError("core-api refused the gateway's request")


def _from_transport(exc: httpx.TransportError) -> GatewayError:
    match exc:
        case httpx.ConnectTimeout() | httpx.PoolTimeout():
            return DependencyUnavailableError("core-api could not be reached", dependency=CORE_API)
        case httpx.TimeoutException():
            return DeadlineExceededError("core-api did not answer in time")
        case _:
            return DependencyUnavailableError("core-api could not be reached", dependency=CORE_API)


def _is_transient(exc: httpx.TransportError) -> bool:
    return isinstance(exc, httpx.TimeoutException | httpx.NetworkError | httpx.RemoteProtocolError)


class _Failure(Exception):  # noqa: N818 (carries a mapped error through the policy)
    """core-api failed in a way that counts against it: the policy sees this, callers never do.

    ``retry`` says whether another attempt could help (a ``503``, a timeout) or not (a ``500``).
    ``wait_s`` is a pause core-api asked for that the retry must honour (LLD §3 names ``429``
    only: a ``503``'s ``Retry-After`` is a hint for the caller, and the retry stays jittered).
    """

    def __init__(
        self,
        error: GatewayError,
        *,
        retry: bool,
        wait_s: float | None = None,
        counts: bool = True,
    ) -> None:
        super().__init__(error.message)
        self.error = error
        self.retry = retry
        self.wait_s = wait_s
        self.counts = counts  # a 429 is retried but is a 4xx, so the breaker does not count it


def counts_as_failure(exc: Exception) -> bool:
    """What the breaker counts: timeouts, connection errors and ``5xx``; never a ``4xx``."""
    return isinstance(exc, AttemptTimeout) or (isinstance(exc, _Failure) and exc.counts)


def _classify(exc: Exception) -> Retry | None:
    """What the retrier may repeat, and how long core-api asked it to wait."""
    if isinstance(exc, _Failure) and exc.retry:
        return Retry(after_s=exc.wait_s)
    if isinstance(exc, AttemptTimeout):
        return Retry()
    return None


def _parse[M: BaseModel](response: httpx.Response, model: type[M]) -> M:
    try:
        return model.model_validate_json(response.content)
    except ValidationError:
        logger.exception("core-api's answer to %s broke the contract", response.request.url.path)
        raise InternalError("core-api answered in an unexpected shape") from None


class CoreApi:
    """Typed, signed access to core-api for one gateway instance."""

    def __init__(
        self,
        http: httpx.AsyncClient,
        *,
        signing_key: bytes,
        reads: Policy,
        writes: Policy,
        clock: Callable[[], float] = time.time,
        monotonic: Callable[[], float] = time.monotonic,
    ) -> None:
        self._http = http
        self._key = signing_key
        self._reads = reads
        self._writes = writes
        self._clock = clock
        self._monotonic = monotonic
        self._latencies_s: deque[float] = deque(maxlen=_LATENCY_WINDOW)

    def latency_ms(self) -> int | None:
        """Median duration of the latest successful attempts, or ``None`` before the first."""
        if not self._latencies_s:
            return None
        return round(statistics.median(self._latencies_s) * 1000)

    async def get[M: BaseModel](
        self, principal: Principal, path: str, model: type[M], *, params: QueryParams | None = None
    ) -> M:
        response = await self._send(principal, "GET", path, params=_query(params))
        return _parse(response, model)

    async def post[M: BaseModel](
        self,
        principal: Principal,
        path: str,
        body: BaseModel,
        model: type[M],
        *,
        idempotency_key: str | None = None,
    ) -> Written[M]:
        """A write to an idempotent route: keyed by ``idempotency_key`` or by its body.

        Retrying is safe only because core-api stores the first response under the key, so
        this client offers no way to post to a route that is not idempotent.
        """
        headers = {"Content-Type": "application/json"}
        if idempotency_key is not None:
            headers[IDEMPOTENCY_KEY] = idempotency_key
        response = await self._send(
            principal, "POST", path, content=body.model_dump_json().encode(), headers=headers
        )
        return Written(_parse(response, model), replayed=response.headers.get(REPLAYED) == "true")

    async def _send(
        self,
        principal: Principal,
        method: str,
        path: str,
        *,
        params: tuple[tuple[str, str], ...] = (),
        content: bytes | None = None,
        headers: dict[str, str] | None = None,
    ) -> httpx.Response:
        auth = _SignedFor(self._key, principal, self._clock)
        policy = self._reads if method == "GET" else self._writes
        deadline = CURRENT.get()
        if deadline is not None:
            if deadline.remaining() <= START_FLOOR_S:
                # Decided here, outside the policy: core-api would refuse this, and a refusal we
                # caused must never count against it in the breaker.
                msg = "too little of the time allowed for this call is left to ask core-api"
                raise DeadlineExceededError(msg)
            headers = {
                **(headers or {}),
                DEADLINE_HEADER: deadline.header_value(margin_s=HOP_MARGIN_S),
            }

        async def attempt() -> httpx.Response:
            if deadline is not None and deadline.remaining() <= START_FLOOR_S:
                # Checked again for every attempt: a retry, or a slow step since the check
                # above, can leave less than core-api would accept. The breaker takes this as
                # no outcome, and it is not retried.
                msg = "too little of the time allowed for this call is left to ask core-api"
                raise DeadlineExceeded(msg)
            started = self._monotonic()
            # What core-api can use is what is left after both margins. If that is less than the
            # longest core-api would itself let a statement run (its own cap, or the attempt cap
            # when that is shorter), a 504 may be the caller's budget running out, not core-api
            # being slow, and it must not count against core-api.
            budget_limited = deadline is not None and deadline.remaining() - START_FLOOR_S < min(
                policy.attempt_cap_s, CORE_API_STATEMENT_CAP_S
            )
            try:
                response = await self._http.request(
                    method, path, params=params, content=content, headers=headers, auth=auth
                )
            except httpx.TransportError as exc:
                raise _Failure(_from_transport(exc), retry=_is_transient(exc)) from exc
            if response.is_success:
                self._latencies_s.append(self._monotonic() - started)
                return response
            error = _from_response(response)
            if budget_limited and response.status_code == HTTPStatus.GATEWAY_TIMEOUT:
                msg = "core-api ran out of the time this call allowed it"
                raise DeadlineExceeded(msg)
            if response.status_code == HTTPStatus.TOO_MANY_REQUESTS:
                raise _Failure(error, retry=True, wait_s=error.retry_after_s, counts=False)
            if response.status_code in _TRANSIENT_STATUSES:
                raise _Failure(error, retry=True)
            if response.status_code >= HTTPStatus.INTERNAL_SERVER_ERROR:
                raise _Failure(error, retry=False)
            raise error  # the caller's mistake, or a key mismatch: not core-api's failure

        try:
            return await policy.execute(attempt, classify=_classify, deadline=deadline)
        except _Failure as failure:
            raise failure.error from failure
        except AttemptTimeout as exc:
            msg = "core-api did not answer in time"
            raise DeadlineExceededError(msg) from exc
        except DeadlineExceeded as exc:
            msg = "the time allowed for this call ran out"
            raise DeadlineExceededError(msg) from exc
        except CircuitOpen as exc:
            msg = "core-api is unavailable; retry shortly"
            raise DependencyUnavailableError(msg, dependency=CORE_API) from exc
        except BulkheadFull as exc:
            msg = "too many requests to core-api are in flight; retry shortly"
            raise OverloadedError(msg, dependency=CORE_API) from exc
