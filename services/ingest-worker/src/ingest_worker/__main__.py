"""``python -m ingest_worker <command>``: the ingestion pipeline's commands.

- ``load <folder>``: ingest every corpus file under a folder directly (``poe corpus-load``).
  Each file is one transaction; a file that can never be a document is reported and the
  others still load, then the command exits non-zero. Unchanged files are skipped.
- ``upload <folder>``: put the corpus files in the corpus bucket (``poe corpus-upload``); the
  bucket's notifications queue them and the worker ingests them.
- ``poll``: consume the ingest queue as Lambda's event source would (the container's
  ``kosha-serve``).
- ``redrive``: move the messages parked in the dead-letter queue back (``poe redrive``).
"""

import argparse
import logging
import os
import sys
import time
from collections import Counter
from collections.abc import Callable, Sequence
from pathlib import Path
from typing import TYPE_CHECKING

import psycopg
from botocore.exceptions import BotoCoreError, ClientError

from ingest_worker.consumer import Consumer, poll, redrive
from ingest_worker.embedding import from_settings
from ingest_worker.prepare import PreparedDocument, UnreadableDocument, prepare
from ingest_worker.settings import CONNECT_TIMEOUT_S, MissingSettings, WorkerSettings, clients
from ingest_worker.store import Outcome, ingest, needs_write
from kosha_embeddings import EmbeddingsUnavailable

if TYPE_CHECKING:
    from mypy_boto3_s3.client import S3Client
    from mypy_boto3_sqs.client import SQSClient

BUCKET = "kosha-corpus"
_SUFFIXES = frozenset({".md", ".pdf", ".docx", ".html", ".yaml"})


def _say(message: str) -> None:
    sys.stdout.write(message + "\n")
    sys.stdout.flush()


def load(
    conn: psycopg.Connection,
    folder: Path,
    embed: Callable[[PreparedDocument, float | None], Sequence[Sequence[float]]] | None = None,
) -> Counter[str]:
    """Ingest every corpus file under ``folder``; with ``embed``, each document that needs a
    write is embedded first (a document already stored with its vectors costs nothing). A
    document that cannot be embedded now is stored for full-text search and counted; a later
    run adds its vectors."""
    counts: Counter[str] = Counter()
    for path in _files(folder):
        key = path.relative_to(folder).as_posix()
        try:
            prepared = prepare(path.read_bytes(), path.name)
        except UnreadableDocument as exc:
            _say(str(exc))
            counts["unreadable"] += 1
            continue
        vectors = None
        if embed is not None and needs_write(conn, prepared):
            try:
                vectors = embed(prepared, None)
            except EmbeddingsUnavailable as exc:
                _say(f"{path.name}: stored without vectors ({exc.reason})")
                counts["without vectors"] += 1
        outcome = ingest(conn, prepared, s3_uri=f"s3://{BUCKET}/{key}", vectors=vectors)
        counts[outcome.value] += 1
    return counts


def _files(folder: Path) -> list[Path]:
    return sorted(p for p in folder.rglob("*") if p.is_file() and p.suffix in _SUFFIXES)


def upload(s3: "S3Client", folder: Path, bucket: str) -> int:
    """Put every corpus file under ``folder`` in ``bucket``, keyed by its relative path."""
    files = _files(folder)
    for path in files:
        s3.put_object(
            Bucket=bucket, Key=path.relative_to(folder).as_posix(), Body=path.read_bytes()
        )
    return len(files)


def _queue_arn(sqs: "SQSClient", url: str) -> str:
    return sqs.get_queue_attributes(QueueUrl=url, AttributeNames=["QueueArn"])["Attributes"][
        "QueueArn"
    ]


