"""Record the vectors the embeddings simulator replays: ``uv run poe embeddings-record``.

Every passage of the corpus (chunked exactly as ingestion chunks it, with the same contextual
prefix) and every golden question is an input. Inputs already recorded are kept; the rest are
embedded by the real OpenAI API (``OPENAI_API_KEY``, read from the environment or ``.env``),
and the shards are rewritten with exactly the inputs needed, so a vector nothing uses drops out.
The whole corpus costs a few US cents. ``--check`` only reports what is missing.
"""

import argparse
import asyncio
import os
import sys
from pathlib import Path

import httpx
import yaml

from embeddings_sim.recordings import Recordings, key
from embeddings_sim.settings import RECORDINGS
from ingest_worker.prepare import prepare
from kosha_embeddings import (
    DIMENSIONS,
    MODEL,
    DailySpendCap,
    Embedder,
    InMemorySpendLedger,
    RequestLimiter,
    embedder_policy,
    passage_input,
)

ROOT = Path(__file__).parents[1]
CORPUS = ROOT / "corpus"
GOLDEN = ROOT / "packages" / "kosha-corpus" / "golden"
_SUFFIXES = frozenset({".md", ".pdf", ".docx", ".html", ".yaml"})


def inputs() -> list[str]:
    """Every text the corpus and the golden set will ask to embed, in a stable order."""
    texts: list[str] = []
    for path in sorted(p for p in CORPUS.rglob("*") if p.suffix in _SUFFIXES):
        prepared = prepare(path.read_bytes(), path.name)
        texts += [
            passage_input(prepared.document.title, chunk.section_path, chunk.content)
            for chunk in prepared.chunks
        ]
    for path in sorted(GOLDEN.glob("*.yaml")):
        texts += [str(item["question"]) for item in yaml.safe_load(path.read_text("utf-8"))]
    return list(dict.fromkeys(texts))


def _api_key() -> str:
    found = os.environ.get("OPENAI_API_KEY")
    env = ROOT / ".env"
    if not found and env.exists():
        for line in env.read_text("utf-8").splitlines():
            if line.startswith("OPENAI_API_KEY="):
                found = line.split("=", 1)[1].strip().strip("'\"")
    if not found:
        sys.exit("OPENAI_API_KEY is not set (environment or .env)")
    return found.strip()  # a .env saved on Windows ends each line in \r


async def _embed(texts: list[str]) -> list[list[float]]:
    async with httpx.AsyncClient(base_url="https://api.openai.com/v1", timeout=60) as http:
        embedder = Embedder(
            http=http,
            api_key=_api_key(),
            policy=embedder_policy(attempt_cap_s=60),
            limiter=RequestLimiter(requests_per_minute=500, tokens_per_minute=1_000_000),
            spend=DailySpendCap(InMemorySpendLedger(), tokens_per_day=5_000_000),
        )
        return await embedder.embed(texts)


def main() -> None:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--check", action="store_true", help="report missing inputs and exit")
    args = parser.parse_args()
    needed = {key(MODEL, DIMENSIONS, text): text for text in inputs()}
    recorded = Recordings.load(RECORDINGS)
    missing = [text for digest, text in needed.items() if digest not in recorded]
    sys.stdout.write(f"{len(needed)} inputs, {len(missing)} to record\n")
    if args.check:
        sys.exit(1 if missing else 0)
    if missing:
        for text, vector in zip(missing, asyncio.run(_embed(missing)), strict=True):
            recorded[key(MODEL, DIMENSIONS, text)] = vector
    Recordings.write(RECORDINGS, {digest: recorded[digest] for digest in needed})
    sys.stdout.write(f"{len(needed)} vectors in {RECORDINGS.relative_to(ROOT)}\n")


if __name__ == "__main__":
    main()
