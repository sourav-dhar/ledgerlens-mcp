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
    key = settings.openai_api_key.get_secret_value() if settings.openai_api_key else "unset"
    return Embedder(
        http=http,
        api_key=key,
        policy=embedder_policy(attempts=2, attempt_cap_s=2.0, bulkhead=8),  # resilience §1
        limiter=RequestLimiter(
            requests_per_minute=settings.embedding_requests_per_minute,
            tokens_per_minute=settings.embedding_tokens_per_minute,
        ),
        spend=DailySpendCap(
            PostgresSpendLedger(connect=database.connection, role=settings.db_role),
            settings.embedding_tokens_per_day,
        ),
    )
