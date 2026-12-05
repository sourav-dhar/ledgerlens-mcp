"""`ingest` writes a prepared document through the ingestion role; core-api then serves it.

Each test uses its own document code and a word no other test uses, because the scratch
database is shared for the session.
"""

from datetime import date
from typing import Any

import psycopg
import pytest
from corpus_files import corpus_file
from httpx import AsyncClient

from ingest_worker.prepare import prepare
from ingest_worker.store import Outcome, ingest
from kosha_domain.vocabulary import DocumentStatus

pytestmark = [pytest.mark.integration, pytest.mark.anyio]


async def _get(api: AsyncClient, path: str, **params: Any) -> dict[str, Any]:
    response = await api.get(path, params=params)
    assert response.status_code == 200, response.text
    return response.json()


async def test_a_first_load_makes_the_document_readable_and_searchable(
    api: AsyncClient, writer: psycopg.Connection
) -> None:
    prepared = prepare(corpus_file("CMP-SOP-951", "tamarillo"), "CMP-SOP-951@1.0.md")

    outcome = ingest(writer, prepared, s3_uri="s3://kosha-corpus/compliance/CMP-SOP-951@1.0.md")

    assert outcome is Outcome.INGESTED
    document = await _get(api, "/v1/kb/documents/CMP-SOP-951")
    assert (document["title"], document["version"], document["status"]) == (
        "Alert Handling SOP",
        "1.0",
        "effective",
    )
    assert [c["section_path"] for c in document["chunks"]] == [
        "Revision history",
        "1 Purpose",
        "4 › 4.2 Enhanced review",  # noqa: RUF001 (plan v0.2's separator)
    ]
    found = await _get(api, "/v1/kb/search", q="tamarillo")
    assert [(r["doc_code"], r["citation"]) for r in found["results"]] == [
        ("CMP-SOP-951", "kb://compliance/CMP-SOP-951#4.2")
    ]


async def test_the_same_file_again_changes_nothing(
    api: AsyncClient, writer: psycopg.Connection
) -> None:
    data = corpus_file("CMP-SOP-952", "kumquat")
    ingest(writer, prepare(data, "CMP-SOP-952@1.0.md"), s3_uri="s3://kosha-corpus/a.md")
    before = await _get(api, "/v1/kb/documents/CMP-SOP-952")

    outcome = ingest(writer, prepare(data, "CMP-SOP-952@1.0.md"), s3_uri="s3://kosha-corpus/a.md")

    assert outcome is Outcome.UNCHANGED
    assert await _get(api, "/v1/kb/documents/CMP-SOP-952") == before


async def test_a_changed_file_replaces_its_chunks(
    api: AsyncClient, writer: psycopg.Connection
) -> None:
    ingest(
        writer,
        prepare(corpus_file("CMP-SOP-953", "rambutan"), "CMP-SOP-953@1.0.md"),
        s3_uri="s3://kosha-corpus/b.md",
    )

    outcome = ingest(
        writer,
        prepare(corpus_file("CMP-SOP-953", "mangosteen"), "CMP-SOP-953@1.0.md"),
        s3_uri="s3://kosha-corpus/b.md",
    )

    assert outcome is Outcome.REPLACED
    assert (await _get(api, "/v1/kb/search", q="rambutan"))["results"] == []
    [hit] = (await _get(api, "/v1/kb/search", q="mangosteen"))["results"]
    assert (hit["doc_code"], hit["version"]) == ("CMP-SOP-953", "1.0")


async def test_a_new_effective_version_supersedes_the_old_one(
    api: AsyncClient, writer: psycopg.Connection
) -> None:
    ingest(
        writer,
        prepare(corpus_file("CMP-SOP-954", "soursop"), "CMP-SOP-954@1.0.md"),
        s3_uri="s3://kosha-corpus/c1.md",
    )

    ingest(
        writer,
        prepare(
            corpus_file("CMP-SOP-954", "soursop", version="2.0", effective=date(2026, 9, 1)),
            "CMP-SOP-954@2.0.md",
        ),
        s3_uri="s3://kosha-corpus/c2.md",
    )

    current = await _get(api, "/v1/kb/documents/CMP-SOP-954")
    old = await _get(api, "/v1/kb/documents/CMP-SOP-954", version="1.0")
    assert (current["version"], current["status"]) == ("2.0", "effective")
    assert (old["version"], old["status"]) == ("1.0", "superseded")
    found = await _get(api, "/v1/kb/search", q="soursop")
    assert [(r["doc_code"], r["version"]) for r in found["results"]] == [("CMP-SOP-954", "2.0")]


async def test_an_older_version_arriving_late_does_not_unseat_the_current_one(
    api: AsyncClient, writer: psycopg.Connection
) -> None:
    # SQS does not keep order: the superseded version can be delivered after its successor.
    ingest(
        writer,
        prepare(
            corpus_file("CMP-SOP-955", "longan", version="2.0", effective=date(2026, 9, 1)),
            "CMP-SOP-955@2.0.md",
        ),
        s3_uri="s3://kosha-corpus/d2.md",
    )

    ingest(
        writer,
        prepare(
            corpus_file("CMP-SOP-955", "longan", status=DocumentStatus.SUPERSEDED),
            "CMP-SOP-955@1.0.md",
        ),
        s3_uri="s3://kosha-corpus/d1.md",
    )

    current = await _get(api, "/v1/kb/documents/CMP-SOP-955")
    assert (current["version"], current["status"]) == ("2.0", "effective")


def test_the_application_role_still_cannot_write_the_knowledge_base(
    writer: psycopg.Connection,
) -> None:
    writer.execute("SET ROLE kosha_app")  # for this connection, which is then discarded

    with pytest.raises(psycopg.errors.InsufficientPrivilege):
        writer.execute("DELETE FROM kb.chunks")
