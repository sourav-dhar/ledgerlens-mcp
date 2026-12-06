"""Hybrid search: full-text and vector candidates fused by reciprocal rank (RAG LLD §2), and
full text alone, marked degraded, when no query vector can be had (resilience LLD §8).

The documents here are in the marketing department, which no other test writes, and their
vectors point along an axis no other test uses, so the ranks below are this test's own.
"""

import time
from collections.abc import AsyncGenerator, Iterator, Sequence
from contextlib import asynccontextmanager
from typing import Any, Literal

import db_rows as rows
import psycopg
import pytest
from httpx import ASGITransport, AsyncClient
from psycopg.types.json import Jsonb
from signed import SignedAs

from core_api.app import create_app
from core_api.db.database import Database
from core_api.db.rls import Caller
from core_api.repositories.kb import KbRepository
from core_api.settings import Settings
from kosha_domain.vocabulary import Classification, Department
from kosha_embeddings import EmbeddingsUnavailable
from kosha_resilience import Deadline

pytestmark = [pytest.mark.integration, pytest.mark.anyio]

AXIS = 7


def _vector(**weights: float) -> str:
    values = [0.0] * 1024
    for axis, weight in weights.items():
        values[int(axis.removeprefix("a"))] = weight
    return "[" + ",".join(str(v) for v in values) + "]"


class FixedQuery:
    """A query embedder that answers with one vector, or refuses, and notes its deadline."""

    def __init__(self, refusal: Exception | None = None) -> None:
        self.refusal = refusal
        self.asked: list[str] = []
        self.deadlines: list[Deadline | None] = []

    async def embed(
        self, texts: Sequence[str], *, deadline: Deadline | None = None
    ) -> list[list[float]]:
        self.deadlines.append(deadline)
        self.asked += texts
        if self.refusal is not None:
            raise self.refusal
        unit = [0.0] * 1024
        unit[AXIS] = 1.0
        return [unit for _ in texts]


@asynccontextmanager
async def _client(settings: Settings, embedder: FixedQuery | None) -> AsyncGenerator[AsyncClient]:
    app = create_app(settings, query_embedder=embedder)
    async with (
        app.router.lifespan_context(app),
        AsyncClient(
            transport=ASGITransport(app=app),
            base_url="http://test",
            auth=SignedAs("analyst-3", "confidential"),
        ) as client,
    ):
        yield client


@pytest.fixture(scope="module")
def marketing(api_database_url: str) -> Iterator[dict[str, str]]:
    """Three documents: one both searches find, one only words find, one only meaning finds.
    Written once for the module and removed after it, so no other test sees them."""
    codes: dict[str, str] = {}
    doc_ids: list[str] = []
    with psycopg.connect(api_database_url, autocommit=True) as db:
        for name, content, vector in (
            ("both", "Rambutan rambutan offers need approval.", _vector(a7=1.0)),
            ("text", "Rambutan offers need a second look.", _vector(a3=1.0)),
            ("vector", "Seasonal fruit promotions need sign-off.", _vector(a7=1.0, a4=0.2)),
        ):
            doc_id = rows.document(db, department="marketing", title=f"Offer {name}")
            rows.chunk(
                db,
                doc_id,
                "internal",
                content=content,
                embedding=vector,
                metadata=Jsonb({"injection_suspect": name == "vector"}),
            )
            [(code,)] = db.execute(
                "SELECT doc_code FROM kb.documents WHERE doc_id = %s", [doc_id]
            ).fetchall()
            codes[name] = str(code)
            doc_ids.append(doc_id)
        yield codes
        db.execute("DELETE FROM kb.chunks WHERE doc_id = ANY(%s)", [doc_ids])
        db.execute("DELETE FROM kb.documents WHERE doc_id = ANY(%s)", [doc_ids])


async def _search(client: AsyncClient, q: str) -> dict[str, Any]:
    response = await client.get("/v1/kb/search", params={"q": q, "department": "marketing"})
    assert response.status_code == 200, response.text
    return response.json()


async def test_both_lists_are_fused_by_reciprocal_rank(
    api_settings: Settings, marketing: dict[str, str]
) -> None:
    embedder = FixedQuery()
    async with _client(api_settings, embedder) as client:
        body = await _search(client, "rambutan")

    assert (body["retrieval"], body["degraded"]) == ("hybrid", False)
    assert embedder.asked == ["rambutan"]
    found = [(str(r["doc_code"]), round(float(r["score"]), 5)) for r in body["results"]]
    # k = 60. "both" is first in both lists; "text" second by words and third by meaning;
    # "vector" second by meaning and absent from the words.
    assert [r["injection_suspect"] for r in body["results"]] == [False, False, True]
    assert found == [
        (marketing["both"], round(1 / 61 + 1 / 61, 5)),
        (marketing["text"], round(1 / 62 + 1 / 63, 5)),
        (marketing["vector"], round(1 / 62, 5)),
    ]


