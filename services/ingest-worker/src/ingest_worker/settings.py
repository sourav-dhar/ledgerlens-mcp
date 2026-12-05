"""The worker's settings, from the environment (``DATABASE_URL``, ``INGEST_QUEUE_URL``, ...).

AWS endpoints and credentials are boto3's own (``AWS_ENDPOINT_URL``, ``AWS_DEFAULT_REGION``,
the credential chain), so the same code reaches LocalStack locally and AWS when deployed.
"""

from pathlib import Path
from typing import TYPE_CHECKING

import boto3
from botocore.config import Config
from pydantic import Field, SecretStr
from pydantic_settings import BaseSettings, SettingsConfigDict

if TYPE_CHECKING:
    from mypy_boto3_s3.client import S3Client
    from mypy_boto3_sqs.client import SQSClient


POLL_WAIT_S = 20
"""The poller's long poll, as the queue's ReceiveMessageWaitTimeSeconds."""


class MissingSettings(ValueError):  # noqa: N818 (names what is missing)
    """A setting the worker cannot run without is not set."""


def clients() -> tuple["S3Client", "SQSClient"]:
    """S3 and SQS clients that give up quickly: within a Lambda invocation of 60 s, a call
    that hangs must fail soon enough to take the backoff path. S3 gets two attempts of at most
    5 s to connect and 10 s per read; SQS the same, except that a read may outlast the
    poller's long poll, which is a read that waits ``POLL_WAIT_S`` on purpose."""
    s3: S3Client = boto3.client(  # pyright: ignore[reportUnknownMemberType]
        "s3",
        config=Config(
            connect_timeout=5,
            read_timeout=10,
            retries={"max_attempts": 2, "mode": "standard"},
        ),
    )
    sqs: SQSClient = boto3.client(  # pyright: ignore[reportUnknownMemberType]
        "sqs",
        config=Config(
            connect_timeout=5,
            read_timeout=POLL_WAIT_S + 5,
            retries={"max_attempts": 2, "mode": "standard"},
        ),
    )
    return s3, sqs


CONNECT_TIMEOUT_S = 5
"""For psycopg, whose default waits two minutes: longer than a Lambda invocation."""


class WorkerSettings(BaseSettings):
    model_config = SettingsConfigDict(extra="ignore")

    database_url: SecretStr | None = None
    ingest_queue_url: str | None = None
    """The queue the corpus bucket notifies; required to poll and to handle events."""
    ingest_dlq_url: str | None = None
    """Its dead-letter queue; required to redrive."""
    backoff_base_s: int = Field(default=30, ge=1)
    embeddings_base_url: str | None = None
    """OpenAI's API (``https://api.openai.com/v1``) when deployed, the local simulator in the
    stack. Unset, documents are stored without vectors, for full-text search alone."""
    openai_api_key: SecretStr | None = None
    """From Secrets Manager when deployed; the simulator accepts any value."""
    embedding_tokens_per_day: int = Field(default=5_000_000, ge=0)
    """The daily cap on tokens embedded, shared with core-api (about US$0.65 a day at
    text-embedding-3-large's price)."""
    heartbeat_path: Path = Path("/tmp/ingest-worker.heartbeat")  # noqa: S108 (a tmpfs locally)
    """Touched after each poll round; the container's health check reads its age."""

    def required(self) -> tuple[str, str]:
        """``(database_url, ingest_queue_url)``; ``MissingSettings`` names what is not set.
        An error, not an exit: on Lambda an exit would kill the runtime for every batch."""
        missing = [
            name
            for name, value in (
                ("DATABASE_URL", self.database_url),
                ("INGEST_QUEUE_URL", self.ingest_queue_url),
            )
            if not value
        ]
        if missing or self.database_url is None or self.ingest_queue_url is None:
            msg = f"{', '.join(missing)} not set"
            raise MissingSettings(msg)
        return self.database_url.get_secret_value(), self.ingest_queue_url
