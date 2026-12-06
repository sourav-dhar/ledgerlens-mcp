"""The OpenAI embeddings client (ADR 0009, resilience LLD §6 layer 6 and §8).

``Embedder.embed`` turns texts into vectors through the resilience package, as the gateway's
screening client does: a bulkhead, a breaker, retries with full jitter inside the caller's
budget (ADR 0020). Before any request it asks two local guards: a per-instance limiter on the
account's requests and tokens per minute, and a daily token cap shared through a ledger. A
call that cannot be made, or that fails, raises ``EmbeddingsUnavailable`` with the reason, so
a caller can fall back to full-text search and say why.
"""

import logging
import math
import time
from collections.abc import Awaitable, Callable, Sequence
from contextlib import AbstractAsyncContextManager
from dataclasses import dataclass, field
from datetime import UTC, date, datetime
from email.utils import parsedate_to_datetime
from http import HTTPStatus
from typing import Any, Literal, Protocol

import httpx
import psycopg
from psycopg.rows import tuple_row
from pydantic import BaseModel, ConfigDict, Field, ValidationError

from kosha_resilience import (
    AttemptTimeout,
    BreakerState,
    Bulkhead,
    BulkheadFull,
    CircuitBreaker,
    CircuitOpen,
    Deadline,
    DeadlineExceeded,
    Policy,
    Retrier,
    Retry,
)

logger = logging.getLogger(__name__)

OPENAI = "openai"
MODEL = "text-embedding-3-large"
DIMENSIONS = 1024
"""ADR 0009: text-embedding-3-large reduced to 1024 dimensions, the size of ``kb.chunks``."""
BATCH = 64
"""Inputs per request (RAG LLD §1)."""

type Reason = Literal["circuit_open", "rate_limited", "spend_cap", "deadline", "failed"]


class EmbeddingsUnavailable(Exception):  # noqa: N818 (names the state, as the LLD does)
    """No vectors now; ``reason`` says why, for ``degraded_reason`` and the logs."""

    def __init__(self, reason: Reason, detail: str = "") -> None:
        super().__init__(f"embeddings unavailable ({reason}){': ' + detail if detail else ''}")
        self.reason: Reason = reason


def passage_input(title: str, section_path: str | None, content: str) -> str:
    """What is embedded for a chunk: its document's title and section path before its text,
    so a short chunk keeps its context (RAG LLD §1, "Contextual prefix")."""
    heading = f"{title} \u2014 {section_path}" if section_path else title
    return f"{heading}\n\n{content}"


def token_estimate(text: str) -> int:
    """About four characters per token, rounded up: enough to ration requests before they
    are sent; spend is recorded from the usage the API reports."""
    return max(1, math.ceil(len(text) / 4))


@dataclass
class _Bucket:
    capacity: float
    per_s: float
    level: float
    at: float


@dataclass
class RequestLimiter:
    """The account's requests and tokens per minute, rationed per instance (resilience §6
    layer 6). ``take`` is all or nothing: a request that would overdraw either is not sent."""

    requests_per_minute: int
    tokens_per_minute: int
    clock: Callable[[], float] = time.time
    _buckets: dict[str, _Bucket] = field(default_factory=dict[str, _Bucket])

    def __post_init__(self) -> None:
        now = self.clock()
        for name, per_minute in (
            ("requests", self.requests_per_minute),
            ("tokens", self.tokens_per_minute),
        ):
            self._buckets[name] = _Bucket(per_minute, per_minute / 60, per_minute, now)

    def give_back(self, tokens: int) -> None:
        """Return what ``take`` took for a call no attempt of which reached OpenAI."""
        self._buckets["requests"].level = min(
            self._buckets["requests"].capacity, self._buckets["requests"].level + 1
        )
        self._buckets["tokens"].level = min(
            self._buckets["tokens"].capacity, self._buckets["tokens"].level + tokens
        )

    def take(self, tokens: int) -> bool:
        now = self.clock()
        for bucket in self._buckets.values():
            bucket.level = min(bucket.capacity, bucket.level + (now - bucket.at) * bucket.per_s)
            bucket.at = now
        wanted = {"requests": 1.0, "tokens": float(tokens)}
        if any(self._buckets[name].level < amount for name, amount in wanted.items()):
            return False
        for name, amount in wanted.items():
            self._buckets[name].level -= amount
        return True


class SpendLedger(Protocol):
    """Tokens spent per UTC day, shared by every instance that embeds (core-api and the
    ingest worker keep it in ``ops.embedding_spend``)."""

    async def spent(self, day: date) -> int: ...

    async def add(self, day: date, tokens: int) -> None: ...


@dataclass
class InMemorySpendLedger:
    """A ledger of one process, for tests and tools."""

    days: dict[date, int] = field(default_factory=dict[date, int])

    async def spent(self, day: date) -> int:
        return self.days.get(day, 0)

    async def add(self, day: date, tokens: int) -> None:
        self.days[day] = self.days.get(day, 0) + tokens


