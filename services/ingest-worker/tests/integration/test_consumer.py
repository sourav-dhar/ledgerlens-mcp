"""The queue consumer, against S3 and SQS in LocalStack and the scratch database.

Objects are uploaded to a bucket whose notifications feed the queue, as in AWS; each test
receives the messages and hands them to the consumer in the shape Lambda would.
"""

import hashlib
import io
import json
import time
from collections.abc import Callable
from dataclasses import dataclass
from pathlib import Path
from typing import TYPE_CHECKING, Any, cast

import psycopg
import pytest
from corpus_files import corpus_file
from httpx import AsyncClient
from localstack_container import MAX_RECEIVES, IngestQueue

from ingest_worker.consumer import Consumer, lambda_event, poll, redrive
from ingest_worker.handler import _consumer, handler  # pyright: ignore[reportPrivateUsage]
from ingest_worker.prepare import PreparedDocument
from kosha_embeddings import EmbeddingsUnavailable, Reason

if TYPE_CHECKING:
    from mypy_boto3_s3.client import S3Client
    from mypy_boto3_sqs.client import SQSClient
    from mypy_boto3_sqs.type_defs import MessageTypeDef

pytestmark = [pytest.mark.integration, pytest.mark.anyio]


@dataclass
class Pipeline:
    """A bucket that notifies a queue, and the consumer of that queue."""

    s3: "S3Client"
    sqs: "SQSClient"
    bucket: str
    queue: IngestQueue
    consumer: Consumer

    def upload(self, key: str, body: bytes) -> None:
        self.s3.put_object(Bucket=self.bucket, Key=key, Body=body)

    def receive(self, wait_s: int = 10) -> dict[str, Any]:
        """The next document notifications on the queue, as the Lambda event SQS would send.

        S3 announces a new notification configuration with a test event, which may arrive in
        a receive of its own; it is deleted here so a test hands the consumer documents only.
        """
        deadline = time.monotonic() + wait_s
        while True:  # at least one receive, however short the wait
            received = self.sqs.receive_message(
                QueueUrl=self.queue.url,
                MaxNumberOfMessages=5,
                WaitTimeSeconds=min(1, wait_s),
                MessageSystemAttributeNames=["ApproximateReceiveCount"],
            ).get("Messages", [])
            documents: list[MessageTypeDef] = []
            for message in received:
                if "s3:TestEvent" in message.get("Body", ""):
                    self.sqs.delete_message(
                        QueueUrl=self.queue.url, ReceiptHandle=message.get("ReceiptHandle", "")
                    )
                else:
                    documents.append(message)
            if documents or time.monotonic() >= deadline:
                return lambda_event(documents, self.queue.arn)


@pytest.fixture
def pipeline(
    s3: "S3Client",
    sqs: "SQSClient",
    notifying_bucket: str,
    ingest_queue: IngestQueue,
    api_database_url: str,
) -> Pipeline:
    consumer = Consumer(
        s3=s3,
        sqs=sqs,
        queue_url=ingest_queue.url,
        connect=lambda: psycopg.connect(api_database_url),
        backoff_base_s=1,
    )
    return Pipeline(s3, sqs, notifying_bucket, ingest_queue, consumer)


async def _search(api: AsyncClient, word: str) -> list[str]:
    response = await api.get("/v1/kb/search", params={"q": word})
    assert response.status_code == 200, response.text
    return [r["doc_code"] for r in response.json()["results"]]


async def test_an_uploaded_document_is_ingested_from_its_notification(
    api: AsyncClient, pipeline: Pipeline
) -> None:
    pipeline.upload("compliance/CMP-SOP-991@1.0.md", corpus_file("CMP-SOP-991", "sapodilla"))

    result = pipeline.consumer.handle(pipeline.receive())

    assert result == {"batchItemFailures": []}
    assert await _search(api, "sapodilla") == ["CMP-SOP-991"]


