"""`python -m ingest_worker load <folder>` ingests every corpus file under it."""

from pathlib import Path
from typing import TYPE_CHECKING

import anyio
import pytest
from corpus_files import corpus_file
from httpx import AsyncClient

from ingest_worker.__main__ import main

if TYPE_CHECKING:
    from mypy_boto3_s3.client import S3Client

pytestmark = [pytest.mark.integration, pytest.mark.anyio]


async def test_a_folder_is_loaded_once_and_then_found_unchanged(
    api: AsyncClient,
    api_database_url: str,
    tmp_path: Path,
    monkeypatch: pytest.MonkeyPatch,
    capsys: pytest.CaptureFixture[str],
) -> None:
    (tmp_path / "compliance").mkdir()
    (tmp_path / "compliance" / "CMP-SOP-961@1.0.md").write_bytes(
        corpus_file("CMP-SOP-961", "jabuticaba")
    )
    (tmp_path / "compliance" / "CMP-SOP-962@1.0.md").write_bytes(
        corpus_file("CMP-SOP-962", "cupuacu")
    )
    (tmp_path / "README.txt").write_text("not a corpus file", encoding="utf-8")
    monkeypatch.setenv("DATABASE_URL", api_database_url)

    main(["load", str(tmp_path)])
    main(["load", str(tmp_path)])

    assert capsys.readouterr().out.splitlines() == [
        "2 files: 2 ingested, 0 replaced, 0 unchanged",
        "2 files: 0 ingested, 0 replaced, 2 unchanged",
    ]
    response = await api.get("/v1/kb/search", params={"q": "jabuticaba"})
    assert [r["doc_code"] for r in response.json()["results"]] == ["CMP-SOP-961"]


def test_a_file_that_cannot_be_a_document_fails_the_load_after_the_others(
    api_database_url: str,
    tmp_path: Path,
    monkeypatch: pytest.MonkeyPatch,
    capsys: pytest.CaptureFixture[str],
) -> None:
    (tmp_path / "CMP-SOP-963@1.0.md").write_bytes(corpus_file("CMP-SOP-963", "salak"))
    (tmp_path / "CMP-SOP-964@1.0.md").write_text("## 1 No control block\n", encoding="utf-8")
    monkeypatch.setenv("DATABASE_URL", api_database_url)

    with pytest.raises(SystemExit, match="1 file could not be ingested"):
        main(["load", str(tmp_path)])

    out = capsys.readouterr().out
    assert "CMP-SOP-964@1.0.md: no title and document-control block" in out
    assert "2 files: 1 ingested, 0 replaced, 0 unchanged, 1 unreadable" in out


def _load(folder: Path) -> SystemExit | None:
    try:
        main(["load", str(folder)])
    except SystemExit as exc:
        return exc
    return None


async def test_a_load_without_embeddings_stores_for_words_and_fails(
    api: AsyncClient,
    api_database_url: str,
    tmp_path: Path,
    monkeypatch: pytest.MonkeyPatch,
    capsys: pytest.CaptureFixture[str],
) -> None:
    (tmp_path / "CMP-SOP-965@1.0.md").write_bytes(corpus_file("CMP-SOP-965", "pulasan"))
    monkeypatch.setenv("DATABASE_URL", api_database_url)
    monkeypatch.setenv("EMBEDDINGS_BASE_URL", "http://127.0.0.1:9/v1")  # nothing listens
    monkeypatch.setenv("OPENAI_API_KEY", "not-used")

    ended = await anyio.to_thread.run_sync(_load, tmp_path)  # it runs its own event loop

    assert ended is not None
    assert str(ended.code) == "1 file stored without vectors; run again"

    assert "1 files: 1 ingested, 0 replaced, 0 unchanged, 1 without vectors" in (
        capsys.readouterr().out
    )
    response = await api.get("/v1/kb/search", params={"q": "pulasan"})
    assert [r["doc_code"] for r in response.json()["results"]] == ["CMP-SOP-965"]


def test_upload_puts_each_corpus_file_under_its_relative_path(
    tmp_path: Path,
    corpus_bucket: str,
    s3: "S3Client",
    dynamodb_endpoint: str,
    monkeypatch: pytest.MonkeyPatch,
) -> None:
    (tmp_path / "legal").mkdir()
    (tmp_path / "legal" / "LGL-POL-901@1.0.md").write_bytes(corpus_file("LGL-POL-901", "x"))
    (tmp_path / "notes.txt").write_text("not a corpus file", encoding="utf-8")
    for name, value in {
        "AWS_ENDPOINT_URL": dynamodb_endpoint,
        "AWS_DEFAULT_REGION": "eu-north-1",
        "AWS_ACCESS_KEY_ID": "test",
        "AWS_SECRET_ACCESS_KEY": "test",
    }.items():
        monkeypatch.setenv(name, value)

    main(["upload", str(tmp_path), "--bucket", corpus_bucket])

    listed = s3.list_objects_v2(Bucket=corpus_bucket).get("Contents", [])
    assert [o.get("Key") for o in listed] == ["legal/LGL-POL-901@1.0.md"]
