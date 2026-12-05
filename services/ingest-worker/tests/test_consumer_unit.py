"""What the consumer tells SQS about each message, with S3 and SQS replaced by recorders.

LocalStack proves the queue behaves (tests/integration/test_consumer.py); these pin the
decisions: how long a message hides after each kind of failure, what is acknowledged, and
that one bad call cannot take the rest of a batch with it.
"""

import io
import json
from typing import TYPE_CHECKING, Any, cast

import psycopg
import pytest
from botocore.exceptions import ClientError, EndpointConnectionError

from ingest_worker.consumer import Consumer
from ingest_worker.prepare import MAX_FILE_BYTES, prepare
from ingest_worker.sandbox import prepare_isolated

if TYPE_CHECKING:
    from mypy_boto3_s3.client import S3Client
    from mypy_boto3_sqs.client import SQSClient


def _notification(key: str, size: int = 100) -> str:
    return json.dumps(
        {
            "Records": [
                {
                    "eventTime": "2026-12-06T09:00:00.000Z",
                    "s3": {
                        "bucket": {"name": "kosha-corpus"},
                        "object": {"key": key, "size": size, "eTag": "e1", "sequencer": "01"},
                    },
                }
            ]
        }
    )


def _record(message_id: str, body: str, receive_count: int = 1) -> dict[str, Any]:
    return {
        "messageId": message_id,
        "receiptHandle": f"rh-{message_id}",
        "body": body,
        "attributes": {"ApproximateReceiveCount": str(receive_count)},
    }


class _Sqs:
    def __init__(self, *, fail: bool = False) -> None:
        self.hidden: list[tuple[str, int]] = []
        self.fail = fail

    def change_message_visibility(self, **call: Any) -> None:
        if self.fail:
            raise ClientError({"Error": {"Code": "ReceiptHandleIsInvalid"}}, "ChangeVisibility")
        self.hidden.append((call["ReceiptHandle"], call["VisibilityTimeout"]))


class _Body:
    def __init__(self, data: bytes) -> None:
        self._data = io.BytesIO(data)
        self.closed = False

    def read(self, amount: int | None = None) -> bytes:
        return self._data.read(amount)

    def close(self) -> None:
        self.closed = True


class _S3:
    """Answers ``get_object`` with ``objects[key]``: bytes, or an exception to raise."""

    def __init__(self, objects: dict[str, bytes | Exception]) -> None:
        self.objects = objects
        self.fetched: list[str] = []

    def get_object(self, **call: Any) -> dict[str, Any]:
        self.fetched.append(call["Key"])
        found = self.objects[call["Key"]]
        if isinstance(found, Exception):
            raise found
        return {"Body": _Body(found), "ContentLength": len(found), "ETag": '"e1"'}


class _NothingProcessed:
    """A database connection that has seen no event before; no test here reaches a write."""

    def __enter__(self) -> "_NothingProcessed":
        return self

    def __exit__(self, *_: object) -> None:
        return None

    def transaction(self) -> "_NothingProcessed":
        return self

    def execute(self, *_: object) -> "_NothingProcessed":
        return self

    def fetchone(self) -> None:
        return None


def _consumer(s3: _S3, sqs: _Sqs) -> Consumer:
    return Consumer(
        s3=cast("S3Client", s3),
        sqs=cast("SQSClient", sqs),
        queue_url="q",
        connect=lambda: cast("psycopg.Connection", _NothingProcessed()),
        read=lambda data, filename, _wall_s: prepare(data, filename),  # no child per file
    )


@pytest.mark.parametrize(("receive_count", "seconds"), [(1, 30), (2, 60), (3, 120), (7, 900)])
def test_a_transient_failure_hides_the_message_for_its_backoff(
    receive_count: int, seconds: int
) -> None:
    s3 = _S3({"a/X@1.0.md": EndpointConnectionError(endpoint_url="http://s3")})
    sqs = _Sqs()

    result = _consumer(s3, sqs).handle(
        {"Records": [_record("m1", _notification("a/X@1.0.md"), receive_count)]}
    )

    assert result == {"batchItemFailures": [{"itemIdentifier": "m1"}]}
    assert sqs.hidden == [("rh-m1", seconds)]