async def test_a_second_delivery_of_one_event_has_no_effect(
    api: AsyncClient, pipeline: Pipeline
) -> None:
    key = "compliance/CMP-SOP-992@1.0.md"
    pipeline.upload(key, corpus_file("CMP-SOP-992", "pitanga"))
    first = pipeline.receive()
    pipeline.consumer.handle(first)
    # The object changes without a notification, then SQS delivers the first event again.
    pipeline.s3.put_bucket_notification_configuration(
        Bucket=pipeline.bucket, NotificationConfiguration={}
    )
    pipeline.upload(key, corpus_file("CMP-SOP-992", "carambola"))
    [delivered] = first["Records"]
    pipeline.sqs.send_message(QueueUrl=pipeline.queue.url, MessageBody=delivered["body"])

    result = pipeline.consumer.handle(pipeline.receive())

    assert result == {"batchItemFailures": []}
    assert await _search(api, "carambola") == []
    assert await _search(api, "pitanga") == ["CMP-SOP-992"]


def _flaky(url: str, failures: int) -> Callable[[], psycopg.Connection]:
    """Connects like the real thing after ``failures`` refused connections."""
    left = [failures]

    def connect() -> psycopg.Connection:
        if left[0]:
            left[0] -= 1
            raise psycopg.OperationalError("connection reset by peer (injected)")
        return psycopg.connect(url)

    return connect


async def test_a_transient_failure_hides_the_message_longer_on_each_receive(
    api: AsyncClient, pipeline: Pipeline, api_database_url: str
) -> None:
    pipeline.consumer.connect = _flaky(api_database_url, failures=2)
    pipeline.upload("compliance/CMP-SOP-993@1.0.md", corpus_file("CMP-SOP-993", "duku"))

    first = pipeline.consumer.handle(pipeline.receive())
    assert pipeline.receive(wait_s=0)["Records"] == []  # hidden for 1 s
    second = pipeline.consumer.handle(pipeline.receive(wait_s=3))  # receive count 2
    hidden_until = time.monotonic() + 1.5
    while time.monotonic() < hidden_until:  # now hidden for 2 s
        assert pipeline.receive(wait_s=0)["Records"] == []
    third = pipeline.consumer.handle(pipeline.receive(wait_s=3))

    assert len(first["batchItemFailures"]) == len(second["batchItemFailures"]) == 1
    assert third == {"batchItemFailures": []}
    assert await _search(api, "duku") == ["CMP-SOP-993"]


def _parked(pipeline: Pipeline) -> list[str]:
    """The bodies waiting in the dead-letter queue."""
    received = pipeline.sqs.receive_message(
        QueueUrl=pipeline.queue.dlq_url, MaxNumberOfMessages=10, WaitTimeSeconds=1
    ).get("Messages", [])
    for message in received:  # put back at once, so a later look sees them too
        pipeline.sqs.change_message_visibility(
            QueueUrl=pipeline.queue.dlq_url,
            ReceiptHandle=message.get("ReceiptHandle", ""),
            VisibilityTimeout=0,
        )
    return [m.get("Body", "") for m in received]


def _until_parked(pipeline: Pipeline) -> None:
    """Receive and fail until SQS moves the message to the DLQ (``MAX_RECEIVES`` receives)."""
    for _ in range(MAX_RECEIVES + 1):
        pipeline.consumer.handle(pipeline.receive(wait_s=3))
    assert len(_parked(pipeline)) == 1


def test_a_file_that_can_never_be_a_document_is_parked_after_its_receives(
    pipeline: Pipeline,
) -> None:
    pipeline.upload("compliance/CMP-SOP-994@1.0.md", b"## 1 No control block\n")

    results = [pipeline.consumer.handle(pipeline.receive(wait_s=3)) for _ in range(MAX_RECEIVES)]

    # No backoff for a permanent failure: each receive comes straight back.
    assert all(len(r["batchItemFailures"]) == 1 for r in results)
    assert pipeline.receive(wait_s=2)["Records"] == []
    [parked] = _parked(pipeline)
    assert "CMP-SOP-994%401.0.md" in parked


