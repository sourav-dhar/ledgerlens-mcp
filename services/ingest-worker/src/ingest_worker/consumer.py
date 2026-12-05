"""The ingest queue's consumer: S3 notifications in, documents in the knowledge base out.

``Consumer.handle`` takes the event Lambda's SQS source sends and answers with the messages
that failed (``ReportBatchItemFailures``), so only those return to the queue. The local
poller (``python -m ingest_worker poll``) receives messages itself and calls the same method,
so the code under test is the code that runs on Lambda.
"""

import hashlib
import json
import logging
import time
from collections.abc import Callable, Sequence
from dataclasses import dataclass
from datetime import UTC, datetime, timedelta
from pathlib import Path, PurePath
from typing import TYPE_CHECKING, Any
from urllib.parse import unquote_plus

import psycopg
from botocore.exceptions import BotoCoreError, ClientError

from ingest_worker.prepare import MAX_FILE_BYTES, PreparedDocument, UnreadableDocument
from ingest_worker.sandbox import ReadDeadline, prepare_isolated
from ingest_worker.settings import POLL_WAIT_S
from ingest_worker.store import Outcome, ingest, needs_write, seen
from kosha_embeddings import EmbeddingsUnavailable, Reason

if TYPE_CHECKING:
    from mypy_boto3_s3.client import S3Client
    from mypy_boto3_sqs.client import SQSClient
    from mypy_boto3_sqs.type_defs import MessageTypeDef

logger = logging.getLogger(__name__)


def lambda_event(messages: Sequence["MessageTypeDef"], queue_arn: str) -> dict[str, Any]:
    """Messages from ``ReceiveMessage`` in the shape Lambda's SQS event source delivers."""
    return {
        "Records": [
            {
                "messageId": m.get("MessageId", ""),
                "receiptHandle": m.get("ReceiptHandle", ""),
                "body": m.get("Body", ""),
                "attributes": dict(m.get("Attributes", {})),
                "eventSource": "aws:sqs",
                "eventSourceARN": queue_arn,
            }
            for m in messages
        ]
    }


BACKOFF_CAP_S = 900
"""Fifteen minutes: the longest a transient failure hides its message (resilience §10)."""


def backoff(receive_count: int, *, base_s: int = 30, cap_s: int = BACKOFF_CAP_S) -> int:
    """Seconds to hide a message after its ``receive_count``-th attempt failed for a reason
    that may pass: 30 s, 60 s, 120 s ... up to 15 minutes, so a short outage is retried with
    backoff instead of using up ``maxReceiveCount`` in seconds."""
    return min(base_s * 2 ** max(receive_count - 1, 0), cap_s)


def vectors_retry_s(reason: Reason, receive_count: int, *, now: datetime, base_s: int = 30) -> int:
    """How long a document stored without vectors waits before its message returns: at once
    the first time an invocation ran out of time (the next has its full time), until 00:00
    UTC when the day's cap is spent (at most ``MAX_VECTORS_WAIT_S``), and the usual backoff
    otherwise, including running out of time again, which a slow OpenAI would repeat."""
    if reason == "deadline" and receive_count <= 1:
        return 0
    if reason == "spend_cap":
        midnight = datetime.combine(now.date() + timedelta(days=1), datetime.min.time(), UTC)
        return min(int((midnight - now).total_seconds()) + 1, MAX_VECTORS_WAIT_S)
    return backoff(receive_count, base_s=base_s)


def _permanent(exc: Exception) -> bool:
    """A failure no retry can fix: the file, or the notification, is wrong."""
    malformed = json.JSONDecodeError | KeyError | TypeError | AttributeError
    if isinstance(exc, UnreadableDocument | malformed):
        return True
    return isinstance(exc, ClientError) and _code(exc) == "NoSuchBucket"


def _code(exc: ClientError) -> str:
    return str(exc.response.get("Error", {}).get("Code", ""))


INGESTED_SUFFIXES = frozenset({".md", ".pdf", ".docx", ".html", ".yaml"})
"""What the bucket may hold that ingestion reads. Anything else (a folder marker, a file a
sync tool left behind) is acknowledged and logged, not parked: it is not a failed document."""

