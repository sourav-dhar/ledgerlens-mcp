"""A transient failure hides its message longer on each receive, up to fifteen minutes."""

import pytest

from ingest_worker.consumer import backoff


@pytest.mark.parametrize(
    ("receive_count", "seconds"),
    [(1, 30), (2, 60), (3, 120), (4, 240), (5, 480), (6, 900), (12, 900)],
)
def test_the_backoff_doubles_from_thirty_seconds_to_fifteen_minutes(
    receive_count: int, seconds: int
) -> None:
    assert backoff(receive_count) == seconds
