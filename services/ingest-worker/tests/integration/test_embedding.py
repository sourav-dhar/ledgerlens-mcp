"""Chunks are embedded through the real client, answered here by the embeddings simulator
in-process, and the day's spend is recorded in ``ops.embedding_spend``."""

from datetime import UTC, datetime
from pathlib import Path

import httpx
import psycopg
import pytest

from embeddings_sim.app import create_app
from embeddings_sim.recordings import Recordings, key
from embeddings_sim.settings import RECORDINGS
from ingest_worker.embedding import ChunkEmbedder, from_settings
from ingest_worker.prepare import prepare
from ingest_worker.settings import WorkerSettings
from kosha_embeddings import DIMENSIONS, MODEL, passage_input

pytestmark = pytest.mark.integration

CORPUS = Path(__file__).parents[4] / "corpus"


def _spent_today(url: str) -> int:
    with psycopg.connect(url) as conn:
        found = conn.execute(
            "SELECT tokens FROM ops.embedding_spend WHERE day = %s",
            [datetime.now(UTC).date()],
        ).fetchone()
    return 0 if found is None else int(found[0])


def test_a_corpus_document_gets_its_recorded_vectors_and_its_spend_is_counted(
    api_database_url: str,
) -> None:
    path = CORPUS / "compliance" / "CMP-SOP-004@3.1.md"
    prepared = prepare(path.read_bytes(), path.name)
    embedder = ChunkEmbedder(
        base_url="http://embeddings-sim.test/v1",
        api_key="local-simulator",
        database_url=api_database_url,
        tokens_per_day=10_000_000,
        transport=httpx.ASGITransport(app=create_app()),
    )
    before = _spent_today(api_database_url)

    vectors = embedder(prepared)

    recorded = Recordings.load(RECORDINGS)
    first = prepared.chunks[0]
    expected = recorded[
        key(
            MODEL,
            DIMENSIONS,
            passage_input(prepared.document.title, first.section_path, first.content),
        )
    ]
    assert len(vectors) == len(prepared.chunks)
    assert vectors[0] == pytest.approx(expected)
    assert _spent_today(api_database_url) > before


def test_without_an_embeddings_endpoint_documents_are_stored_for_full_text_alone(
    monkeypatch: pytest.MonkeyPatch,
) -> None:
    monkeypatch.delenv("EMBEDDINGS_BASE_URL", raising=False)

    assert from_settings(WorkerSettings(), "postgresql://unused") is None
