"""The query side of embeddings: one vector per search, or a reason to fall back.

core-api embeds the search text itself (HLD §188) through ``kosha_embeddings``: its own
breaker and limiter, and the daily spend cap shared with the ingest worker in
``ops.embedding_spend``, written as ``kosha_app``. The request's deadline bounds the call,
so a short budget is spent on full text instead (ADR 0020).
"""

from collections.abc import Sequence
from typing import Protocol

import httpx

from core_api.db import Database
from core_api.settings import Settings
from kosha_embeddings import (
    DailySpendCap,
    Embedder,
    PostgresSpendLedger,
    RequestLimiter,
    embedder_policy,
)
from kosha_resilience import Deadline


class QueryEmbedder(Protocol):
    async def embed(
        self, texts: Sequence[str], *, deadline: Deadline | None = None
    ) -> list[list[float]]: ...


def build(settings: Settings, database: Database, http: httpx.AsyncClient) -> Embedder:
    if settings.openai_api_key is None:  # refused by Settings; kept for the type checker
        msg = "OPENAI_API_KEY is not set"
        raise ValueError(msg)
    return Embedder(
        http=http,
        api_key=settings.openai_api_key.get_secret_value().strip(),
        # One attempt, no retries and so no waiting out a Retry-After: a query that cannot be
        # embedded promptly is searched by words instead (resilience LLD §1, §6).
        policy=embedder_policy(
            attempts=1, attempt_cap_s=settings.embedding_attempt_cap_s, bulkhead=8
        ),
        limiter=RequestLimiter(
            requests_per_minute=settings.embedding_requests_per_minute,
            tokens_per_minute=settings.embedding_tokens_per_minute,
        ),
        spend=DailySpendCap(
            PostgresSpendLedger(connect=database.connection, role=settings.db_role),
            settings.embedding_tokens_per_day,
        ),
    )
