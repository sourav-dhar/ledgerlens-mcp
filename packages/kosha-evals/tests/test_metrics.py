"""Retrieval metrics against a golden question's expected sections, checked against values
worked by hand. A passage answers an expected section when it is that section or inside it:
a chunk of 4.2.1 answers 4.2, a chunk of 4.2 does not answer 4.2.1, and 4.20 is not 4.2."""

import math

import pytest

from kosha_evals.metrics import Section, ndcg_at, recall_at, reciprocal_rank

A_42 = Section("CMP-SOP-004", "4.2")
B_3 = Section("CMP-SOP-003", "3")
EXPECTED = (A_42, B_3)
RANKED = (
    Section("CMP-SOP-001", "1"),  # 1: answers nothing
    Section("CMP-SOP-004", "4.2.1"),  # 2: inside 4.2, so answers A
    Section("CMP-SOP-004", "4.2"),  # 3: A again, already credited
    Section("CMP-SOP-003", "3"),  # 4: answers B
)


@pytest.mark.parametrize(("k", "recall"), [(1, 0.0), (2, 0.5), (3, 0.5), (5, 1.0), (10, 1.0)])
def test_recall_counts_the_expected_sections_answered_in_the_top_k(k: int, recall: float) -> None:
    assert recall_at(k, RANKED, EXPECTED) == recall


def test_the_reciprocal_rank_is_of_the_first_answering_passage() -> None:
    assert reciprocal_rank(RANKED, EXPECTED) == 0.5
    assert reciprocal_rank(RANKED[:1], EXPECTED) == 0.0


def test_ndcg_credits_each_expected_section_once() -> None:
    # Gains at ranks 2 and 4 (rank 3 repeats A); the ideal puts two gains at ranks 1 and 2.
    dcg = 1 / math.log2(3) + 1 / math.log2(5)
    ideal = 1 / math.log2(2) + 1 / math.log2(3)

    assert ndcg_at(10, RANKED, EXPECTED) == pytest.approx(dcg / ideal)
    assert round(ndcg_at(10, RANKED, EXPECTED), 4) == 0.6509
    assert ndcg_at(10, (A_42, B_3), EXPECTED) == pytest.approx(1.0)


@pytest.mark.parametrize(
    ("found", "answers"),
    [
        pytest.param(Section("CMP-SOP-004", "4.2"), True, id="the section"),
        pytest.param(Section("CMP-SOP-004", "4.2.1"), True, id="a section inside it"),
        pytest.param(Section("CMP-SOP-004", "4.20"), False, id="a section that only looks inside"),
        pytest.param(Section("CMP-SOP-004", "4"), False, id="the section around it"),
        pytest.param(Section("CMP-SOP-005", "4.2"), False, id="another document"),
        pytest.param(Section("CMP-SOP-004", None), False, id="a passage without a number"),
    ],
)
def test_a_passage_answers_its_section_or_one_inside_it(found: Section, answers: bool) -> None:
    assert recall_at(1, (found,), (A_42,)) == (1.0 if answers else 0.0)


def test_a_question_with_nothing_to_find_scores_full_marks() -> None:
    # Out-of-scope questions are not scored by a run; the metrics still say what they mean.
    assert (recall_at(5, RANKED, ()), ndcg_at(10, RANKED, ())) == (1.0, 1.0)
