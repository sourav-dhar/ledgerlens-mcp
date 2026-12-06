"""The evaluation asks core-api as the gateway would: signed, at the question's ceiling, for
the ten best passages, and reads each passage's citation as the section it came from."""

import json

import httpx

from kosha_domain.signing import KB_CEILING
from kosha_evals.golden import GoldenQuestion
from kosha_evals.metrics import Section
from kosha_evals.stack import CoreApiSearch

QUESTION = GoldenQuestion(
    id="cmp-02",
    question="How long do we have to file the STR?",
    kind="fact",
    expected=(Section("CMP-SOP-003", "4.2"),),
    answer="Seven working days.",
    min_classification="restricted",
)


def _hit(citation: str) -> dict[str, object]:
    return {
        "citation": citation,
        "doc_code": citation.rsplit("/", maxsplit=1)[-1].split("#", maxsplit=1)[0],
        "content": f"Text of {citation}.",
    }


def test_a_question_is_asked_at_its_ceiling_and_read_back_as_sections() -> None:
    asked: list[httpx.Request] = []

    def core_api(request: httpx.Request) -> httpx.Response:
        asked.append(request)
        body = {
            "retrieval": "hybrid",
            "degraded": False,
            "results": [
                _hit("kb://compliance/CMP-SOP-003#4.2"),
                _hit("kb://compliance/CMP-POL-001"),  # an unnumbered passage
            ],
        }
        return httpx.Response(200, content=json.dumps(body).encode())

    search = CoreApiSearch(
        http=httpx.Client(transport=httpx.MockTransport(core_api), base_url="http://core"),
        signing_key="k" * 32,
    )

    ranking = search(QUESTION)

    assert ranking.sections == (Section("CMP-SOP-003", "4.2"), Section("CMP-POL-001", None))
    assert not ranking.degraded
    assert ranking.passages[0] == "Text of kb://compliance/CMP-SOP-003#4.2."
    [request] = asked
    assert request.headers[KB_CEILING] == "restricted"
    assert (request.url.params["q"], request.url.params["limit"]) == (QUESTION.question, "10")
