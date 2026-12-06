"""``python -m kosha_evals retrieval``: ask every golden question of core-api, score it, write
the report and badge, and exit 1 when the run fails its gates (RAG LLD §5).

With ``--ablations`` it also ranks each question by each half of the fusion alone, straight
through core-api's query on ``DATABASE_URL``, embedding the questions at ``EMBEDDINGS_BASE_URL``.
"""

import argparse
import asyncio
import json
import os
import sys
from collections.abc import Sequence
from pathlib import Path

import httpx

from kosha_evals.ablation import Embed, ablate
from kosha_evals.answers import ANSWER_GATES, evaluate_answers, render_answers
from kosha_evals.golden import GoldenQuestion, load
from kosha_evals.live import EVAL_MODEL, ChatWriter, Drift, drift, prefix_ablation
from kosha_evals.report import badge, render
from kosha_evals.run import GATES, Metrics, evaluate
from kosha_evals.stack import CoreApiSearch

CORPUS = Path(__file__).parents[4] / "corpus"

LOCAL_SIGNING_KEY = "kosha-local-only-signing-key-not-secret"


def _parser() -> argparse.ArgumentParser:
    parser = argparse.ArgumentParser(prog="python -m kosha_evals")
    commands = parser.add_subparsers(dest="command", required=True)
    retrieval = commands.add_parser("retrieval", help="Score retrieval over the golden set")
    retrieval.add_argument("--core-api", default="http://127.0.0.1:8701")
    retrieval.add_argument("--out", type=Path, default=Path("evals"))
    retrieval.add_argument("--ablations", action="store_true")
    live = commands.add_parser(
        "live", help="With the real OpenAI API: drift, the prefix ablation and answer quality"
    )
    live.add_argument("--core-api", default="http://127.0.0.1:8701")
    live.add_argument("--out", type=Path, default=Path("evals-out"))
    live.add_argument("--model", default=EVAL_MODEL)
    return parser


def question_embedder(
    base_url: str, api_key: str, *, transport: httpx.AsyncBaseTransport | None = None
) -> Embed:
    """Embeds the questions at ``base_url`` (OpenAI, or the simulator replaying it)."""
    from kosha_embeddings import (  # noqa: PLC0415 (only an ablation run embeds)
        DailySpendCap,
        Embedder,
        InMemorySpendLedger,
        RequestLimiter,
        embedder_policy,
    )

    async def embed(texts: Sequence[str]) -> list[list[float]]:
        async with httpx.AsyncClient(base_url=base_url, timeout=30, transport=transport) as http:
            embedder = Embedder(
                http=http,
                api_key=api_key,
                policy=embedder_policy(attempts=3, attempt_cap_s=20.0),
                limiter=RequestLimiter(requests_per_minute=500, tokens_per_minute=1_000_000),
                spend=DailySpendCap(InMemorySpendLedger(), tokens_per_day=1_000_000),
            )
            return await embedder.embed(texts)

    return embed


DRIFT_FLOOR = 0.99
"""The least cosine a live question vector may have with its recording before CI's replayed
vectors are considered stale (float16 storage alone stays above 0.999)."""


def _number(section_path: str | None) -> str | None:
    """The innermost section number in a section path, as a citation names it."""
    innermost = (section_path or "").split(" › ")[-1]  # noqa: RUF001 (plan v0.2's separator)
    first = innermost.split(" ", 1)[0]
    return first if first[:1].isdigit() else None


def _corpus_passages() -> list[tuple[str, str | None, str]]:  # pragma: no cover (live run)
    """Every corpus chunk as ingestion embeds it: (doc_code, section number, input)."""
    from ingest_worker.prepare import prepare  # noqa: PLC0415 (the live run only)
    from kosha_embeddings import passage_input  # noqa: PLC0415

    found: list[tuple[str, str | None, str]] = []
    for path in sorted(p for p in CORPUS.rglob("*") if p.is_file()):
        prepared = prepare(path.read_bytes(), path.name)
        found += [
            (
                prepared.document.doc_code,
                _number(chunk.section_path),
                passage_input(prepared.document.title, chunk.section_path, chunk.content),
            )
            for chunk in prepared.chunks
        ]
    return found


