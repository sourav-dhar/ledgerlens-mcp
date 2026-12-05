"""``python -m ingest_worker load <folder>``: ingest every corpus file under a folder.

Each file is prepared and written as one transaction; a file that can never be a document is
reported and the others still load, then the command exits non-zero. Running it again skips
every unchanged file, so it is safe to repeat. ``uv run poe corpus-load`` loads ``corpus/``.
"""

import argparse
import os
import sys
from collections import Counter
from collections.abc import Sequence
from pathlib import Path

import psycopg

from ingest_worker.prepare import UnreadableDocument, prepare
from ingest_worker.store import Outcome, ingest

BUCKET = "kosha-corpus"
_SUFFIXES = frozenset({".md", ".pdf", ".docx", ".html", ".yaml"})


def _say(message: str) -> None:
    sys.stdout.write(message + "\n")
    sys.stdout.flush()


def load(conn: psycopg.Connection, folder: Path) -> Counter[str]:
    counts: Counter[str] = Counter()
    for path in sorted(p for p in folder.rglob("*") if p.is_file() and p.suffix in _SUFFIXES):
        key = path.relative_to(folder).as_posix()
        try:
            prepared = prepare(path.read_bytes(), path.name)
        except UnreadableDocument as exc:
            _say(str(exc))
            counts["unreadable"] += 1
            continue
        counts[ingest(conn, prepared, s3_uri=f"s3://{BUCKET}/{key}").value] += 1
    return counts


def main(argv: Sequence[str] | None = None) -> None:
    parser = argparse.ArgumentParser(prog="kosha-ingest", description=__doc__)
    commands = parser.add_subparsers(dest="command", required=True)
    commands.add_parser("load", help="ingest a folder of corpus files").add_argument(
        "folder", type=Path
    )
    args = parser.parse_args(argv)
    if not args.folder.is_dir():
        sys.exit(f"{args.folder}: no such folder")
    url = os.environ.get("DATABASE_URL")
    if not url:
        sys.exit("DATABASE_URL is not set")
    with psycopg.connect(url) as conn:
        counts = load(conn, args.folder)
    summary = ", ".join(f"{counts[o.value]} {o.value}" for o in Outcome)
    unreadable = counts["unreadable"]
    total = sum(counts.values())
    _say(f"{total} files: {summary}" + (f", {unreadable} unreadable" if unreadable else ""))
    if unreadable:
        sys.exit(f"{unreadable} file{'s' if unreadable > 1 else ''} could not be ingested")


if __name__ == "__main__":
    main()
