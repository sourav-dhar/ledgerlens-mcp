"""The poller outlives a queue that cannot be reached, and says so through its heartbeat."""

from pathlib import Path
from typing import TYPE_CHECKING, Any, cast

import psycopg
from botocore.exceptions import EndpointConnectionError

from ingest_worker.consumer import Consumer, poll

if TYPE_CHECKING:
    from mypy_boto3_s3.client import S3Client
    from mypy_boto3_sqs.client import SQSClient


class _UnreachableOnce:
    """An SQS client whose first receive fails as when LocalStack or the network is down."""

    def __init__(self) -> None:
        self.receives = 0

    def receive_message(self, **_: Any) -> dict[str, Any]:
        self.receives += 1
        if self.receives == 1:
            raise EndpointConnectionError(endpoint_url="http://localstack:4566")
        return {"Messages": []}


def _refuse() -> psycopg.Connection:
    raise AssertionError("no message, so no connection")


def test_an_unreachable_queue_is_retried_and_the_heartbeat_waits_for_it(tmp_path: Path) -> None:
    sqs = _UnreachableOnce()
    consumer = Consumer(
        s3=cast("S3Client", None),
        sqs=cast("SQSClient", sqs),
        queue_url="http://localstack:4566/000000000000/kosha-ingest",
        connect=_refuse,
    )
    heartbeat = tmp_path / "heartbeat"

    poll(consumer, queue_arn="arn", rounds=1, wait_s=0, heartbeat=heartbeat, retry_s=0)
    assert not heartbeat.exists()  # a failed round is not a sign of health

    poll(consumer, queue_arn="arn", rounds=1, wait_s=0, heartbeat=heartbeat, retry_s=0)
    assert heartbeat.exists()
    assert sqs.receives == 2
