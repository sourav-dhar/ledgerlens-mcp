"""The simulator answers as OpenAI's /v1/embeddings does, from recorded vectors when it has
them and from a deterministic stand-in when it does not."""

import math
import time
from pathlib import Path
from typing import Any

import pytest
from fastapi.testclient import TestClient

from embeddings_sim.app import create_app
from embeddings_sim.recordings import Recordings, key
from embeddings_sim.settings import Settings

MODEL = "text-embedding-3-large"


@pytest.fixture
def recorded(tmp_path: Path) -> Path:
    vector = [0.5, -0.25, 0.125, 0.0] + [0.0] * 1020
    Recordings.write(tmp_path, {key(MODEL, 1024, "known passage"): vector})
    return tmp_path


def _client(recordings: Path, *, chaos: bool = False) -> TestClient:
    return TestClient(create_app(Settings(recordings_dir=recordings, chaos_admin_enabled=chaos)))


def _embed(client: TestClient, texts: list[str]) -> Any:
    response = client.post(
        "/v1/embeddings", json={"input": texts, "model": MODEL, "dimensions": 1024}
    )
    assert response.status_code == 200, response.text
    return response.json()


def test_a_recorded_text_gets_its_recorded_vector(recorded: Path) -> None:
    body = _embed(_client(recorded), ["known passage"])

    [item] = body["data"]
    assert item["index"] == 0
    assert item["embedding"][:4] == [0.5, -0.25, 0.125, 0.0]


def test_an_unrecorded_text_gets_the_same_unit_vector_every_time(recorded: Path) -> None:
    client = _client(recorded)

    first: list[float] = _embed(client, ["never recorded"])["data"][0]["embedding"]
    second: list[float] = _embed(client, ["never recorded"])["data"][0]["embedding"]

    assert first == second
    assert len(first) == 1024
    assert math.isclose(math.fsum(v * v for v in first), 1.0, rel_tol=1e-6)


def test_the_answer_reports_usage_and_how_many_vectors_were_stand_ins(recorded: Path) -> None:
    response = _client(recorded).post(
        "/v1/embeddings",
        json={"input": ["known passage", "x" * 40], "model": MODEL, "dimensions": 1024},
    )

    assert response.json()["usage"] == {"prompt_tokens": 14, "total_tokens": 14}
    assert response.headers["x-embeddings-sim-synthetic"] == "1"


def test_chaos_can_throttle_with_a_retry_after(recorded: Path) -> None:
    client = _client(recorded, chaos=True)
    client.put("/admin/chaos", json={"throttle": True})

    response = client.post("/v1/embeddings", json={"input": ["q"], "model": MODEL})

    assert response.status_code == 429
    assert response.headers["retry-after"] == "1"


def test_chaos_can_fail_every_request(recorded: Path) -> None:
    client = _client(recorded, chaos=True)
    client.put("/admin/chaos", json={"error_rate": 1.0})

    response = client.post("/v1/embeddings", json={"input": ["q"], "model": MODEL})

    assert response.status_code == 500


def test_the_chaos_knobs_are_not_mounted_unless_asked_for(recorded: Path) -> None:
    assert _client(recorded).put("/admin/chaos", json={"error_rate": 1.0}).status_code == 404


def test_the_recordings_shipped_with_the_simulator_load(tmp_path: Path) -> None:
    del tmp_path
    assert len(Recordings.load(Settings().recordings_dir)) > 1_000


def test_chaos_can_name_a_longer_retry_after(recorded: Path) -> None:
    client = _client(recorded, chaos=True)
    client.put("/admin/chaos", json={"throttle": True, "retry_after_s": 4})

    response = client.post("/v1/embeddings", json={"input": ["q"], "model": MODEL})

    assert (response.status_code, response.headers["retry-after"]) == (429, "4")


def test_chaos_can_slow_every_answer(recorded: Path) -> None:
    client = _client(recorded, chaos=True)
    client.put("/admin/chaos", json={"latency_ms": 300})

    started = time.monotonic()
    response = client.post("/v1/embeddings", json={"input": ["q"], "model": MODEL})

    assert response.status_code == 200
    assert time.monotonic() - started >= 0.3
