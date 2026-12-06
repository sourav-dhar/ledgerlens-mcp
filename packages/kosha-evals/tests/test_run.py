"""A retrieval run: each golden question asked of a search, its ranking scored, the scores
averaged overall and per kind of question, and held to thresholds."""

from collections.abc import Sequence
from pathlib import Path

import pytest

from kosha_evals.golden import GOLDEN, GoldenQuestion, Kind, load
from kosha_evals.metrics import Section
from kosha_evals.run import Ranking, Thresholds, evaluate

CMP_42 = Section("CMP-SOP-004", "4.2")
CMP_3 = Section("CMP-SOP-003", "3")


def _question(qid: str, kind: Kind, *expected: Section) -> GoldenQuestion:
    return GoldenQuestion(
        id=qid,
        question=f"Question {qid}?",
        kind=kind,
        expected=expected,
        answer="An answer.",
        min_classification="internal",
    )


QUESTIONS = (
    _question("q-1", "fact", CMP_42),
    _question("q-2", "table_lookup", CMP_3),
    _question("q-3", "out_of_scope"),
)
RANKINGS = {
    "Question q-1?": Ranking((CMP_42,)),  # first: recall 1, rank 1
    "Question q-2?": Ranking((CMP_42, Section("CMP-SOP-001", "1"), CMP_3)),  # third: RR 1/3
    "Question q-3?": Ranking(()),
}


def _search(question: GoldenQuestion) -> Ranking:
    return RANKINGS[question.question]


def test_the_golden_set_loads_with_every_question_answerable_or_out_of_scope() -> None:
    questions = load(GOLDEN)

    assert len(questions) == 142
    assert len({q.id for q in questions}) == len(questions)
    assert all((q.kind == "out_of_scope") == (not q.expected) for q in questions)


def test_scores_are_averaged_over_the_questions_that_have_an_answer() -> None:
    scores = evaluate(QUESTIONS, _search)

    assert scores.questions == 2
    assert scores.overall.recall_at_5 == 1.0
    assert scores.overall.mrr == pytest.approx((1 + 1 / 3) / 2)
    assert scores.by_kind["table_lookup"].mrr == pytest.approx(1 / 3)
    assert [m.id for m in scores.misses_at_5] == []


def test_a_question_not_answered_in_the_top_five_is_listed_as_a_miss() -> None:
    late = {**RANKINGS, "Question q-1?": Ranking((CMP_3,) * 5 + (CMP_42,))}

    scores = evaluate(QUESTIONS, lambda q: late[q.question])

    assert [m.id for m in scores.misses_at_5] == ["q-1"]


@pytest.mark.parametrize(
    ("rankings", "failed"),
    [
        pytest.param(RANKINGS, [], id="above both"),
        pytest.param(
            {**RANKINGS, "Question q-2?": Ranking((Section("CMP-SOP-001", "1"),) * 10)},
            ["recall@5 0.500 < 0.850", "MRR 0.500 < 0.600"],
            id="below both",
        ),
        pytest.param(
            {**RANKINGS, "Question q-1?": Ranking((CMP_42,), degraded=True)},
            ["1 search degraded to full text"],
            id="a degraded search",
        ),
    ],
)
def test_a_run_fails_below_its_thresholds_or_when_any_search_degraded(
    rankings: dict[str, Ranking], failed: Sequence[str]
) -> None:
    scores = evaluate(QUESTIONS, lambda q: rankings[q.question])

    # MRR here is (1 + 1/3) / 2 = 0.667 when both are found.
    assert scores.failures(Thresholds(recall_at_5=0.85, mrr=0.60)) == list(failed)


def test_a_malformed_golden_file_is_named_in_the_error(tmp_path: Path) -> None:
    (tmp_path / "broken.yaml").write_text("- id: x-1\n  question: Why?\n  kind: guess\n", "utf-8")

    with pytest.raises(ValueError, match=r"broken\.yaml"):
        load(tmp_path)