@dataclass
class PostgresSpendLedger:
    """``ops.embedding_spend``, one row per UTC day, written as ``role`` (``kosha_app`` or
    ``kosha_ingest``). ``add`` is a single upsert, so concurrent instances never lose spend."""

    connect: Callable[[], AbstractAsyncContextManager[psycopg.AsyncConnection[Any]]]
    role: str

    async def spent(self, day: date) -> int:
        async with self.connect() as conn, conn.transaction():
            await conn.execute(
                "SELECT set_config('role', %s, true), set_config('statement_timeout', '1s', true)",
                [self.role],
            )
            # A tuple row whatever the connection's own row factory (core-api's is dicts).
            cursor = conn.cursor(row_factory=tuple_row)
            await cursor.execute("SELECT tokens FROM ops.embedding_spend WHERE day = %s", [day])
            row = await cursor.fetchone()
        return 0 if row is None else int(row[0])

    async def add(self, day: date, tokens: int) -> None:
        async with self.connect() as conn, conn.transaction():
            await conn.execute(
                "SELECT set_config('role', %s, true), set_config('statement_timeout', '1s', true)",
                [self.role],
            )
            await conn.execute("SELECT ops.add_embedding_spend(%s, %s)", [day, tokens])


@dataclass
class DailySpendCap:
    """At most ``tokens_per_day`` embedded per UTC day, across every instance."""

    ledger: SpendLedger
    tokens_per_day: int

    async def allows(self, day: date, tokens: int) -> bool:
        return await self.ledger.spent(day) + tokens <= self.tokens_per_day

    async def record(self, day: date, tokens: int) -> None:
        await self.ledger.add(day, tokens)


class _Vector(BaseModel):
    model_config = ConfigDict(extra="ignore", frozen=True, hide_input_in_errors=True)

    index: int
    embedding: list[float]


class _Usage(BaseModel):
    model_config = ConfigDict(extra="ignore", frozen=True)

    total_tokens: int = Field(ge=0)


class _Answer(BaseModel):
    """What OpenAI sends, bounded: fields the client does not use are ignored."""

    model_config = ConfigDict(extra="ignore", frozen=True, hide_input_in_errors=True)

    data: list[_Vector]
    usage: _Usage


class _Throttled(Exception):  # noqa: N818 (carries a 429 through the policy)
    def __init__(self, retry_after_s: float | None) -> None:
        super().__init__("throttled by OpenAI")
        self.retry_after_s = retry_after_s


class _Failed(Exception):  # noqa: N818 (carries a failed answer through the policy)
    def __init__(self, message: str, *, retry: bool) -> None:
        super().__init__(message)
        self.retry = retry


def counts_as_failure(exc: Exception) -> bool:
    """What tells the breaker OpenAI is unwell: no answer, a server error, or throttling.
    A refusal of our own request (4xx) says nothing about OpenAI's health."""
    if isinstance(exc, _Failed):
        return exc.retry
    return isinstance(exc, _Throttled | AttemptTimeout | httpx.TransportError)


def _classify(exc: Exception) -> Retry | None:
    match exc:
        case _Throttled(retry_after_s=after):
            return Retry(after_s=after)
        case _Failed(retry=True) | AttemptTimeout() | httpx.TransportError():
            return Retry()
        case _:
            return None


MAX_RETRY_AFTER_S = 30.0
"""The longest OpenAI's ``Retry-After`` is honoured, in either of its forms."""


def retry_after_s(response: httpx.Response) -> float | None:
    """The wait a 429 names, as seconds or as an HTTP date, at most ``MAX_RETRY_AFTER_S``."""
    value = response.headers.get("retry-after")
    if value is None:
        return None
    try:
        seconds = float(value)
    except ValueError:
        try:
            seconds = parsedate_to_datetime(value).timestamp() - time.time()
        except (TypeError, ValueError):
            return None
    return min(max(seconds, 0.0), MAX_RETRY_AFTER_S)


def embedder_policy(
    *,
    clock: Callable[[], float] = time.time,
    sleep: Callable[[float], Awaitable[None]] | None = None,
    attempts: int = 2,
    attempt_cap_s: float = 10.0,
    bulkhead: int = 4,
    breaker_window: int = 10,
    breaker_failure_threshold: float = 0.5,
    breaker_open_for_s: float = 30.0,
) -> Policy:
    """The policy toward OpenAI: four calls at a time, two attempts of at most 10 s, and a
    breaker that opens for 30 s when half of the last ten calls failed."""
    retrier = (
        Retrier(max_attempts=attempts, attempt_cap_s=attempt_cap_s)
        if sleep is None
        else Retrier(max_attempts=attempts, attempt_cap_s=attempt_cap_s, sleep=sleep)
    )
    return Policy(
        bulkhead=Bulkhead(OPENAI, limit=bulkhead),
        breaker=CircuitBreaker(
            OPENAI,
            window=breaker_window,
            failure_threshold=breaker_failure_threshold,
            open_for_s=breaker_open_for_s,
            clock=clock,
            is_failure=counts_as_failure,
        ),
        retrier=retrier,
    )