MAX_VECTORS_WAIT_S = 39_600
"""The longest a message waits for the daily cap to reset: 11 hours. SQS refuses a visibility
that ends more than 12 hours after the message was received, and an invocation may already
have held it for up to 15 minutes."""


class VectorsPending(Exception):  # noqa: N818 (a state, not an error of the code)
    """The document is stored for full-text search, but embedding it failed (``reason``); its
    message goes back to the queue so a later delivery adds the vectors."""

    def __init__(self, reason: Reason, key: str) -> None:
        super().__init__(f"{key}: stored without vectors ({reason}); vectors pending")
        self.reason: Reason = reason


MIN_REMAINING_MS = 15_000
"""Lambda time a record needs to be worth starting. A read is also given only what is left
(less ``WRITE_RESERVE_MS``), so a slow file cannot run the invocation past its timeout: it is
cut short and returned at once for an invocation with time to spare."""
WRITE_RESERVE_MS = 5_000
"""Time kept back from a read for the database write that follows it."""


def redrive(sqs: "SQSClient", *, dlq_arn: str, queue_arn: str, wait_s: float = 30) -> int:
    """Move every message parked in the dead-letter queue back to the queue (an SQS message
    move task), once the cause is fixed; ``poe redrive`` runs it. Returns how many moved."""
    sqs.start_message_move_task(SourceArn=dlq_arn, DestinationArn=queue_arn)
    deadline = time.monotonic() + wait_s
    while time.monotonic() < deadline:
        tasks = sqs.list_message_move_tasks(SourceArn=dlq_arn, MaxResults=1)["Results"]
        status = tasks[0].get("Status") if tasks else None
        if status == "COMPLETED":
            return int(tasks[0].get("ApproximateNumberOfMessagesMoved", 0))
        if status in ("FAILED", "CANCELLED"):
            msg = f"the message move task {status.lower()}: {tasks[0].get('FailureReason', '')}"
            raise RuntimeError(msg)
        time.sleep(0.5)
    msg = f"the message move task from {dlq_arn} did not finish in {wait_s} s"
    raise TimeoutError(msg)


_CROCKFORD = "0123456789ABCDEFGHJKMNPQRSTVWXYZ"


@dataclass(frozen=True)
class _Object:
    bucket: str
    key: str
    etag: str
    identity: str
    """What tells this upload from another of the same key: S3's sequencer, the object's
    ETag and the event time. The sequencer alone is not enough (LocalStack repeats it)."""

    @property
    def event_id(self) -> str:
        """A stable ``evt_`` identifier for this S3 event: the same notification delivered
        twice names the same event, and a new upload of the key does not. Shaped like a
        prefixed ULID so ``ops.processed_events`` accepts it."""
        digest = int.from_bytes(
            hashlib.sha256(f"{self.bucket}\n{self.key}\n{self.identity}".encode()).digest()
        )
        chars = [_CROCKFORD[(digest >> (5 * i)) & 31] for i in range(25)]
        return "evt_" + _CROCKFORD[digest % 8] + "".join(chars)


def _objects(body: str) -> list[_Object]:
    """The objects an S3 notification announces; none for S3's own test event."""
    notification: dict[str, Any] = json.loads(body)
    return [
        _Object(
            bucket=record["s3"]["bucket"]["name"],
            # S3 URL-encodes keys in notifications ("@" arrives as "%40", a space as "+").
            key=unquote_plus(record["s3"]["object"]["key"]),
            etag=str(record["s3"]["object"].get("eTag", "")).strip('"'),
            identity="\n".join(
                str(part)
                for part in (
                    record["s3"]["object"].get("sequencer", ""),
                    record["s3"]["object"].get("eTag", ""),
                    record["s3"]["object"].get("versionId", ""),
                    record.get("eventTime", ""),
                )
            ),
        )
        for record in notification.get("Records", [])
    ]


