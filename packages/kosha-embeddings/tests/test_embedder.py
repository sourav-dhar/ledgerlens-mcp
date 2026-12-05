"""The embeddings client, against a fake OpenAI served by ``httpx.MockTransport``.

Each refusal happens before a request is sent, and says why, so a caller can fall back to
full-text search and report the reason (resilience LLD §8).
"""

import json
from dataclasses import dataclass, field
from datetime import UTC, datetime, timedelta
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
