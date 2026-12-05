"""A transient failure hides its message longer on each receive, up to fifteen minutes; a
document whose vectors are pending returns when embedding it can succeed."""

from datetime import UTC, datetime

import pytest

from ingest_worker.consumer import backoff, vectors_retry_s
from kosha_embeddings import Reason


@pytest.mark.parametrize(
    ("receive_count", "seconds"),
    [(1, 30), (2, 60), (3, 120), (4, 240), (5, 480), (6, 900), (12, 900)],
)
def test_the_backoff_doubles_from_thirty_seconds_to_fifteen_minutes(
    receive_count: int, seconds: int
) -> None:
    assert backoff(receive_count) == seconds


NOON = datetime(2026, 12, 6, 12, 0, tzinfo=UTC)


@pytest.mark.parametrize(
    ("reason", "receive_count", "now", "seconds"),
    [
        pytest.param("deadline", 1, NOON, 0, id="out of time once: next invocation, at once"),
        pytest.param("deadline", 3, NOON, 120, id="out of time again: back off"),
        pytest.param("failed", 2, NOON, 60, id="OpenAI failing: the usual backoff"),
        pytest.param(
            "spend_cap", 1, datetime(2026, 12, 6, 23, 0, tzinfo=UTC), 3_601, id="cap: midnight"
        ),
        pytest.param(
            "spend_cap", 1, datetime(2026, 12, 6, 6, 0, tzinfo=UTC), 39_600, id="cap: at most 11 h"
        ),
    ],
)
def test_vectors_are_retried_when_they_can_succeed(
    reason: Reason, receive_count: int, now: datetime, seconds: int
) -> None:
    assert vectors_retry_s(reason, receive_count, now=now) == seconds
