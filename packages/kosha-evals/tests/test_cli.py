"""`python -m kosha_evals retrieval` asks every golden question of core-api, writes the report
and badge, and exits non-zero when the run fails its gates."""

import json
from pathlib import Path
from urllib.parse import parse_qs, urlsplit

import httpx
import pytest

from kosha_evals.__main__ import main
from kosha_evals.golden import load

ANSWERS = {q.question: q.expected for q in load()}


def _core_api(*, answer: bool) -> httpx.MockTransport:
    def respond(request: httpx.Request) -> httpx.Response:
        [question] = parse_qs(urlsplit(str(request.url)).query)["q"]
        sections = ANSWERS[question] if answer else ()
        results = [
            {"doc_code": s.doc_code, "citation": f"kb://x/{s.doc_code}#{s.number}"}
            for s in sections
        ]
        return httpx.Response(200, json={"retrieval": "hybrid", "results": results})

    return httpx.MockTransport(respond)


def test_a_run_that_meets_its_gates_writes_the_report_and_badge(
    tmp_path: Path, capsys: pytest.CaptureFixture[str]
) -> None:
    code = main(["retrieval", "--out", str(tmp_path)], transport=_core_api(answer=True))

    assert code == 0
    report = (tmp_path / "retrieval.md").read_text("utf-8")
    assert "| recall@5 | 1.000 |" in report
    badge = json.loads((tmp_path / "retrieval-badge.json").read_text("utf-8"))
    assert (badge["label"], badge["message"], badge["color"]) == ("recall@5", "1.00", "green")
    assert "recall@5 1.000" in capsys.readouterr().out


def test_a_run_below_its_gates_fails_and_says_why(
    tmp_path: Path, capsys: pytest.CaptureFixture[str]
) -> None:
    code = main(["retrieval", "--out", str(tmp_path)], transport=_core_api(answer=False))

    assert code == 1
    assert "recall@5 0.000 < 0.850" in capsys.readouterr().err
