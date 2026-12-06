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


def _hit(doc_code: str, section_path: str | None) -> dict[str, object]:
    return {
        "doc_code": doc_code,
        "section_path": section_path,
        "content": f"Text of {doc_code} {section_path}.",
    }


def test_a_question_is_asked_at_its_ceiling_and_read_back_as_sections() -> None:
    asked: list[httpx.Request] = []

    def core_api(request: httpx.Request) -> httpx.Response:
        asked.append(request)
        body = {
            "retrieval": "hybrid",
            "degraded": False,
            "results": [
                _hit("CMP-SOP-003", "4 › 4.2 Timelines"),  # noqa: RUF001 (the separator)
                _hit("ENG-API-001", "createPayment"),  # an API operation
                _hit("CMP-POL-001", None),  # no section at all
            ],
        }
        return httpx.Response(200, content=json.dumps(body).encode())

    search = CoreApiSearch(
        http=httpx.Client(transport=httpx.MockTransport(core_api), base_url="http://core"),
        signing_key="k" * 32,
    )

    ranking = search(QUESTION)

    assert ranking.sections == (
        Section("CMP-SOP-003", "4.2"),
        Section("ENG-API-001", "createPayment"),
        Section("CMP-POL-001", None),
    )
    assert not ranking.degraded
    assert ranking.passages[0].startswith("Text of CMP-SOP-003 4")
    [request] = asked
    assert request.headers[KB_CEILING] == "restricted"
    assert (request.url.params["q"], request.url.params["limit"]) == (QUESTION.question, "10")


def test_a_search_answered_by_words_alone_counts_as_degraded() -> None:
    def core_api(_: httpx.Request) -> httpx.Response:
        body: dict[str, object] = {"retrieval": "full_text", "degraded": False, "results": []}
        return httpx.Response(200, content=json.dumps(body).encode())

    search = CoreApiSearch(
        http=httpx.Client(transport=httpx.MockTransport(core_api), base_url="http://core"),
        signing_key="k" * 32,
    )

    assert search(QUESTION).degraded