async def test_only_the_failed_message_of_a_batch_returns(
    api: AsyncClient, pipeline: Pipeline
) -> None:
    pipeline.upload("compliance/CMP-SOP-995@1.0.md", b"## 1 No control block\n")
    pipeline.upload("compliance/CMP-SOP-996@1.0.md", corpus_file("CMP-SOP-996", "rollinia"))
    batch = pipeline.receive()
    for _ in range(10):  # the two notifications may arrive apart
        if len(batch["Records"]) >= 2:
            break
        batch["Records"] += pipeline.receive(wait_s=3)["Records"]

    result = pipeline.consumer.handle(batch)

    poison = next(r["messageId"] for r in batch["Records"] if "CMP-SOP-995" in r["body"])
    assert result == {"batchItemFailures": [{"itemIdentifier": poison}]}
    assert await _search(api, "rollinia") == ["CMP-SOP-996"]


async def test_a_parked_message_is_redriven_once_the_cause_is_fixed(
    api: AsyncClient, pipeline: Pipeline
) -> None:
    key = "compliance/CMP-SOP-997@1.0.md"
    pipeline.upload(key, b"## 1 No control block\n")
    _until_parked(pipeline)
    # The fix is a new upload, whose own notification ingests it.
    pipeline.upload(key, corpus_file("CMP-SOP-997", "santol"))
    fixed = pipeline.consumer.handle(pipeline.receive())

    moved = redrive(pipeline.sqs, dlq_arn=pipeline.queue.dlq_arn, queue_arn=pipeline.queue.arn)
    redriven = pipeline.consumer.handle(pipeline.receive())

    assert fixed == {"batchItemFailures": []}
    assert moved == 1
    # The parked event announced the broken upload: acknowledged as stale, it writes nothing.
    assert redriven == {"batchItemFailures": []}
    assert await _search(api, "santol") == ["CMP-SOP-997"]
    assert _parked(pipeline) == []


async def test_the_poller_ingests_and_deletes_what_it_handled(
    api: AsyncClient, pipeline: Pipeline, tmp_path: Path
) -> None:
    pipeline.upload("compliance/CMP-SOP-998@1.0.md", corpus_file("CMP-SOP-998", "marang"))
    heartbeat = tmp_path / "heartbeat"

    poll(pipeline.consumer, queue_arn=pipeline.queue.arn, rounds=3, wait_s=2, heartbeat=heartbeat)

    assert await _search(api, "marang") == ["CMP-SOP-998"]
    assert heartbeat.exists()
    attributes = pipeline.sqs.get_queue_attributes(
        QueueUrl=pipeline.queue.url,
        AttributeNames=["ApproximateNumberOfMessages", "ApproximateNumberOfMessagesNotVisible"],
    )["Attributes"]
    assert attributes == {
        "ApproximateNumberOfMessages": "0",
        "ApproximateNumberOfMessagesNotVisible": "0",
    }


async def test_the_lambda_handler_builds_its_consumer_from_the_environment(
    api: AsyncClient,
    pipeline: Pipeline,
    api_database_url: str,
    dynamodb_endpoint: str,
    monkeypatch: pytest.MonkeyPatch,
) -> None:
    for name, value in {
        "DATABASE_URL": api_database_url,
        "INGEST_QUEUE_URL": pipeline.queue.url,
        "AWS_ENDPOINT_URL": dynamodb_endpoint,
        "AWS_DEFAULT_REGION": "eu-north-1",
        "AWS_ACCESS_KEY_ID": "test",
        "AWS_SECRET_ACCESS_KEY": "test",
    }.items():
        monkeypatch.setenv(name, value)
    pipeline.upload("compliance/CMP-SOP-999@1.0.md", corpus_file("CMP-SOP-999", "bilimbi"))
    request = pipeline.receive()

    try:
        result = handler(request, None)
    finally:
        _consumer.cache_clear()  # it holds this test's queue

    assert result == {"batchItemFailures": []}
    assert await _search(api, "bilimbi") == ["CMP-SOP-999"]