@pytest.mark.parametrize(
    "body",
    [
        pytest.param(_notification("a/X@1.0.md"), id="a file that is not a document"),
        pytest.param("not json", id="a body that is not JSON"),
        pytest.param("[1, 2]", id="JSON that is not a notification"),
    ],
)
def test_a_permanent_failure_returns_the_message_at_once(body: str) -> None:
    s3 = _S3({"a/X@1.0.md": b"## 1 No control block\n"})
    sqs = _Sqs()

    result = _consumer(s3, sqs).handle({"Records": [_record("m1", body, 2)]})

    assert result == {"batchItemFailures": [{"itemIdentifier": "m1"}]}
    assert sqs.hidden == [("rh-m1", 0)]


def test_an_object_over_the_size_limit_is_refused_without_reading_it() -> None:
    class _Unread(_Body):
        def __init__(self) -> None:
            super().__init__(b"")
            self.read_called = False

        def read(self, amount: int | None = None) -> bytes:
            self.read_called = True
            return super().read(amount)

    body = _Unread()

    class _Huge(_S3):
        def get_object(self, **call: Any) -> dict[str, Any]:
            del call
            return {"Body": body, "ContentLength": MAX_FILE_BYTES + 1, "ETag": '"e1"'}

    sqs = _Sqs()

    result = _consumer(_Huge({}), sqs).handle(
        {"Records": [_record("m1", _notification("a/X@1.0.md"))]}
    )

    assert result == {"batchItemFailures": [{"itemIdentifier": "m1"}]}
    assert sqs.hidden == [("rh-m1", 0)]
    assert not body.read_called
    assert body.closed


@pytest.mark.parametrize(
    ("key", "found"),
    [
        pytest.param("compliance/", b"", id="a folder marker"),
        pytest.param("compliance/notes.txt", b"x", id="a text file"),
        pytest.param("compliance/.DS_Store", b"\0", id="a file of another kind"),
        pytest.param(
            "a/X@1.0.md",
            ClientError({"Error": {"Code": "NoSuchKey"}}, "GetObject"),
            id="an object deleted before it was read",
        ),
    ],
)
def test_what_is_not_a_corpus_document_is_acknowledged_not_parked(
    key: str, found: bytes | Exception
) -> None:
    sqs = _Sqs()

    result = _consumer(_S3({key: found}), sqs).handle(
        {"Records": [_record("m1", _notification(key))]}
    )

    assert result == {"batchItemFailures": []}
    assert sqs.hidden == []


def test_a_failed_visibility_change_does_not_cost_the_rest_of_the_batch() -> None:
    s3 = _S3({k: EndpointConnectionError(endpoint_url="http://s3") for k in ("a/1.md", "a/2.md")})

    result = _consumer(s3, _Sqs(fail=True)).handle(
        {
            "Records": [
                _record("m1", _notification("a/1.md")),
                _record("m2", _notification("a/2.md")),
            ]
        }
    )

    assert result == {"batchItemFailures": [{"itemIdentifier": "m1"}, {"itemIdentifier": "m2"}]}
    assert s3.fetched == ["a/1.md", "a/2.md"]


def test_records_left_when_time_runs_short_return_untouched() -> None:
    s3 = _S3({"a/1.md": b""})
    sqs = _Sqs()

    result = _consumer(s3, sqs).handle(
        {"Records": [_record("m1", _notification("a/1.md"))]}, remaining_ms=lambda: 5_000
    )

    assert result == {"batchItemFailures": [{"itemIdentifier": "m1"}]}
    assert s3.fetched == []
    assert sqs.hidden == [("rh-m1", 0)]


def test_the_consumer_reads_untrusted_files_in_the_sandbox_by_default() -> None:
    consumer = Consumer(
        s3=cast("S3Client", _S3({})),
        sqs=cast("SQSClient", _Sqs()),
        queue_url="q",
        connect=lambda: cast("psycopg.Connection", _NothingProcessed()),
    )

    assert consumer.read is prepare_isolated