@dataclass
class Consumer:
    s3: "S3Client"
    sqs: "SQSClient"
    queue_url: str
    connect: Callable[[], psycopg.Connection]
    backoff_base_s: int = 30
    read: Callable[[bytes, str, float | None], PreparedDocument] = prepare_isolated
    """How a downloaded file is read: in a memory- and time-limited child process, because the
    bucket's files are untrusted. Tests of the queue logic may read in-process."""
    embed: Callable[[PreparedDocument, float | None], Sequence[Sequence[float]]] | None = None
    """One vector per chunk within the seconds given (``embedding.ChunkEmbedder``); asked
    only when a write is due. Without it, documents are stored for full-text search alone."""

    def handle(
        self, event: dict[str, Any], remaining_ms: Callable[[], int] | None = None
    ) -> dict[str, list[dict[str, str]]]:
        """Process each message; report the ones that failed so only they return.

        A transient failure hides its message for ``backoff(receive count)``; a permanent one
        returns it at once, so it reaches the dead-letter queue after ``maxReceiveCount``
        quick receives instead of waiting out the backoff each time. With ``remaining_ms``
        (Lambda's clock), a record is not started with less than ``MIN_REMAINING_MS`` left:
        it returns at once instead of timing out the whole batch."""
        failures: list[dict[str, str]] = []
        for record in event.get("Records", []):
            if remaining_ms is not None and remaining_ms() < MIN_REMAINING_MS:
                self._return(record, 0, "not started: the invocation is about to time out")
                failures.append({"itemIdentifier": record["messageId"]})
                continue
            try:
                self._process(record, remaining_ms)
            except ReadDeadline as exc:  # the invocation's time, not the file: next one, at once
                self._return(record, 0, str(exc))
                failures.append({"itemIdentifier": record["messageId"]})
            except VectorsPending as exc:  # stored for words; back for its vectors
                receives = int(record.get("attributes", {}).get("ApproximateReceiveCount", 1))
                hide_s = vectors_retry_s(
                    exc.reason, receives, now=datetime.now(UTC), base_s=self.backoff_base_s
                )
                self._return(record, hide_s, str(exc))
                failures.append({"itemIdentifier": record["messageId"]})
            except Exception as exc:  # each failure is classified, logged and reported
                permanent = _permanent(exc)
                receives = int(record.get("attributes", {}).get("ApproximateReceiveCount", 1))
                hide_s = 0 if permanent else backoff(receives, base_s=self.backoff_base_s)
                kind = "permanent" if permanent else "transient"
                self._return(record, hide_s, f"{kind} failure on receive {receives}: {exc}")
                failures.append({"itemIdentifier": record["messageId"]})
        return {"batchItemFailures": failures}

    def _return(self, record: dict[str, Any], hide_s: int, why: str) -> None:
        """Hide ``record`` for ``hide_s`` before it returns. If SQS refuses, the message
        still returns when its visibility timeout ends, so the batch carries on."""
        logger.warning("message %s returns in %d s, %s", record["messageId"], hide_s, why)
        try:
            self.sqs.change_message_visibility(
                QueueUrl=self.queue_url,
                ReceiptHandle=record["receiptHandle"],
                VisibilityTimeout=hide_s,
            )
        except (BotoCoreError, ClientError) as exc:
            logger.warning("could not change the visibility of %s: %s", record["messageId"], exc)

    def _process(self, record: dict[str, Any], remaining_ms: Callable[[], int] | None) -> None:
        for found in _objects(record["body"]):
            suffix = PurePath(found.key).suffix.lower()
            if found.key.endswith("/") or suffix not in INGESTED_SUFFIXES:
                logger.info("ignored %s: not a corpus document", found.key)
                continue
            with self.connect() as conn:
                # Before the download, so a redelivery costs no transfer or parse.
                if seen(conn, found.event_id):
                    logger.info("duplicate %s (%s)", found.key, found.event_id)
                    continue
                data = self._download(found)
                if data is None:
                    continue
                # The read may use what the invocation has left, less time to write the result.
                wall_s = (remaining_ms() - WRITE_RESERVE_MS) / 1000 if remaining_ms else None
                prepared = self.read(data, found.key.rsplit("/", 1)[-1], wall_s)
                vectors = None
                if self.embed is not None and needs_write(conn, prepared):
                    left_s = (remaining_ms() - WRITE_RESERVE_MS) / 1000 if remaining_ms else None
                    try:
                        vectors = self.embed(prepared, left_s)
                    except EmbeddingsUnavailable as exc:
                        if self._store_for_words(conn, found, prepared) is not Outcome.STALE:
                            raise VectorsPending(exc.reason, found.key) from exc
                        logger.info("stale %s (%s): superseded", found.key, found.event_id)
                        continue
                outcome = ingest(
                    conn,
                    prepared,
                    s3_uri=f"s3://{found.bucket}/{found.key}",
                    event_id=found.event_id,
                    is_current=lambda found=found: self._current(found),
                    vectors=vectors,
                )
            logger.info("%s %s (%s)", outcome.value, found.key, found.event_id)

    def _store_for_words(
        self, conn: psycopg.Connection, found: _Object, prepared: PreparedDocument
    ) -> Outcome:
        """Store the document without vectors, so it is searchable by words at once. The
        event is not recorded as applied: its next delivery embeds the document and rewrites
        it with its vectors. A stale event (a newer upload replaced the object) stores
        nothing, and its newer event owns the document."""
        outcome = ingest(
            conn,
            prepared,
            s3_uri=f"s3://{found.bucket}/{found.key}",
            is_current=lambda: self._current(found),
        )
        logger.info("%s %s for words alone; its vectors are pending", outcome.value, found.key)
        return outcome

    def _download(self, found: _Object) -> bytes | None:
        """The object's bytes, read no further than ingestion's size limit; ``None`` if it was
        deleted before it could be read (nothing to ingest, nothing to park)."""
        try:
            response = self.s3.get_object(Bucket=found.bucket, Key=found.key)
        except ClientError as exc:
            if _code(exc) == "NoSuchKey":
                logger.info("ignored %s: deleted before it was read", found.key)
                return None
            raise
        body = response["Body"]
        try:
            size = response.get("ContentLength", 0)
            if size > MAX_FILE_BYTES:
                msg = f"{found.key}: {size:,} bytes, larger than {MAX_FILE_BYTES:,}"
                raise UnreadableDocument(msg)
            return body.read(MAX_FILE_BYTES + 1)  # a length that lies is caught by prepare
        finally:
            body.close()

    def _current(self, found: _Object) -> bool:
        """Whether the object still has the ETag the event announced. An event overtaken by a
        newer upload of the same key must not write the older bytes over the newer ones."""
        if not found.etag:
            return True
        try:
            etag = self.s3.head_object(Bucket=found.bucket, Key=found.key)["ETag"].strip('"')
        except ClientError as exc:
            if _code(exc) in ("404", "NoSuchKey"):
                return False
            raise
        return etag == found.etag