def _poll(settings: WorkerSettings, *, retry_s: float = 5) -> None:
    try:
        database_url, queue_url = settings.required()
        embed = from_settings(settings, database_url)
    except MissingSettings as exc:
        sys.exit(str(exc))
    s3, sqs = clients()
    consumer = Consumer(
        s3=s3,
        sqs=sqs,
        queue_url=queue_url,
        connect=lambda: psycopg.connect(database_url, connect_timeout=CONNECT_TIMEOUT_S),
        backoff_base_s=settings.backoff_base_s,
        embed=embed,
    )
    while True:  # the queue may not exist yet, as when LocalStack restarts
        try:
            queue_arn = _queue_arn(sqs, queue_url)
            break
        except (BotoCoreError, ClientError) as exc:
            _say(f"waiting for {queue_url}: {exc}")
            time.sleep(retry_s)
    _say(f"polling {queue_url}")
    poll(consumer, queue_arn=queue_arn, heartbeat=settings.heartbeat_path, retry_s=retry_s)


def _redrive(settings: WorkerSettings) -> None:
    if not settings.ingest_queue_url or not settings.ingest_dlq_url:
        sys.exit("INGEST_QUEUE_URL and INGEST_DLQ_URL must both be set")
    _, sqs = clients()
    moved = redrive(
        sqs,
        dlq_arn=_queue_arn(sqs, settings.ingest_dlq_url),
        queue_arn=_queue_arn(sqs, settings.ingest_queue_url),
    )
    _say(f"{moved} message{'s' if moved != 1 else ''} moved back to the ingest queue")


def serve() -> None:
    """The container's ``kosha-serve``: poll until stopped, logging at ``LOG_LEVEL``."""
    logging.basicConfig(
        level=os.environ.get("LOG_LEVEL", "info").upper(),
        format="%(asctime)s %(levelname)s %(name)s %(message)s",
    )
    logging.getLogger("botocore").setLevel(logging.WARNING)
    _poll(WorkerSettings())


def main(argv: Sequence[str] | None = None) -> None:
    parser = argparse.ArgumentParser(prog="kosha-ingest", description=__doc__)
    commands = parser.add_subparsers(dest="command", required=True)
    commands.add_parser("load", help="ingest a folder of corpus files").add_argument(
        "folder", type=Path
    )
    up = commands.add_parser("upload", help="put a folder of corpus files in the bucket")
    up.add_argument("folder", type=Path)
    up.add_argument("--bucket", default=BUCKET)
    commands.add_parser("poll", help="consume the ingest queue until stopped")
    commands.add_parser("redrive", help="move parked messages back to the ingest queue")
    args = parser.parse_args(argv)
    match args.command:
        case "poll":
            _poll(WorkerSettings())
            return
        case "redrive":
            _redrive(WorkerSettings())
            return
        case _:
            pass
    if not args.folder.is_dir():
        sys.exit(f"{args.folder}: no such folder")
    if args.command == "upload":
        s3, _ = clients()
        _say(f"{upload(s3, args.folder, args.bucket)} files uploaded to s3://{args.bucket}")
        return
    url = os.environ.get("DATABASE_URL")
    if not url:
        sys.exit("DATABASE_URL is not set")
    try:
        embed = from_settings(WorkerSettings(), url)
    except MissingSettings as exc:
        sys.exit(str(exc))
    with psycopg.connect(url) as conn:
        counts = load(conn, args.folder, embed)
    loaded = (Outcome.INGESTED, Outcome.REPLACED, Outcome.UNCHANGED)
    summary = ", ".join(f"{counts[o.value]} {o.value}" for o in loaded)
    unreadable = counts["unreadable"]
    total = sum(counts.values())
    pending = counts["without vectors"]
    total -= pending  # counted once more above, alongside the outcome
    extra = (f", {unreadable} unreadable" if unreadable else "") + (
        f", {pending} without vectors" if pending else ""
    )
    _say(f"{total} files: {summary}{extra}")
    if unreadable:
        sys.exit(f"{unreadable} file{'s' if unreadable > 1 else ''} could not be ingested")
    if pending:  # stored for words, but hybrid search and the evaluations need the vectors
        sys.exit(f"{pending} file{'s' if pending > 1 else ''} stored without vectors; run again")


if __name__ == "__main__":
    main()
