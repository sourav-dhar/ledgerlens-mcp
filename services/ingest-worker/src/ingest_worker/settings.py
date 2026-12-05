"""The worker's settings, from the environment (``DATABASE_URL``, ``INGEST_QUEUE_URL``, ...).

AWS endpoints and credentials are boto3's own (``AWS_ENDPOINT_URL``, ``AWS_DEFAULT_REGION``,
the credential chain), so the same code reaches LocalStack locally and AWS when deployed.
"""

from pathlib import Path

from pydantic import Field, SecretStr
from pydantic_settings import BaseSettings, SettingsConfigDict


class WorkerSettings(BaseSettings):
    model_config = SettingsConfigDict(extra="ignore")

    database_url: SecretStr | None = None
    ingest_queue_url: str | None = None
    """The queue the corpus bucket notifies; required to poll and to handle events."""
    ingest_dlq_url: str | None = None
    """Its dead-letter queue; required to redrive."""
    backoff_base_s: int = Field(default=30, ge=1)
    heartbeat_path: Path = Path("/tmp/ingest-worker.heartbeat")  # noqa: S108 (a tmpfs locally)
    """Touched after each poll round; the container's health check reads its age."""

    def required(self) -> tuple[str, str]:
        """``(database_url, ingest_queue_url)``, or exit naming what is missing."""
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
            raise SystemExit(msg)
        return self.database_url.get_secret_value(), self.ingest_queue_url
