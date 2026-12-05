"""The worker's AWS clients give up quickly, but never during a long poll."""

import pytest

from ingest_worker.settings import POLL_WAIT_S, MissingSettings, WorkerSettings, clients


def test_the_queue_client_outwaits_a_long_poll_and_the_bucket_client_does_not_wait_long(
    monkeypatch: pytest.MonkeyPatch,
) -> None:
    monkeypatch.setenv("AWS_DEFAULT_REGION", "eu-north-1")

    s3, sqs = clients()

    # botocore's Config sets its attributes dynamically, so they are read by name.
    queue_read_s: int = getattr(sqs.meta.config, "read_timeout")  # noqa: B009
    bucket_read_s: int = getattr(s3.meta.config, "read_timeout")  # noqa: B009
    assert queue_read_s > POLL_WAIT_S
    assert bucket_read_s <= 10


def test_a_missing_setting_is_an_error_that_names_it(monkeypatch: pytest.MonkeyPatch) -> None:
    monkeypatch.delenv("DATABASE_URL", raising=False)
    monkeypatch.setenv("INGEST_QUEUE_URL", "http://localstack:4566/000000000000/kosha-ingest")

    with pytest.raises(MissingSettings, match=r"^DATABASE_URL not set$"):
        WorkerSettings().required()
