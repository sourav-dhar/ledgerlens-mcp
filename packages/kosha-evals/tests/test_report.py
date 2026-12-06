"""The Markdown report: the gates, the scores overall and by kind of question, the ablations
when run, and each question missed in the top five with what was expected."""

from kosha_evals.golden import load
from kosha_evals.report import render
from kosha_evals.run import GATES, Metrics, Ranking, evaluate

QUESTIONS = load()


def test_the_report_shows_the_gates_the_kinds_the_ablations_and_the_misses() -> None:
    first = next(q for q in QUESTIONS if q.expected)
    scores = evaluate(
        QUESTIONS,
        lambda q: Ranking(() if q.id == first.id else q.expected),
    )
    ablations = {"vector": Metrics(0.8, 0.9, 0.7, 0.75), "hybrid": scores.overall}

    report = render(scores, GATES, ablations)

    assert "| recall@5 | 0.993 | ≥ 0.850 |" in report  # 134 of 135 answered
    assert "| version_trap |" in report
    assert "| vector | 0.800 | 0.900 | 0.700 | 0.750 |" in report
    expected = ", ".join(f"{s.doc_code} §{s.number}" for s in first.expected)
    assert f"| {first.id} | {first.kind} | {expected} |" in report
