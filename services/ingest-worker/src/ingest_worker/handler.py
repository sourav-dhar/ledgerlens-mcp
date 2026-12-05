"""The Lambda entry point for the ingest queue's event source (``ingest_worker.handler.handler``).

The consumer is built once per execution environment, on the first event, from
``WorkerSettings``; Lambda reuses the environment for later events.
"""

from collections.abc import Callable
from functools import cache
from typing import Any

import psycopg

from ingest_worker.consumer import Consumer
from ingest_worker.embedding import from_settings
from ingest_worker.settings import CONNECT_TIMEOUT_S, WorkerSettings, clients


@cache
def _consumer() -> Consumer:
    settings = WorkerSettings()
    database_url, queue_url = settings.required()
    s3, sqs = clients()
    return Consumer(
        s3=s3,
        sqs=sqs,
        queue_url=queue_url,
        connect=lambda: psycopg.connect(database_url, connect_timeout=CONNECT_TIMEOUT_S),
        embed=from_settings(settings, database_url),
        backoff_base_s=settings.backoff_base_s,
    )


def handler(event: dict[str, Any], context: object) -> dict[str, list[dict[str, str]]]:
    """Lambda's entry point. Lambda's clock (``get_remaining_time_in_millis``) lets the
    consumer stop starting records before the invocation times out."""
    clock: Callable[[], int] | None = getattr(context, "get_remaining_time_in_millis", None)
    return _consumer().handle(event, remaining_ms=clock)