@dataclass
class Embedder:
    http: httpx.AsyncClient
    """Its ``base_url`` ends in ``/v1``: OpenAI's, or the local simulator's."""
    api_key: str = field(repr=False)
    policy: Policy
    limiter: RequestLimiter
    spend: DailySpendCap
    model: str = MODEL
    dimensions: int = DIMENSIONS
    clock: Callable[[], float] = time.time

    async def embed(
        self, texts: Sequence[str], *, deadline: Deadline | None = None
    ) -> list[list[float]]:
        """One vector per text, in order, ``BATCH`` texts per request."""
        vectors: list[list[float]] = []
        for start in range(0, len(texts), BATCH):
            vectors += await self._batch(texts[start : start + BATCH], deadline)
        return vectors

    async def _batch(self, texts: Sequence[str], deadline: Deadline | None) -> list[list[float]]:
        # An open breaker is answered first: no ledger read, no quota taken (resilience §6).
        if self.policy.breaker.state in (BreakerState.OPEN, BreakerState.FORCED_OPEN):
            raise EmbeddingsUnavailable("circuit_open")
        day = datetime.fromtimestamp(self.clock(), UTC).date()
        estimate = sum(token_estimate(text) for text in texts)
        try:
            allowed = await self.spend.allows(day, estimate)
        except Exception as exc:  # an unreadable ledger fails closed: no call, degrade
            # "failed", not "spend_cap": the cap may not be spent, so no waiting for midnight.
            raise EmbeddingsUnavailable("failed", "the spend ledger cannot be read") from exc
        if not allowed:
            raise EmbeddingsUnavailable("spend_cap", f"the {day} cap is reached")
        if not self.limiter.take(estimate):
            raise EmbeddingsUnavailable("rate_limited", "the per-minute quota is spent")
        try:
            answer = await self.policy.execute(
                lambda: self._attempt(texts), classify=_classify, deadline=deadline
            )
        except CircuitOpen as exc:
            self.limiter.give_back(estimate)
            raise EmbeddingsUnavailable("circuit_open") from exc
        except BulkheadFull as exc:
            self.limiter.give_back(estimate)
            raise EmbeddingsUnavailable("rate_limited", "every slot is in use") from exc
        except DeadlineExceeded as exc:
            raise EmbeddingsUnavailable("deadline") from exc
        except _Failed as exc:  # our own message: the status code, nothing of the request
            raise EmbeddingsUnavailable("failed", f"{type(exc).__name__}: {exc}") from exc
        except (_Throttled, AttemptTimeout, httpx.HTTPError) as exc:
            # Named by kind only, and not chained: httpx quotes an offending header, the key
            # with it, and a chained cause would print it in any traceback.
            raise EmbeddingsUnavailable("failed", type(exc).__name__) from None
        try:
            await self.spend.record(day, answer.usage.total_tokens)
        except Exception:  # the vectors are paid for: keep them, and say the count is short
            logger.warning("embedding spend of %d tokens not recorded", answer.usage.total_tokens)
        return self._vectors(answer, len(texts))

    def _vectors(self, answer: _Answer, count: int) -> list[list[float]]:
        """The vectors in input order, refused unless there is exactly one per input, of the
        right length, with every value a finite number."""
        indexes = sorted(vector.index for vector in answer.data)
        if indexes != list(range(count)):
            detail = "duplicate or missing indexes" if len(indexes) == count else "wrong count"
            raise EmbeddingsUnavailable("failed", f"the answer has {detail}")
        ordered = sorted(answer.data, key=lambda vector: vector.index)
        for vector in ordered:
            if len(vector.embedding) != self.dimensions:
                raise EmbeddingsUnavailable("failed", "a vector has the wrong length")
            if not all(math.isfinite(value) for value in vector.embedding):
                raise EmbeddingsUnavailable("failed", "a vector holds a value that is not finite")
        return [vector.embedding for vector in ordered]

    async def _attempt(self, texts: Sequence[str]) -> _Answer:
        response = await self.http.post(
            "embeddings",
            headers={"Authorization": f"Bearer {self.api_key}"},
            json={
                "input": list(texts),
                "model": self.model,
                "dimensions": self.dimensions,
                "encoding_format": "float",
            },
        )
        if response.status_code == HTTPStatus.TOO_MANY_REQUESTS:
            raise _Throttled(retry_after_s(response))
        if response.status_code >= HTTPStatus.INTERNAL_SERVER_ERROR:
            msg = f"OpenAI answered {response.status_code}"
            raise _Failed(msg, retry=True)
        if response.status_code != HTTPStatus.OK:
            msg = f"OpenAI refused the request ({response.status_code})"
            raise _Failed(msg, retry=False)
        try:
            return _Answer.model_validate_json(response.content)
        except ValidationError as exc:
            msg = "OpenAI's answer is not an embeddings list"
            raise _Failed(msg, retry=False) from exc
