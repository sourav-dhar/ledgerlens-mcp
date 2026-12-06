"""The evaluation's Markdown report and its badge (RAG LLD §5)."""

from collections.abc import Mapping

from kosha_evals.run import Metrics, Scores, Thresholds


def _row(name: str, m: Metrics) -> str:
    return (
        f"| {name} | {m.recall_at_5:.3f} | {m.recall_at_10:.3f} | {m.mrr:.3f} "
        f"| {m.ndcg_at_10:.3f} |"
    )


_HEAD = "| | recall@5 | recall@10 | MRR | nDCG@10 |\n|---|---|---|---|---|"


def render(
    scores: Scores, gates: Thresholds, ablations: Mapping[str, Metrics] | None = None
) -> str:
    """The run as Markdown: gates, scores by kind, ablations if run, then each miss."""
    o = scores.overall
    lines = [
        "# Retrieval evaluation",
        "",
        f"{scores.questions} golden questions with an answer in the corpus, asked through "
        "`/v1/kb/search` at each question's ceiling; out-of-scope questions are not scored.",
        "",
        "| Metric | Score | Gate |",
        "|---|---|---|",
        f"| recall@5 | {o.recall_at_5:.3f} | ≥ {gates.recall_at_5:.3f} |",
        f"| recall@10 | {o.recall_at_10:.3f} | |",
        f"| MRR | {o.mrr:.3f} | ≥ {gates.mrr:.3f} |",
        f"| nDCG@10 | {o.ndcg_at_10:.3f} | |",
        "",
        "## By kind of question",
        "",
        _HEAD.replace("| |", "| Kind |", 1),
        *(_row(kind, m) for kind, m in scores.by_kind.items()),
    ]
    if ablations:
        lines += [
            "",
            "## Ablations",
            "",
            "Each half of the fusion alone, the fusion, and the fallback that answers when the "
            "query cannot be embedded, scored the same way.",
            "",
            _HEAD.replace("| |", "| Ranking |", 1),
            *(_row(name, m) for name, m in ablations.items()),
        ]
    misses = scores.misses_at_5
    lines += ["", f"## Missed in the top five ({len(misses)})", ""]
    if misses:
        lines += ["| Question | Kind | Expected | recall@5 |", "|---|---|---|---|"]
        lines += [
            f"| {m.id} | {m.kind} | "
            + ", ".join(f"{s.doc_code} §{s.number}" for s in m.expected)
            + f" | {m.recall_at_5:.2f} |"
            for m in misses
        ]
    else:
        lines.append("None.")
    return "\n".join(lines) + "\n"


def badge(scores: Scores, gates: Thresholds) -> dict[str, object]:
    """A shields.io endpoint badge for recall@5."""
    value = scores.overall.recall_at_5
    return {
        "schemaVersion": 1,
        "label": "recall@5",
        "message": f"{value:.2f}",
        "color": "green" if value >= gates.recall_at_5 else "red",
    }
