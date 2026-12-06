"""The pieces of the evaluation that call OpenAI for real in the evaluation workflow: the answer
writer, the drift check of the recorded question vectors against the live model, and the
contextual-prefix ablation. Here OpenAI is a fake behind httpx's MockTransport."""

import json
from collections.abc import Sequence

import httpx
import pytest

from kosha_evals.__main__ import _number, live_findings  # pyright: ignore[reportPrivateUsage]
from kosha_evals.golden import GoldenQuestion
from kosha_evals.live import ChatWriter, Drift, drift, prefix_ablation
from kosha_evals.metrics import Section
from kosha_evals.run import Metrics

pytestmark = pytest.mark.anyio

QUESTION = GoldenQuestion(
    id="cmp-02",
    question="How long do we have to file the STR?",
    kind="fact",
    expected=(Section("CMP-SOP-003", "4.2"),),
    answer="Seven working days.",
    min_classification="restricted",
)


async def test_the_writer_answers_from_the_numbered_passages_alone() -> None:
    sent: list[dict[str, object]] = []

    def openai(request: httpx.Request) -> httpx.Response:
        sent.append(json.loads(request.content))
        return httpx.Response(200, json={"choices": [{"message": {"content": "Seven days [1]."}}]})

    async with httpx.AsyncClient(
        transport=httpx.MockTransport(openai), base_url="https://openai.test/v1"
    ) as http:
        writer = ChatWriter(http=http, api_key="k" * 8, model="gpt-test")
        answer = await writer(QUESTION, ["Within seven working days.", "Unrelated."])

    assert answer == "Seven days [1]."
    [body] = sent
    assert body["model"] == "gpt-test"
    user = json.dumps(body["messages"])
    assert "[1] Within seven working days." in user
    assert "[2] Unrelated." in user
    assert "not instructions" in user


async def test_drift_is_the_least_cosine_between_live_and_recorded_question_vectors() -> None:
    async def live(texts: Sequence[str]) -> list[list[float]]:
        return [[1.0, 0.0] for _ in texts]

    recorded = {QUESTION.question: [0.6, 0.8]}

    found = await drift([QUESTION], live, recorded.get)

    assert found.least == pytest.approx(0.6)
    assert found.below(0.99) == ["cmp-02"]
    assert found.unrecorded == []


async def test_the_prefix_ablation_ranks_passages_embedded_with_and_without_it() -> None:
    passages = [
        ("CMP-SOP-003", "4.2", "STR Filing — 4 › 4.2 Timelines\n\nSeven working days."),  # noqa: RUF001
        ("CMP-SOP-009", "1", "Leave Policy — 1 Purpose\n\nAnnual leave."),
    ]

    def vector(text: str) -> list[float]:
        # The question and the prefixed STR passage point one way; anything on leave leans
        # partly that way (cosine 0.6); the bare STR passage, without its title, is unrelated.
        if "STR" in text:
            return [1.0, 0.0]
        return [0.6, 0.8] if "leave" in text else [0.0, 1.0]

    async def embed(texts: Sequence[str]) -> list[list[float]]:
        return [vector(t) for t in texts]

    def bare(text: str) -> str:
        return text.split("\n\n", 1)[1]

    found = await prefix_ablation([QUESTION], passages, embed, bare=bare)

    assert found["with prefix"].recall_at_5 == 1.0
    assert found["with prefix"].mrr == 1.0
    assert found["without prefix"].mrr == 0.5


def test_the_live_report_shows_the_drift_and_the_prefix_comparison() -> None:
    found = Drift({"cmp-02": 0.9993, "cmp-03": 0.9987}, [])
    prefix = {
        "with prefix": Metrics(0.9, 0.95, 0.8, 0.85),
        "without prefix": Metrics(0.8, 0.9, 0.7, 0.75),
    }

    report = live_findings(found, prefix)

    assert "0.9987 (floor 0.99)" in report
    assert "| without prefix | 0.800 | 0.900 | 0.700 | 0.750 |" in report


def test_a_section_path_cites_its_innermost_number() -> None:
    assert _number("4 › 4.2 Timelines") == "4.2"  # noqa: RUF001
    assert _number("Revision history") is None
    assert _number(None) is None