async def _live(
    args: argparse.Namespace, search: CoreApiSearch
) -> list[str]:  # pragma: no cover (the evaluation workflow runs it, with the real API)
    """The live run's three parts; returns why it failed, if it did."""
    from embeddings_sim.recordings import Recordings, key  # noqa: PLC0415
    from embeddings_sim.settings import Settings as SimSettings  # noqa: PLC0415
    from kosha_embeddings import DIMENSIONS, MODEL  # noqa: PLC0415
    from kosha_evals.deepeval_judge import DeepEvalJudge  # noqa: PLC0415  # pyright: ignore[reportMissingImports]

    api_key = os.environ["OPENAI_API_KEY"].strip()  # a .env saved on Windows ends in \r
    questions = load()
    embed = question_embedder("https://api.openai.com/v1", api_key)
    recordings = Recordings.load(SimSettings().recordings_dir)
    found = await drift(
        [q for q in questions if q.expected],
        embed,
        lambda text: recordings.get(key(MODEL, DIMENSIONS, text)),
    )
    prefix = await prefix_ablation(
        questions, _corpus_passages(), embed, bare=lambda text: text.split("\n\n", 1)[-1]
    )

    async def retrieve(question: GoldenQuestion) -> Sequence[str]:
        return search(question).passages[:5]

    async with httpx.AsyncClient(base_url="https://api.openai.com/v1") as http:
        writer = ChatWriter(http=http, api_key=api_key, model=args.model)
        judge = DeepEvalJudge(args.model, api_key)  # pyright: ignore[reportUnknownVariableType]
        answers = await evaluate_answers(questions, retrieve, writer, judge)  # pyright: ignore[reportUnknownArgumentType]
    report = render_answers(answers, ANSWER_GATES) + "\n" + live_findings(found, prefix)
    (args.out / "live.md").write_text(report, "utf-8")
    failed = answers.failures(ANSWER_GATES)
    if below := found.below(DRIFT_FLOOR):
        failed.append(f"{len(below)} question vectors drifted below {DRIFT_FLOOR}: {below[:5]}")
    if found.unrecorded:
        failed.append(f"{len(found.unrecorded)} questions unrecorded: poe embeddings-record")
    return failed


def live_findings(found: Drift, prefix: dict[str, Metrics]) -> str:
    """The drift and prefix sections of the live report."""
    rows = "\n".join(
        f"| {name} | {m.recall_at_5:.3f} | {m.recall_at_10:.3f} | {m.mrr:.3f} "
        f"| {m.ndcg_at_10:.3f} |"
        for name, m in prefix.items()
    )
    return (
        "## Drift\n\n"
        "The least cosine between a golden question's live vector and the one CI replays: "
        f"{found.least:.4f} (floor {DRIFT_FLOOR}).\n\n"
        "## Contextual prefix (vector-only, the whole corpus)\n\n"
        "| Passages embedded | recall@5 | recall@10 | MRR | nDCG@10 |\n|---|---|---|---|---|\n"
        f"{rows}\n"
    )


def main(
    argv: Sequence[str] | None = None,
    *,
    transport: httpx.BaseTransport | None = None,
    embeddings_transport: httpx.AsyncBaseTransport | None = None,
) -> int:
    args = _parser().parse_args(argv)
    if args.command == "live":  # pragma: no cover (the evaluation workflow runs it)
        args.out.mkdir(parents=True, exist_ok=True)
        with httpx.Client(base_url=args.core_api, timeout=30, transport=transport) as http:
            search = CoreApiSearch(
                http=http, signing_key=os.environ.get("INTERNAL_SIGNING_KEY", LOCAL_SIGNING_KEY)
            )
            failed = asyncio.run(_live(args, search))
        for reason in failed:
            print(f"gate failed: {reason}", file=sys.stderr)  # noqa: T201
        return 1 if failed else 0
    questions = load()
    with httpx.Client(base_url=args.core_api, timeout=30, transport=transport) as http:
        search = CoreApiSearch(
            http=http, signing_key=os.environ.get("INTERNAL_SIGNING_KEY", LOCAL_SIGNING_KEY)
        )
        scores = evaluate(questions, search)
    ablations = None
    if args.ablations:
        embed = question_embedder(
            os.environ["EMBEDDINGS_BASE_URL"],
            os.environ.get("OPENAI_API_KEY", "local-simulator").strip(),
            transport=embeddings_transport,
        )
        found = asyncio.run(ablate(questions, database_url=os.environ["DATABASE_URL"], embed=embed))
        ablations = {str(mode): metrics for mode, metrics in found.items()}
    args.out.mkdir(parents=True, exist_ok=True)
    (args.out / "retrieval.md").write_text(render(scores, GATES, ablations), "utf-8")
    (args.out / "retrieval-badge.json").write_text(json.dumps(badge(scores, GATES)) + "\n", "utf-8")
    o = scores.overall
    print(  # noqa: T201 (a command's summary)
        f"{scores.questions} questions: recall@5 {o.recall_at_5:.3f}, recall@10 "
        f"{o.recall_at_10:.3f}, MRR {o.mrr:.3f}, nDCG@10 {o.ndcg_at_10:.3f}; "
        f"{len(scores.misses_at_5)} missed in the top five"
    )
    failed = scores.failures(GATES)
    for reason in failed:
        print(f"gate failed: {reason}", file=sys.stderr)  # noqa: T201
    return 1 if failed else 0


if __name__ == "__main__":
    sys.exit(main())