async def test_a_new_upload_of_the_same_key_is_a_new_event(
    api: AsyncClient, pipeline: Pipeline
) -> None:
    key = "compliance/CMP-SOP-988@1.0.md"
    pipeline.upload(key, corpus_file("CMP-SOP-988", "jambolan"))
    pipeline.consumer.handle(pipeline.receive())

    pipeline.upload(key, corpus_file("CMP-SOP-988", "kepel"))
    result = pipeline.consumer.handle(pipeline.receive())

    assert result == {"batchItemFailures": []}
    assert await _search(api, "kepel") == ["CMP-SOP-988"]
    assert await _search(api, "jambolan") == []


class _DownloadedJustBefore:
    """S3 as a consumer saw it when it downloaded an object just before a newer upload of the
    key landed: ``get_object`` returns the older bytes, everything else is the real bucket."""

    def __init__(self, s3: "S3Client", older: bytes) -> None:
        self._s3 = s3
        self._older = older

    def get_object(self, **call: Any) -> dict[str, Any]:
        del call
        return {"Body": io.BytesIO(self._older), "ContentLength": len(self._older)}

    def __getattr__(self, name: str) -> Any:
        return getattr(self._s3, name)


async def test_an_event_overtaken_by_a_newer_upload_writes_nothing(
    api: AsyncClient, pipeline: Pipeline
) -> None:
    key = "compliance/CMP-SOP-987@1.0.md"
    older = corpus_file("CMP-SOP-987", "imbe")
    pipeline.upload(key, older)
    first = pipeline.receive()
    pipeline.upload(key, corpus_file("CMP-SOP-987", "nance"))
    pipeline.consumer.handle(pipeline.receive())  # the newer upload is ingested
    pipeline.consumer.s3 = cast("S3Client", _DownloadedJustBefore(pipeline.s3, older))

    result = pipeline.consumer.handle(first)  # the first event, read before the newer upload

    assert result == {"batchItemFailures": []}
    assert await _search(api, "nance") == ["CMP-SOP-987"]
    assert await _search(api, "imbe") == []


async def test_a_redelivered_event_is_recognised_before_its_object_is_read(
    api: AsyncClient, pipeline: Pipeline
) -> None:
    key = "compliance/CMP-SOP-986@1.0.md"
    pipeline.upload(key, corpus_file("CMP-SOP-986", "safou"))
    first = pipeline.receive()
    pipeline.consumer.handle(first)
    pipeline.s3.put_bucket_notification_configuration(
        Bucket=pipeline.bucket, NotificationConfiguration={}
    )
    pipeline.upload(key, b"## 1 Now unreadable\n")  # reading it again would fail for good
    [delivered] = first["Records"]
    pipeline.sqs.send_message(QueueUrl=pipeline.queue.url, MessageBody=delivered["body"])

    result = pipeline.consumer.handle(pipeline.receive())

    assert result == {"batchItemFailures": []}
    assert await _search(api, "safou") == ["CMP-SOP-986"]


def _fixed_vectors(prepared: PreparedDocument) -> list[list[float]]:
    return [[0.25] + [0.0] * 1023 for _ in prepared.chunks]


async def test_each_chunk_is_embedded_on_its_way_in(
    pipeline: Pipeline, api_database_url: str
) -> None:
    pipeline.consumer.embed = lambda prepared, _deadline_s: _fixed_vectors(prepared)
    pipeline.upload("compliance/CMP-SOP-985@1.0.md", corpus_file("CMP-SOP-985", "abiu"))

    result = pipeline.consumer.handle(pipeline.receive())

    assert result == {"batchItemFailures": []}
    with psycopg.connect(api_database_url) as conn:
        counted = conn.execute(
            "SELECT count(*), count(embedding) FROM kb.chunks c JOIN kb.documents d"
            " USING (doc_id) WHERE d.doc_code = 'CMP-SOP-985'"
        ).fetchone()
    assert counted is not None
    assert counted[0] == counted[1] > 0


