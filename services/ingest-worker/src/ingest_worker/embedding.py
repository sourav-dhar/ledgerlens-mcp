"""The ingest worker's side of embeddings: one vector per chunk, through ``kosha_embeddings``.

The worker is synchronous and the client is async, so each document's chunks are embedded in
an event loop of their own; the breaker and the limiter live across documents, so OpenAI's
health and the per-minute quota are remembered between them. Spend is recorded in
``ops.embedding_spend`` as ``kosha_ingest``. ``EmbeddingsUnavailable`` reaches the consumer
as a transient failure, so an OpenAI outage or rate limit is waited out by the queue's backoff.
"""

import asyncio
from collections.abc import AsyncGenerator
from contextlib import asynccontextmanager
from dataclasses import dataclass, field

import httpx
import psycopg

from ingest_worker.prepare import PreparedDocument
from ingest_worker.settings import CONNECT_TIMEOUT_S, MissingSettings, WorkerSettings
from kosha_embeddings import (
    DailySpendCap,
    Embedder,
    PostgresSpendLedger,
    RequestLimiter,
    embedder_policy,
    passage_input,
)
from kosha_resilience import Deadline, Policy

ROLE = "kosha_ingest"


@dataclass
class ChunkEmbedder:
    base_url: str
    api_key: str = field(repr=False)
    database_url: str = field(repr=False)
    tokens_per_day: int
    requests_per_minute: int = 500
    tokens_per_minute: int = 1_000_000
    policy: Policy = field(default_factory=embedder_policy)
    limiter: RequestLimiter | None = None
    transport: httpx.AsyncBaseTransport | None = None
    """For tests: answer from an app in-process instead of over the network."""

    def __post_init__(self) -> None:
        if self.limiter is None:
            self.limiter = RequestLimiter(
                requests_per_minute=self.requests_per_minute,
                tokens_per_minute=self.tokens_per_minute,
            )

    def __call__(
        self, prepared: PreparedDocument, deadline_s: float | None = None
    ) -> list[list[float]]:
        """One vector per chunk, within ``deadline_s`` if given (what the invocation has
        left); running out of it is ``EmbeddingsUnavailable("deadline")``."""
        texts = [
            passage_input(prepared.document.title, chunk.section_path, chunk.content)
            for chunk in prepared.chunks
        ]
        deadline = None if deadline_s is None else Deadline.after(deadline_s)
        return asyncio.run(self._embed(texts, deadline))

    async def _embed(self, texts: list[str], deadline: Deadline | None) -> list[list[float]]:
        @asynccontextmanager
        async def connect() -> AsyncGenerator[psycopg.AsyncConnection]:
            async with await psycopg.AsyncConnection.connect(
                self.database_url, connect_timeout=CONNECT_TIMEOUT_S
            ) as conn:
                yield conn

        assert self.limiter is not None  # noqa: S101 (set in __post_init__)
        async with httpx.AsyncClient(
            base_url=self.base_url, timeout=30, transport=self.transport
        ) as http:
            embedder = Embedder(
                http=http,
                api_key=self.api_key,
                policy=self.policy,
                limiter=self.limiter,
                spend=DailySpendCap(
                    PostgresSpendLedger(connect=connect, role=ROLE), self.tokens_per_day
                ),
            )
            return await embedder.embed(texts, deadline=deadline)


def from_settings(settings: WorkerSettings, database_url: str) -> ChunkEmbedder | None:
    """The embedder the settings describe, or ``None`` when no embeddings endpoint is set."""
    if not settings.embeddings_base_url:
        return None
    if settings.openai_api_key is None:
        msg = "EMBEDDINGS_BASE_URL is set but OPENAI_API_KEY is not"
        raise MissingSettings(msg)
    return ChunkEmbedder(
        base_url=settings.embeddings_base_url,
        api_key=settings.openai_api_key.get_secret_value().strip(),
        database_url=database_url,
        tokens_per_day=settings.embedding_tokens_per_day,
    )
