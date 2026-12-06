"""Answer quality (RAG LLD §5): each answerable golden question's passages are handed to a
writer, the answer is judged for faithfulness to those passages, relevancy to the question and
correctness against the reference answer, and the means are held to the gate."""

from collections.abc import Sequence

import pytest

from kosha_evals.answers import ANSWER_GATES, AnswerScore, evaluate_answers, render_answers
from kosha_evals.golden import GoldenQuestion
from kosha_evals.metrics import Section

pytestmark = pytest.mark.anyio


def _question(qid: str, *expected: Section) -> GoldenQuestion:
    return GoldenQuestion(
        id=qid,
        question=f"Question {qid}?",
        kind="fact" if expected else "out_of_scope",
        expected=expected,
        answer=f"Reference {qid}.",
        min_classification="internal",
    )


QUESTIONS = (
    _question("q-1", Section("CMP-SOP-004", "4.2")),
    _question("q-2", Section("CMP-SOP-003", "3")),
    _question("q-3"),
)


async def _retrieve(question: GoldenQuestion) -> tuple[str, ...]:
    return (f"Passage for {question.id}.",)


async def _write(question: GoldenQuestion, passages: Sequence[str]) -> str:
    return f"Answer to {question.id} from {len(passages)} passage."


class FakeJudge:
    def __init__(self, faithfulness: dict[str, float]) -> None:
        self.faithfulness = faithfulness
        self.judged: list[tuple[str, str, tuple[str, ...]]] = []

    async def judge(
        self, question: GoldenQuestion, answer: str, passages: Sequence[str]
    ) -> AnswerScore:
        self.judged.append((question.id, answer, tuple(passages)))
        return AnswerScore(
            faithfulness=self.faithfulness[question.id], relevancy=0.9, correctness=0.8
        )


async def test_each_answer_is_judged_against_the_passages_it_was_written_from() -> None:
    judge = FakeJudge({"q-1": 1.0, "q-2": 0.9})

    scores = await evaluate_answers(QUESTIONS, _retrieve, _write, judge)

    assert judge.judged == [
        ("q-1", "Answer to q-1 from 1 passage.", ("Passage for q-1.",)),
        ("q-2", "Answer to q-2 from 1 passage.", ("Passage for q-2.",)),
    ]
    assert scores.mean.faithfulness == pytest.approx(0.95)
    assert scores.failures(ANSWER_GATES) == []


async def test_mean_faithfulness_below_the_gate_fails_and_the_weakest_are_reported() -> None:
    scores = await evaluate_answers(
        QUESTIONS, _retrieve, _write, FakeJudge({"q-1": 1.0, "q-2": 0.5})
    )

    assert scores.failures(ANSWER_GATES) == ["faithfulness 0.750 < 0.900"]
    report = render_answers(scores, ANSWER_GATES)
    assert "| faithfulness | 0.750 | ≥ 0.900 |" in report
    assert "| q-2 | 0.50 | 0.90 | 0.80 |" in report
