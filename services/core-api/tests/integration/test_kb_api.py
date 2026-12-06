"""Knowledge-base search and reads see only effective documents within the caller's ceiling."""

from typing import Any

import db_rows as rows
import psycopg
import pytest
from httpx import AsyncClient
from psycopg.types.json import Jsonb
from signed import SignedAs

pytestmark = [pytest.mark.integration, pytest.mark.anyio]

SUPPORT = SignedAs("support-7", "internal")
COMPLIANCE = SignedAs("compliance-1", "restricted")


def _doc(
    db: psycopg.Connection, word: str, classification: str = "internal", **overrides: Any
) -> str:
    """A document with one chunk that mentions ``word``, a token unique to the test."""
    doc_id = rows.document(db, classification=classification, **overrides)
    rows.chunk(
        db,
        doc_id,
        classification,
        chunk_index=0,
        section_path="4 › 4.2 Enhanced Due Diligence",  # noqa: RUF001 — plan v0.2's separator
        content=f"Escalate {word} alerts to the MLRO within one business day.",
    )
    return doc_id


async def _search(api: AsyncClient, auth: SignedAs, **params: Any) -> dict[str, Any]:
    response = await api.get("/v1/kb/search", params=params, auth=auth)
    assert response.status_code == 200, response.text
    return response.json()


async def test_search_finds_effective_chunks_with_citations(
    api: AsyncClient, committed: psycopg.Connection
) -> None:
    _doc(committed, "zephyrine", doc_code="CMP-SOP-901", title="Alert Handling SOP")

    body = await _search(api, SUPPORT, q="zephyrine alerts")

    assert body["retrieval"] == "full_text"
    [hit] = body["results"]
    assert (hit["doc_code"], hit["title"], hit["department"]) == (
        "CMP-SOP-901",
        "Alert Handling SOP",
        "compliance",
    )
    assert hit["citation"] == "kb://compliance/CMP-SOP-901#4.2"
    assert "zephyrine" in hit["content"]
    assert hit["score"] > 0


async def test_superseded_versions_are_not_searched(
    api: AsyncClient, committed: psycopg.Connection
) -> None:
    _doc(committed, "quillwort", doc_code="CMP-SOP-902", version="1.0", status="superseded")
    _doc(committed, "quillwort", doc_code="CMP-SOP-902", version="2.0")

    body = await _search(api, SUPPORT, q="quillwort")

    assert [(r["doc_code"], r["version"]) for r in body["results"]] == [("CMP-SOP-902", "2.0")]


@pytest.mark.parametrize(
    ("word", "auth", "visible"),
    [
        # A word per case: rows committed by one case stay in the shared database.
        ("marrowfat", SignedAs("demo-1"), ["public"]),
        ("samphire", SUPPORT, ["internal", "public"]),
        ("fenugreek", COMPLIANCE, ["confidential", "internal", "public", "restricted"]),
    ],
    ids=["no ceiling", "internal", "restricted"],
)
async def test_search_sees_only_what_the_ceiling_allows(
    api: AsyncClient,
    committed: psycopg.Connection,
    word: str,
    auth: SignedAs,
    visible: list[str],
) -> None:
    for level in ("public", "internal", "confidential", "restricted"):
        _doc(committed, word, classification=level)

    body = await _search(api, auth, q=word, limit=10)

    assert sorted(r["classification"] for r in body["results"]) == visible


async def test_search_filters_by_department_and_honours_the_limit(
    api: AsyncClient, committed: psycopg.Connection
) -> None:
    for _ in range(3):
        _doc(committed, "tamarisk")
    _doc(committed, "tamarisk", department="risk", doc_code="RSK-SOP-903")

    risk = await _search(api, SUPPORT, q="tamarisk", department=["risk"])
    limited = await _search(api, SUPPORT, q="tamarisk", limit=2)

    assert [r["doc_code"] for r in risk["results"]] == ["RSK-SOP-903"]
    assert len(limited["results"]) == 2


async def test_a_document_reads_as_its_effective_version_in_chunk_order(
    api: AsyncClient, committed: psycopg.Connection
) -> None:
    rows.document(committed, doc_code="CMP-POL-904", version="1.0", status="superseded")
    doc_id = rows.document(committed, doc_code="CMP-POL-904", version="1.1")
    for index in (1, 0):
        rows.chunk(committed, doc_id, "internal", chunk_index=index, content=f"Part {index}.")

    response = await api.get("/v1/kb/documents/CMP-POL-904", auth=SUPPORT)

    assert response.status_code == 200
    body = response.json()
    assert (body["doc_code"], body["version"], body["status"]) == (
        "CMP-POL-904",
        "1.1",
        "effective",
    )
    assert [c["content"] for c in body["chunks"]] == ["Part 0.", "Part 1."]


