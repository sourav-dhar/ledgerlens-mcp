"""The embeddings client, against a fake OpenAI served by ``httpx.MockTransport``.

Each refusal happens before a request is sent, and says why, so a caller can fall back to
full-text search and report the reason (resilience LLD §8).
"""

import json
import traceback
from dataclasses import dataclass, field
from datetime import UTC, date, datetime, timedelta
from typing import Any

import httpx
import pytest

from kosha_embeddings import (
    DailySpendCap,
    Embedder,
    EmbeddingsUnavailable,
    InMemorySpendLedger,
    RequestLimiter,
    embedder_policy,
    retry_after_s,
)
from kosha_resilience import Deadline

pytestmark = pytest.mark.anyio

DIMENSIONS = 4


@dataclass
class FakeOpenAI:
    """Answers ``/v1/embeddings`` with a vector per input whose first value is its index,
    in reverse order (the API does not promise order), or with the queued failures first."""

    failures: list[httpx.Response] = field(default_factory=list[httpx.Response])
    requests: list[dict[str, Any]] = field(default_factory=list[dict[str, Any]])
    headers: list[httpx.Headers] = field(default_factory=list[httpx.Headers])

    def __call__(self, request: httpx.Request) -> httpx.Response:
        body: dict[str, Any] = json.loads(request.content)
        self.requests.append(body)
        self.headers.append(request.headers)
        if self.failures:
            return self.failures.pop(0)
        inputs: list[str] = body["input"]
        data = [
            {"object": "embedding", "index": i, "embedding": [float(i), 0.0, 0.0, 1.0]}
            for i in range(len(inputs))
        ]
        tokens = sum(len(text) // 4 + 1 for text in inputs)
        return httpx.Response(
            200,
            json={
                "object": "list",
                "data": list(reversed(data)),
                "model": body["model"],
                "usage": {"prompt_tokens": tokens, "total_tokens": tokens},
            },
        )


@dataclass
class Clock:
    now: datetime = datetime(2026, 12, 6, 9, 0, tzinfo=UTC)

    def __call__(self) -> float:
        return self.now.timestamp()


@dataclass
class Slept:
    waits: list[float] = field(default_factory=list[float])

    async def __call__(self, seconds: float) -> None:
        self.waits.append(seconds)


@pytest.fixture
def openai() -> FakeOpenAI:
    return FakeOpenAI()


@pytest.fixture
def clock() -> Clock:
    return Clock()


@pytest.fixture
def slept() -> Slept:
    return Slept()


def _embedder(
    openai: FakeOpenAI,
    clock: Clock,
    slept: Slept,
    *,
    limiter: RequestLimiter | None = None,
    spend: DailySpendCap | None = None,
) -> Embedder:
    return Embedder(
        http=httpx.AsyncClient(
            transport=httpx.MockTransport(openai), base_url="https://openai.test/v1"
        ),
        api_key="sk-test-not-a-key",
        policy=embedder_policy(clock=clock, sleep=slept),
        limiter=limiter or RequestLimiter(requests_per_minute=600, tokens_per_minute=1_000_000),
        spend=spend or DailySpendCap(InMemorySpendLedger(), tokens_per_day=10_000_000),
        dimensions=DIMENSIONS,
        clock=clock,
    )


async def test_vectors_come_back_in_the_order_of_the_inputs(
    openai: FakeOpenAI, clock: Clock, slept: Slept
) -> None:
    vectors = await _embedder(openai, clock, slept).embed(["first", "second", "third"])

    assert [v[0] for v in vectors] == [0.0, 1.0, 2.0]
    [request] = openai.requests
    assert (request["model"], request["dimensions"]) == ("text-embedding-3-large", DIMENSIONS)
    assert openai.headers[0]["authorization"] == "Bearer sk-test-not-a-key"


async def test_inputs_are_sent_in_batches_of_sixty_four(
    openai: FakeOpenAI, clock: Clock, slept: Slept
) -> None:
    vectors = await _embedder(openai, clock, slept).embed([f"chunk {n}" for n in range(130)])

    assert [len(r["input"]) for r in openai.requests] == [64, 64, 2]
    assert len(vectors) == 130


async def test_a_429_is_retried_after_the_wait_it_names(
    openai: FakeOpenAI, clock: Clock, slept: Slept
) -> None:
    openai.failures.append(httpx.Response(429, headers={"Retry-After": "2"}))

    await _embedder(openai, clock, slept).embed(["query"])

    assert len(openai.requests) == 2
    assert slept.waits == [2.0]


async def test_after_repeated_failures_the_breaker_answers_without_calling(
    openai: FakeOpenAI, clock: Clock, slept: Slept
) -> None:
    embedder = _embedder(openai, clock, slept)
    openai.failures.extend(httpx.Response(500) for _ in range(100))
    for _ in range(10):
        with pytest.raises(EmbeddingsUnavailable):
            await embedder.embed(["query"])
    sent = len(openai.requests)

    with pytest.raises(EmbeddingsUnavailable) as refused:
        await embedder.embed(["query"])

    assert refused.value.reason == "circuit_open"
    assert len(openai.requests) == sent


@pytest.mark.parametrize(
    ("limiter", "texts"),
    [
        pytest.param(
            RequestLimiter(requests_per_minute=1, tokens_per_minute=1_000_000),
            [["one"], ["two"]],
            id="requests per minute",
        ),
        pytest.param(
            RequestLimiter(requests_per_minute=600, tokens_per_minute=100),
            [["x" * 200], ["x" * 300]],
            id="tokens per minute",
        ),
    ],
)
async def test_the_rate_limiter_refuses_before_the_account_s_limits_are_reached(
    openai: FakeOpenAI,
    clock: Clock,
    slept: Slept,
    limiter: RequestLimiter,
    texts: list[list[str]],
) -> None:
    embedder = _embedder(openai, clock, slept, limiter=limiter)
    await embedder.embed(texts[0])

    with pytest.raises(EmbeddingsUnavailable) as refused:
        await embedder.embed(texts[1])

    assert refused.value.reason == "rate_limited"
    assert len(openai.requests) == 1


async def test_the_daily_spend_cap_refuses_until_the_next_utc_day(
    openai: FakeOpenAI, clock: Clock, slept: Slept
) -> None:
    spend = DailySpendCap(InMemorySpendLedger(), tokens_per_day=60)
    embedder = _embedder(openai, clock, slept, spend=spend)
    await embedder.embed(["x" * 200])  # 51 tokens by the fake's count

    with pytest.raises(EmbeddingsUnavailable) as refused:
        await embedder.embed(["x" * 200])
    clock.now += timedelta(days=1)
    await embedder.embed(["x" * 200])

    assert refused.value.reason == "spend_cap"
    assert len(openai.requests) == 2


async def test_a_budget_too_short_to_call_is_refused_as_a_deadline(
    openai: FakeOpenAI, clock: Clock, slept: Slept
) -> None:
    deadline = Deadline.after(0.1, clock=clock)

    with pytest.raises(EmbeddingsUnavailable) as refused:
        await _embedder(openai, clock, slept).embed(["query"], deadline=deadline)

    assert refused.value.reason == "deadline"
    assert openai.requests == []


async def test_an_open_breaker_is_answered_before_the_quota_or_the_cap(
    openai: FakeOpenAI, clock: Clock, slept: Slept
) -> None:
    limiter = RequestLimiter(requests_per_minute=12, tokens_per_minute=1_000_000)
    ledger = InMemorySpendLedger()
    embedder = _embedder(openai, clock, slept, limiter=limiter, spend=DailySpendCap(ledger, 10**9))
    openai.failures.extend(httpx.Response(500) for _ in range(20))
    for _ in range(10):
        with pytest.raises(EmbeddingsUnavailable):
            await embedder.embed(["query"])
    spent = dict(ledger.days)

    with pytest.raises(EmbeddingsUnavailable, match="circuit_open"):
        await embedder.embed(["query"])

    assert ledger.days == spent
    # 12 a minute, 10 used: the refused call took none, so exactly two are left.
    assert [limiter.take(1), limiter.take(1), limiter.take(1)] == [True, True, False]


async def test_a_query_policy_does_not_wait_out_a_retry_after(
    openai: FakeOpenAI, clock: Clock, slept: Slept
) -> None:
    embedder = _embedder(openai, clock, slept)
    embedder.policy = embedder_policy(attempts=1, attempt_cap_s=0.8, sleep=slept)
    openai.failures.append(httpx.Response(429, headers={"Retry-After": "4"}))

    with pytest.raises(EmbeddingsUnavailable, match="failed"):
        await embedder.embed(["query"])

    assert slept.waits == []
    assert len(openai.requests) == 1


@pytest.mark.parametrize(
    ("answer", "reason"),
    [
        pytest.param(
            {"data": [{"index": 0, "embedding": [1.0] * 4}] * 2, "usage": {"total_tokens": 1}},
            "duplicate",
            id="the same index twice",
        ),
        pytest.param(
            '{"data": [{"index": 0, "embedding": [NaN, 0, 0, 0]}], "usage": {"total_tokens": 1}}',
            "finite|OpenAI",
            id="a value that is not a number",
        ),
        pytest.param(
            {"data": [{"index": 0, "embedding": [1.0] * 4}], "usage": {"total_tokens": -5}},
            "OpenAI",
            id="negative usage",
        ),
    ],
)
async def test_an_answer_that_does_not_fit_the_request_is_refused(
    openai: FakeOpenAI, clock: Clock, slept: Slept, answer: dict[str, Any] | str, reason: str
) -> None:
    raw = answer if isinstance(answer, str) else json.dumps(answer)
    openai.failures.append(httpx.Response(200, content=raw.encode()))
    texts = ["one", "two"] if "duplicate" in reason else ["one"]

    with pytest.raises(EmbeddingsUnavailable, match=reason):
        await _embedder(openai, clock, slept).embed(texts)


async def test_a_refusal_of_our_request_is_named_and_does_not_open_the_breaker(
    openai: FakeOpenAI, clock: Clock, slept: Slept
) -> None:
    embedder = _embedder(openai, clock, slept)
    openai.failures.extend(httpx.Response(401) for _ in range(12))
    for _ in range(11):
        with pytest.raises(EmbeddingsUnavailable, match="401"):
            await embedder.embed(["query"])

    with pytest.raises(EmbeddingsUnavailable, match="401"):  # still asked: not a health signal
        await embedder.embed(["query"])


async def test_a_spend_ledger_that_cannot_be_read_degrades_instead_of_failing(
    openai: FakeOpenAI, clock: Clock, slept: Slept
) -> None:
    class Broken(InMemorySpendLedger):
        async def spent(self, day: date) -> int:
            del day
            raise ConnectionError("ledger unreachable")

    spend = DailySpendCap(Broken(), tokens_per_day=10**9)

    with pytest.raises(EmbeddingsUnavailable, match="ledger") as refused:
        await _embedder(openai, clock, slept, spend=spend).embed(["query"])
    assert refused.value.reason == "failed"  # not a spent cap: nothing to wait a day for
    assert openai.requests == []


async def test_spend_that_cannot_be_recorded_does_not_lose_the_vectors(
    openai: FakeOpenAI, clock: Clock, slept: Slept
) -> None:
    class WriteOnlyBroken(InMemorySpendLedger):
        async def add(self, day: date, tokens: int) -> None:
            del day, tokens
            raise ConnectionError("ledger unreachable")

    spend = DailySpendCap(WriteOnlyBroken(), tokens_per_day=10**9)

    vectors = await _embedder(openai, clock, slept, spend=spend).embed(["query"])

    assert len(vectors) == 1


def test_a_retry_after_date_is_capped_like_a_number() -> None:
    far = (datetime.now(UTC) + timedelta(hours=2)).strftime("%a, %d %b %Y %H:%M:%S GMT")

    assert retry_after_s(httpx.Response(429, headers={"Retry-After": far})) == 30.0


def test_the_api_key_never_appears_in_a_repr(
    openai: FakeOpenAI, clock: Clock, slept: Slept
) -> None:
    assert "sk-test-not-a-key" not in repr(_embedder(openai, clock, slept))


async def test_a_transport_error_never_carries_the_key_into_the_refusal(
    clock: Clock, slept: Slept
) -> None:
    def refuse(request: httpx.Request) -> httpx.Response:
        # httpx quotes the offending header when it refuses one, key and all.
        raise httpx.LocalProtocolError(f"Illegal header value {request.headers['authorization']!r}")

    embedder = Embedder(
        http=httpx.AsyncClient(transport=httpx.MockTransport(refuse), base_url="https://o.test/v1"),
        api_key="sk-test-not-a-key",
        policy=embedder_policy(clock=clock, sleep=slept),
        limiter=RequestLimiter(requests_per_minute=600, tokens_per_minute=1_000_000),
        spend=DailySpendCap(InMemorySpendLedger(), tokens_per_day=10_000_000),
        dimensions=DIMENSIONS,
        clock=clock,
    )

    with pytest.raises(EmbeddingsUnavailable) as refused:
        await embedder.embed(["query"])

    printed = "".join(traceback.format_exception(refused.value))  # as a log would print it
    assert "sk-test-not-a-key" not in printed
    assert "LocalProtocolError" in str(refused.value)
