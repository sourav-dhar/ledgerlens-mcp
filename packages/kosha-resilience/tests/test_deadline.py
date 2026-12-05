import pytest
from fake_time import FakeClock

from kosha_resilience.deadline import Deadline
from kosha_resilience.errors import DeadlineExceeded


def test_a_deadline_counts_down_with_the_clock() -> None:
    clock = FakeClock()
    deadline = Deadline.after(8.0, clock=clock)

    assert deadline.remaining() == 8.0

    clock.advance(3.0)

    assert deadline.remaining() == 5.0


@pytest.mark.parametrize(
    ("remaining_s", "margin_s", "cap_s", "expected_s"),
    [
        # LLD §2: 7.7 s left, 100 ms margin, a 2 s cap: the cap wins.
        (7.7, 0.1, 2.0, 2.0),
        # Little budget left: what remains after the margin wins over the cap.
        (1.0, 0.25, 2.0, 0.75),
    ],
)
def test_an_attempt_gets_the_smaller_of_the_cap_and_the_budget_left_after_the_margin(
    remaining_s: float, margin_s: float, cap_s: float, expected_s: float
) -> None:
    deadline = Deadline.after(remaining_s, clock=FakeClock())

    assert deadline.attempt_timeout(cap_s=cap_s, margin_s=margin_s) == expected_s


@pytest.mark.parametrize(
    ("budget_s", "elapsed_s"),
    [
        (1.0, 1.0),  # spent exactly
        (1.0, 4.0),  # long past
        (1.05, 1.0),  # 50 ms left, which the 100 ms margin already claims
    ],
)
def test_no_attempt_starts_once_the_budget_is_spent(budget_s: float, elapsed_s: float) -> None:
    clock = FakeClock()
    deadline = Deadline.after(budget_s, clock=clock)
    clock.advance(elapsed_s)

    with pytest.raises(DeadlineExceeded):
        deadline.attempt_timeout(cap_s=2.0, margin_s=0.1)


def test_the_header_carries_the_deadline_less_the_hop_margin_as_epoch_milliseconds() -> None:
    # LLD §2: an 8 s budget starting at 1_767_225_600 s is due at 1_767_225_608_000 ms; the
    # next hop is told 150 ms less, so it can still answer before this one gives up.
    deadline = Deadline.after(8.0, clock=FakeClock(start=1_767_225_600.0))

    assert deadline.header_value(margin_s=0.15) == "1767225607850"


def test_the_next_hop_reads_back_the_deadline_it_was_sent() -> None:
    clock = FakeClock()
    sent = Deadline.after(8.0, clock=clock).header_value(margin_s=0.15)

    received = Deadline.from_header(sent, clock=clock)

    assert received is not None
    assert received.remaining() == pytest.approx(7.85)


@pytest.mark.parametrize(
    "value", [None, "", "soon", "1.5e9", "-1", "0", "17672256 07850", "9" * 400]
)
def test_a_missing_or_malformed_header_is_no_deadline_rather_than_an_error(
    value: str | None,
) -> None:
    assert Deadline.from_header(value, clock=FakeClock()) is None
