"""`--ablations` embeds the questions (here with the embeddings simulator, in process) and adds
each half of the fusion's scores to the report."""

from pathlib import Path

import httpx
import pytest

from embeddings_sim.app import create_app
from embeddings_sim.settings import Settings
from kosha_evals.__main__ import main

pytestmark = pytest.mark.integration


def test_the_report_carries_the_ablations(
    api_database_url: str, tmp_path: Path, monkeypatch: pytest.MonkeyPatch
) -> None:
    monkeypatch.setenv("DATABASE_URL", api_database_url)
    monkeypatch.setenv("EMBEDDINGS_BASE_URL", "http://sim/v1")
    empty = httpx.MockTransport(
        lambda _: httpx.Response(200, json={"retrieval": "hybrid", "results": []})
    )

    main(
        ["retrieval", "--out", str(tmp_path), "--ablations"],
        transport=empty,
        embeddings_transport=httpx.ASGITransport(app=create_app(Settings())),
    )

    report = (tmp_path / "retrieval.md").read_text("utf-8")
    assert "## Ablations" in report
    modes = ("vector", "full_text", "hybrid", "fallback")
    assert all(f"| {mode} |" in report for mode in modes)