async def test_a_specific_version_can_still_be_read(
    api: AsyncClient, committed: psycopg.Connection
) -> None:
    rows.document(committed, doc_code="CMP-POL-905", version="1.0", status="superseded")
    rows.document(committed, doc_code="CMP-POL-905", version="2.0")

    response = await api.get(
        "/v1/kb/documents/CMP-POL-905", params={"version": "1.0"}, auth=SUPPORT
    )

    assert (response.json()["version"], response.json()["status"]) == ("1.0", "superseded")


async def test_a_document_above_the_ceiling_is_indistinguishable_from_a_missing_one(
    api: AsyncClient, committed: psycopg.Connection
) -> None:
    rows.document(committed, doc_code="LGL-POL-906", classification="restricted")

    hidden = await api.get("/v1/kb/documents/LGL-POL-906", auth=SUPPORT)
    missing = await api.get("/v1/kb/documents/LGL-POL-999", auth=SUPPORT)
    allowed = await api.get("/v1/kb/documents/LGL-POL-906", auth=COMPLIANCE)

    assert (hidden.status_code, missing.status_code, allowed.status_code) == (404, 404, 200)
    assert (
        hidden.json()["error"]["message"].replace("906", "999")
        == missing.json()["error"]["message"]
    )


async def test_a_chunk_the_scanner_marked_is_reported_as_injection_suspect(
    api: AsyncClient, committed: psycopg.Connection
) -> None:
    doc_id = rows.document(committed, doc_code="CMP-GDL-905", title="Vendor Guide")
    marked = Jsonb({"scanner_version": 3, "injection_suspect": True})
    for index, metadata in ((0, Jsonb({})), (1, marked)):
        rows.chunk(
            committed,
            doc_id,
            "internal",
            chunk_index=index,
            content=f"Quandong notes, part {index}.",
            metadata=metadata,
        )

    searched = await _search(api, SUPPORT, q="quandong")
    read = (await api.get("/v1/kb/documents/CMP-GDL-905", auth=SUPPORT)).json()

    assert sorted((h["content"], h["injection_suspect"]) for h in searched["results"]) == [
        ("Quandong notes, part 0.", False),
        ("Quandong notes, part 1.", True),
    ]
    assert [c["injection_suspect"] for c in read["chunks"]] == [False, True]


async def test_a_question_asked_in_full_is_searched(
    api: AsyncClient, committed: psycopg.Connection
) -> None:
    _doc(committed, "santalum", doc_code="CMP-SOP-906")
    question = "escalate santalum alerts to the MLRO " * 10  # its own words, 370 characters

    body = await _search(api, SUPPORT, q=question)

    # Other tests' documents share words such as "escalate"; this one has every word.
    assert body["results"][0]["doc_code"] == "CMP-SOP-906"


async def test_words_alone_find_a_passage_that_answers_only_part_of_the_question(
    api: AsyncClient, committed: psycopg.Connection
) -> None:
    _doc(committed, "lucuma", doc_code="CMP-SOP-907")

    body = await _search(api, SUPPORT, q="When should lucuma alerts be escalated, and who decides?")

    assert body["results"][0]["doc_code"] == "CMP-SOP-907"  # "decides" is in no passage


async def test_a_passage_with_more_of_the_question_ranks_first(
    api: AsyncClient, committed: psycopg.Connection
) -> None:
    # In legal, which no other test here writes, so the ranking is these two documents'.
    _doc(committed, "mabolo", doc_code="LGL-SOP-908", department="legal")
    doc_id = rows.document(committed, doc_code="LGL-SOP-909", department="legal")
    rows.chunk(committed, doc_id, "internal", chunk_index=0, content="Mabolo season notes.")

    body = await _search(api, SUPPORT, q="who receives escalated mabolo alerts", department="legal")

    # Mabolo, escalate and alert, then mabolo alone: both found, the fuller match first.
    assert [r["doc_code"] for r in body["results"]] == ["LGL-SOP-908", "LGL-SOP-909"]


async def test_an_excluded_word_still_excludes(
    api: AsyncClient, committed: psycopg.Connection
) -> None:
    _doc(committed, "ugli", doc_code="CMP-SOP-910")

    body = await _search(api, SUPPORT, q="ugli -alerts")

    assert body["results"] == []


async def test_a_dash_between_words_or_before_a_number_excludes_nothing(
    api: AsyncClient, committed: psycopg.Connection
) -> None:
    _doc(committed, "pitomba", doc_code="CMP-SOP-911")  # "Escalate pitomba alerts to the MLRO..."

    spaced = await _search(api, SUPPORT, q="pitomba alerts - MLRO escalation")
    numbered = await _search(api, SUPPORT, q="pitomba alerts -1 day")

    assert spaced["results"][0]["doc_code"] == "CMP-SOP-911"
    assert numbered["results"][0]["doc_code"] == "CMP-SOP-911"
