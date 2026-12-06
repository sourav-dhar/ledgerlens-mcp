"""Ablations rank every question by one half of the fusion alone, and by both, through
core-api's own query as a caller at the question's ceiling (RAG LLD §5)."""

from collections.abc import Iterator, Sequence

import db_rows as rows
import psycopg
import pytest

from kosha_evals.ablation import ablate
from kosha_evals.golden import GoldenQuestion
from kosha_evals.metrics import Section

pytestmark = [pytest.mark.integration, pytest.mark.anyio]

AXIS = 11


def _vector(**weights: float) -> str:
    values = [0.0] * 1024
    for axis, weight in weights.items():
        values[int(axis.removeprefix("a"))] = weight
    return "[" + ",".join(str(v) for v in values) + "]"


@pytest.fixture(scope="module")
def sales(api_database_url: str) -> Iterator[dict[str, str]]:
    """Two public documents: the words find one, the meaning the other. Asked at the public
    ceiling, so other tests' documents with vectors, all classified higher, are not seen."""
    codes: dict[str, str] = {}
    doc_ids: list[str] = []
    with psycopg.connect(api_database_url, autocommit=True) as db:
        for name, content, vector in (
            ("words", "Cupuacu cupuacu offers need approval.", _vector(a2=1.0)),
            ("meaning", "Seasonal promotions need sign-off.", _vector(a11=1.0)),
        ):
            doc_id = rows.document(
                db, department="sales", title=f"Offer {name}", classification="public"
            )
            rows.chunk(db, doc_id, "public", content=content, embedding=vector)
            [(code,)] = db.execute(
                "SELECT doc_code FROM kb.documents WHERE doc_id = %s", [doc_id]
            ).fetchall()
            codes[name] = str(code)
            doc_ids.append(doc_id)
        yield codes
        db.execute("DELETE FROM kb.chunks WHERE doc_id = ANY(%s)", [doc_ids])
        db.execute("DELETE FROM kb.documents WHERE doc_id = ANY(%s)", [doc_ids])


async def _along_the_axis(texts: Sequence[str]) -> list[list[float]]:
    unit = [0.0] * 1024
    unit[AXIS] = 1.0
    return [unit for _ in texts]


async def test_each_half_finds_what_it_can_and_the_fusion_finds_both(
    api_database_url: str, sales: dict[str, str]
) -> None:
    def asked(code: str) -> GoldenQuestion:
        return GoldenQuestion(
            id=code,
            question="cupuacu offers",
            kind="fact",
            expected=(Section(code, "4.2"),),
            answer="-",
            min_classification="public",
        )

    questions = [asked(sales["words"]), asked(sales["meaning"])]

    found = await ablate(questions, database_url=api_database_url, embed=_along_the_axis)

    # Words find only "words"; meaning ranks "meaning" first; fused, both are in the top 5.
    assert found["full_text"].recall_at_5 == 0.5
    assert found["vector"].mrr == pytest.approx((1 + 1 / 2) / 2)
    assert found["hybrid"].recall_at_5 == 1.0
    assert found["fallback"].recall_at_5 == 0.5
