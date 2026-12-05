"""The Lambda entry point for the ingest queue's event source (``ingest_worker.handler.handler``).

The consumer is built once per execution environment, on the first event, from
``WorkerSettings``; Lambda reuses the environment for later events.
"""

from functools import cache
from typing import Any

import boto3
import psycopg

from ingest_worker.consumer import Consumer
from ingest_worker.settings import WorkerSettings


@cache
def _consumer() -> Consumer:
    settings = WorkerSettings()
    database_url, queue_url = settings.required()
    return Consumer(
        s3=boto3.client("s3"),  # pyright: ignore[reportUnknownMemberType]
        sqs=boto3.client("sqs"),  # pyright: ignore[reportUnknownMemberType]
        queue_url=queue_url,
        connect=lambda: psycopg.connect(database_url),
        backoff_base_s=settings.backoff_base_s,
    )


def handler(event: dict[str, Any], context: object) -> dict[str, list[dict[str, str]]]:
    del context  # unused: the consumer needs nothing from it
    return _consumer().handle(event)