def _refusing(reason: Reason) -> Callable[[PreparedDocument, float | None], list[list[float]]]:
    def embed(prepared: PreparedDocument, deadline_s: float | None) -> list[list[float]]:
        del prepared, deadline_s
        raise EmbeddingsUnavailable(reason)

    return embed


async def test_without_embeddings_a_document_is_searchable_by_words_and_retried_for_vectors(
    api: AsyncClient, pipeline: Pipeline
) -> None:
    pipeline.consumer.embed = _refusing("failed")
    pipeline.upload("compliance/CMP-SOP-984@1.0.md", corpus_file("CMP-SOP-984", "kiwano"))

    result = pipeline.consumer.handle(pipeline.receive())

    assert len(result["batchItemFailures"]) == 1  # back on the queue, to be embedded later
    assert await _search(api, "kiwano") == ["CMP-SOP-984"]  # but searchable by words now
    pipeline.consumer.embed = lambda prepared, _deadline_s: _fixed_vectors(prepared)
    retried = pipeline.consumer.handle(pipeline.receive(wait_s=3))
    assert retried == {"batchItemFailures": []}


async def test_a_spent_daily_cap_holds_the_message_until_the_next_utc_day(
    pipeline: Pipeline,
) -> None:
    pipeline.consumer.embed = _refusing("spend_cap")
    pipeline.upload("compliance/CMP-SOP-983@1.0.md", corpus_file("CMP-SOP-983", "mamoncillo"))

    pipeline.consumer.handle(pipeline.receive())

    assert pipeline.receive(wait_s=3)["Records"] == []  # a backoff would be 1 s here


async def test_the_embedding_is_given_what_the_invocation_has_left(pipeline: Pipeline) -> None:
    given: list[float | None] = []

    def embed(prepared: PreparedDocument, deadline_s: float | None) -> list[list[float]]:
        given.append(deadline_s)
        return _fixed_vectors(prepared)

    pipeline.consumer.embed = embed
    pipeline.upload("compliance/CMP-SOP-982@1.0.md", corpus_file("CMP-SOP-982", "langsat"))

    pipeline.consumer.handle(pipeline.receive(), remaining_ms=lambda: 40_000)

    [deadline_s] = given
    assert deadline_s is not None
    assert deadline_s <= 35.0


def _etag(record: dict[str, Any]) -> str:
    return str(json.loads(record["body"])["Records"][0]["s3"]["object"]["eTag"]).strip('"')


async def test_without_embeddings_a_stale_event_is_acknowledged_not_retried(
    api: AsyncClient, pipeline: Pipeline
) -> None:
    key = "compliance/CMP-SOP-981@1.0.md"
    pipeline.consumer.embed = _refusing("failed")
    newer = corpus_file("CMP-SOP-981", "carambola")
    pipeline.upload(key, corpus_file("CMP-SOP-981", "bilimbi"))
    pipeline.upload(key, newer)
    batch = pipeline.receive()
    for _ in range(10):  # the two notifications may arrive apart
        if len(batch["Records"]) >= 2:
            break
        batch["Records"] += pipeline.receive(wait_s=3)["Records"]
    # By ETag, the MD5 of a single-part upload (LocalStack may repeat a sequencer).
    [second] = [r for r in batch["Records"] if _etag(r) == hashlib.md5(newer).hexdigest()]  # noqa: S324
    [first] = [r for r in batch["Records"] if r is not second]

    result = pipeline.consumer.handle(batch)

    # The superseded upload's event has nothing to add vectors to: only the newer one returns.
    assert result == {"batchItemFailures": [{"itemIdentifier": second["messageId"]}]}
    assert first["messageId"] != second["messageId"]
    assert await _search(api, "carambola") == ["CMP-SOP-981"]