def poll(
    consumer: Consumer,
    *,
    queue_arn: str,
    rounds: int | None = None,
    wait_s: int = POLL_WAIT_S,
    heartbeat: Path | None = None,
    retry_s: float = 5,
) -> None:
    """Receive and handle batches as Lambda's event source would: up to five messages per
    round (the LLD's batch size), long polling, and the handled ones deleted. Runs for
    ``rounds`` rounds, or until the process is stopped.

    A round that cannot reach the queue is logged and retried after ``retry_s``; the
    heartbeat is touched only after a round that reached it, so the container reports
    unhealthy while the queue is out of reach, and recovers on its own when it is back."""
    done = 0
    while rounds is None or done < rounds:
        done += 1
        try:
            messages = consumer.sqs.receive_message(
                QueueUrl=consumer.queue_url,
                MaxNumberOfMessages=5,
                WaitTimeSeconds=wait_s,
                MessageSystemAttributeNames=["ApproximateReceiveCount"],
            ).get("Messages", [])
        except (BotoCoreError, ClientError) as exc:
            logger.warning("cannot receive from %s, retrying: %s", consumer.queue_url, exc)
            time.sleep(retry_s)
            continue
        if messages:
            failed = {
                f["itemIdentifier"]
                for f in consumer.handle(lambda_event(messages, queue_arn))["batchItemFailures"]
            }
            for message in messages:
                if message.get("MessageId") not in failed:
                    consumer.sqs.delete_message(
                        QueueUrl=consumer.queue_url,
                        ReceiptHandle=message.get("ReceiptHandle", ""),
                    )
        if heartbeat is not None:
            heartbeat.touch()
