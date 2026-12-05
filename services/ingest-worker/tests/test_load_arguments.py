"""The load command refuses a folder that is not there, before it touches the database."""

from pathlib import Path

import pytest

from ingest_worker.__main__ import main


def test_a_missing_folder_is_an_error_not_an_empty_load(
    tmp_path: Path, monkeypatch: pytest.MonkeyPatch
) -> None:
    monkeypatch.setenv("DATABASE_URL", "postgresql://nobody@127.0.0.1:1/none")

    with pytest.raises(SystemExit, match="no such folder"):
        main(["load", str(tmp_path / "corpsu")])


def test_loading_needs_a_database_url(tmp_path: Path, monkeypatch: pytest.MonkeyPatch) -> None:
    monkeypatch.delenv("DATABASE_URL", raising=False)

    with pytest.raises(SystemExit, match="DATABASE_URL is not set"):
        main(["load", str(tmp_path)])