async def test_without_a_query_vector_search_is_full_text_and_says_so(
    api_settings: Settings, marketing: dict[str, str]
) -> None:
    embedder = FixedQuery(EmbeddingsUnavailable("circuit_open"))
    async with _client(api_settings, embedder) as client:
        body = await _search(client, "rambutan")

    assert (body["retrieval"], body["degraded"], body["degraded_reason"]) == (
        "full_text",
        True,
        "embeddings_unavailable",
    )
    assert [r["doc_code"] for r in body["results"]] == [marketing["both"], marketing["text"]]


async def test_with_no_embedder_configured_search_is_full_text_and_not_degraded(
    api_settings: Settings, marketing: dict[str, str]
) -> None:
    async with _client(api_settings, None) as client:
        body = await _search(client, "rambutan")

    assert (body["retrieval"], body["degraded"]) == ("full_text", False)
    assert marketing["vector"] not in [r["doc_code"] for r in body["results"]]


async def _search_by(client: AsyncClient, q: str, deadline_ms: int) -> dict[str, Any]:
    response = await client.get(
        "/v1/kb/search",
        params={"q": q, "department": "marketing"},
        headers={"X-Request-Deadline": str(deadline_ms)},
    )
    assert response.status_code == 200, response.text
    return response.json()


async def test_the_query_is_embedded_within_the_request_s_budget_less_the_search_s_share(
    api_settings: Settings, marketing: dict[str, str]
) -> None:
    del marketing
    embedder = FixedQuery()
    ends_ms = round(time.time() * 1000) + 3_000
    async with _client(api_settings, embedder) as client:
        await _search_by(client, "rambutan", ends_ms)

    [deadline] = embedder.deadlines
    assert deadline is not None
    assert deadline.at <= ends_ms / 1000 - api_settings.embedding_search_reserve_s + 0.001


async def test_a_budget_too_short_for_both_searches_by_words_without_asking(
    api_settings: Settings, marketing: dict[str, str]
) -> None:
    embedder = FixedQuery()
    async with _client(api_settings, embedder) as client:
        body = await _search_by(client, "rambutan", round(time.time() * 1000) + 600)

    assert embedder.asked == []
    assert (body["retrieval"], body["degraded"]) == ("full_text", True)
    assert [r["doc_code"] for r in body["results"]] == [marketing["both"], marketing["text"]]


async def test_an_embedder_that_breaks_unexpectedly_still_degrades(
    api_settings: Settings, marketing: dict[str, str]
) -> None:
    del marketing
    async with _client(api_settings, FixedQuery(RuntimeError("bug"))) as client:
        body = await _search(client, "rambutan")

    assert (body["retrieval"], body["degraded"]) == ("full_text", True)


@pytest.mark.parametrize(
    ("mode", "expected"),
    [
        # By meaning alone: "both" (a7), then "vector" (a7 tilted to a4), then "text" (a3).
        pytest.param(
            "vector",
            [("both", 1 / 61), ("vector", 1 / 62), ("text", 1 / 63)],
            id="vector",
        ),
        # By words alone: "both" mentions rambutan twice, "text" once; "vector" not at all.
        pytest.param("full_text", [("both", 1 / 61), ("text", 1 / 62)], id="full_text"),
    ],
)
async def test_one_half_of_the_fusion_can_rank_alone_for_an_ablation(
    api_settings: Settings,
    marketing: dict[str, str],
    mode: Literal["vector", "full_text"],
    expected: list[tuple[str, float]],
) -> None:
    vector = [0.0] * 1024
    vector[AXIS] = 1.0
    database = Database.from_settings(api_settings)
    await database.open()
    try:
        async with database.unit_of_work(
            Caller("eval-runner", Classification.CONFIDENTIAL), read_only=True
        ) as conn:
            hits = await KbRepository(conn).hybrid_search(
                "rambutan",
                vector,
                departments=(Department.MARKETING,),
                limit=10,
                rrf_k=60,
                mode=mode,
            )
    finally:
        await database.close()

    assert [(h.doc_code, round(h.score, 5)) for h in hits] == [
        (marketing[name], round(score, 5)) for name, score in expected
    ]
