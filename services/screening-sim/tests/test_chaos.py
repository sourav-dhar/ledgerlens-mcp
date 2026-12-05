"""The chaos knobs, set and observed through HTTP. Time and chance are injected."""

from collections.abc import AsyncGenerator, Awaitable, Callable
from contextlib import asynccontextmanager

import anyio
import pytest
from httpx import ASGITransport, AsyncClient

from screening_sim.app import create_app
from screening_sim.settings import Settings

pytestmark = pytest.mark.anyio

DEFAULT_KNOBS = {"latency_ms": 0, "error_rate": 0.0, "hang": False}
NAME = {"name": "Aarav Menon"}


class Sleeps:
    """An injected sleep that records what it was asked for and returns at once."""

    def __init__(self) -> None:
        self.seconds: list[float] = []

    async def __call__(self, seconds: float) -> None:
        self.seconds.append(seconds)


async def instantly(_: float) -> None:
    return None


@asynccontextmanager
async def serve(
    *,
    admin: bool = True,
    sleep: Callable[[float], Awaitable[None]] = instantly,
    random: Callable[[], float] = lambda: 0.5,
) -> AsyncGenerator[AsyncClient]:
    app = create_app(Settings(chaos_admin_enabled=admin), sleep=sleep, random=random)
    async with AsyncClient(transport=ASGITransport(app=app), base_url="http://test") as client:
        yield client


async def test_the_knobs_start_switched_off() -> None:
    async with serve() as client:
        response = await client.get("/admin/chaos")

    assert response.status_code == 200
    assert response.json() == DEFAULT_KNOBS


async def test_put_sets_the_knobs_and_get_reports_them() -> None:
    knobs = {"latency_ms": 250, "error_rate": 0.25, "hang": False}
    async with serve() as client:
        put = await client.put("/admin/chaos", json=knobs)
        got = await client.get("/admin/chaos")

    assert put.status_code == 200
    assert put.json() == knobs
    assert got.json() == knobs


async def test_put_defaults_the_knobs_it_leaves_out() -> None:
    async with serve() as client:
        await client.put("/admin/chaos", json={"latency_ms": 100, "hang": True})
        response = await client.put("/admin/chaos", json={"error_rate": 0.5})

    assert response.json() == {"latency_ms": 0, "error_rate": 0.5, "hang": False}


@pytest.mark.parametrize(
    "payload",
    [
        {"latency_ms": -1},
        {"error_rate": 1.5},
        {"error_rate": -0.1},
        {"hang": "perhaps"},
        {"latency": 5},
        {"latency_ms": 60_001},
        {"latency_ms": "5"},
        {"hang": "yes"},
        {"error_rate": "0.5"},
    ],
    ids=[
        "negative-latency",
        "rate-above-one",
        "rate-below-zero",
        "hang-not-bool",
        "unknown-knob",
        "latency-over-a-minute",
        "latency-as-string",
        "hang-as-yes",
        "rate-as-string",
    ],
)
async def test_put_rejects_knobs_out_of_range(payload: dict[str, object]) -> None:
    async with serve() as client:
        response = await client.put("/admin/chaos", json=payload)
        current = await client.get("/admin/chaos")

    assert response.status_code == 400
    assert response.json()["error"]["code"] == "invalid_argument"
    assert current.json() == DEFAULT_KNOBS


async def test_delete_resets_the_knobs() -> None:
    async with serve() as client:
        await client.put("/admin/chaos", json={"latency_ms": 900, "error_rate": 1.0, "hang": True})
        deleted = await client.delete("/admin/chaos")
        got = await client.get("/admin/chaos")

    assert deleted.status_code == 200
    assert deleted.json() == DEFAULT_KNOBS
    assert got.json() == DEFAULT_KNOBS


async def test_with_the_admin_switch_unset_the_knobs_do_not_exist(
    monkeypatch: pytest.MonkeyPatch,
) -> None:
    monkeypatch.delenv("CHAOS_ADMIN_ENABLED", raising=False)
    app = create_app(Settings())
    async with AsyncClient(transport=ASGITransport(app=app), base_url="http://test") as client:
        got = await client.get("/admin/chaos")
        put = await client.put("/admin/chaos", json={"error_rate": 1.0})
        deleted = await client.delete("/admin/chaos")
        screened = await client.post("/v1/screen", json=NAME)

    assert [got.status_code, put.status_code, deleted.status_code] == [404, 404, 404]
    assert screened.status_code == 200  # and the PUT that was refused changed nothing


async def test_the_admin_switch_is_read_from_the_environment(
    monkeypatch: pytest.MonkeyPatch,
) -> None:
    monkeypatch.setenv("CHAOS_ADMIN_ENABLED", "true")
    app = create_app()
    async with AsyncClient(transport=ASGITransport(app=app), base_url="http://test") as client:
        response = await client.get("/admin/chaos")

    assert response.status_code == 200


async def test_an_error_rate_of_one_makes_every_screening_a_503_with_retry_after() -> None:
    async with serve() as client:
        await client.put("/admin/chaos", json={"error_rate": 1.0})
        response = await client.post("/v1/screen", json=NAME)

    assert response.status_code == 503
    assert response.headers["Retry-After"] == "1"
    assert response.json() == {
        "error": {"code": "unavailable", "message": "the screening vendor is unavailable"}
    }


async def test_an_error_rate_of_zero_never_fails_even_on_the_lowest_roll() -> None:
    async with serve(random=lambda: 0.0) as client:
        await client.put("/admin/chaos", json={"error_rate": 0.0})
        responses = [await client.post("/v1/screen", json=NAME) for _ in range(3)]

    assert [r.status_code for r in responses] == [200, 200, 200]


@pytest.mark.parametrize(("roll", "status"), [(0.49, 503), (0.5, 200), (0.9, 200)])
async def test_a_fractional_error_rate_fails_the_rolls_below_it(roll: float, status: int) -> None:
    async with serve(random=lambda: roll) as client:
        await client.put("/admin/chaos", json={"error_rate": 0.5})
        response = await client.post("/v1/screen", json=NAME)

    assert response.status_code == status


async def test_latency_is_slept_before_the_answer() -> None:
    sleeps = Sleeps()
    async with serve(sleep=sleeps) as client:
        await client.put("/admin/chaos", json={"latency_ms": 1500})
        response = await client.post("/v1/screen", json=NAME)

    assert response.status_code == 200
    assert sleeps.seconds == [1.5]


async def test_no_latency_means_no_sleeping() -> None:
    sleeps = Sleeps()
    async with serve(sleep=sleeps) as client:
        await client.post("/v1/screen", json=NAME)

    assert sleeps.seconds == []


async def test_a_slow_vendor_still_fails_when_it_is_set_to_fail() -> None:
    sleeps = Sleeps()
    async with serve(sleep=sleeps) as client:
        await client.put("/admin/chaos", json={"latency_ms": 400, "error_rate": 1.0})
        response = await client.post("/v1/screen", json=NAME)

    assert response.status_code == 503
    assert sleeps.seconds == [0.4]  # the caller pays the delay, then gets the error


async def test_a_hanging_vendor_never_answers() -> None:
    sleeps: list[float] = []

    async def forever(seconds: float) -> None:
        sleeps.append(seconds)
        await anyio.sleep_forever()

    async with serve(sleep=forever) as client:
        await client.put("/admin/chaos", json={"hang": True})
        with anyio.move_on_after(0.2) as scope:
            await client.post("/v1/screen", json=NAME)

    assert scope.cancelled_caught  # the request was still waiting when the caller gave up
    assert sleeps == [3600]


async def test_a_hang_beats_the_error_rate() -> None:
    sleeps = Sleeps()
    async with serve(sleep=sleeps) as client:
        await client.put("/admin/chaos", json={"hang": True, "error_rate": 1.0})
        response = await client.post("/v1/screen", json=NAME)

    assert sleeps.seconds == [3600]
    assert response.status_code == 200  # only a sleep that returns lets the request continue


async def test_the_knobs_never_touch_probes_or_admin() -> None:
    forever_sleeps: list[float] = []

    async def forever(seconds: float) -> None:
        forever_sleeps.append(seconds)
        await anyio.sleep_forever()

    async with serve(sleep=forever, random=lambda: 0.0) as client:
        await client.put("/admin/chaos", json={"latency_ms": 5000, "error_rate": 1.0, "hang": True})
        with anyio.fail_after(2):
            probes = [await client.get(path) for path in ("/healthz", "/readyz")]
            admin = await client.get("/admin/chaos")

    assert [p.status_code for p in probes] == [200, 200]
    assert admin.status_code == 200
    assert forever_sleeps == []


async def test_reset_restores_normal_screening() -> None:
    sleeps = Sleeps()
    async with serve(sleep=sleeps, random=lambda: 0.0) as client:
        await client.put("/admin/chaos", json={"latency_ms": 700, "error_rate": 1.0})
        failing = await client.post("/v1/screen", json=NAME)
        await client.delete("/admin/chaos")
        sleeps.seconds.clear()
        healed = await client.post("/v1/screen", json=NAME)

    assert failing.status_code == 503
    assert healed.status_code == 200
    assert sleeps.seconds == []


async def test_the_longest_latency_is_a_minute_and_an_integer_rate_is_a_rate() -> None:
    async with serve() as client:
        response = await client.put("/admin/chaos", json={"latency_ms": 60_000, "error_rate": 1})

    assert response.status_code == 200
    assert response.json() == {"latency_ms": 60_000, "error_rate": 1.0, "hang": False}


async def test_a_latency_too_big_for_a_float_is_a_400_not_a_500() -> None:
    body = b'{"latency_ms": 1' + b"0" * 400 + b"}"
    async with serve() as client:
        response = await client.put(
            "/admin/chaos", content=body, headers={"Content-Type": "application/json"}
        )

    assert response.status_code == 400
    assert response.json()["error"]["code"] == "invalid_argument"


async def test_on_lambda_the_admin_stays_unmounted_even_when_enabled(
    monkeypatch: pytest.MonkeyPatch, caplog: pytest.LogCaptureFixture
) -> None:
    # Each Lambda instance would hold its own knobs and nothing authenticates the caller, so the
    # switch is refused there; deployed drills use the gateway's signed chaos header instead.
    monkeypatch.setenv("CHAOS_ADMIN_ENABLED", "true")
    monkeypatch.setenv("AWS_LAMBDA_FUNCTION_NAME", "kosha-screening-sim")
    with caplog.at_level("WARNING", logger="screening_sim"):
        app = create_app()
    async with AsyncClient(transport=ASGITransport(app=app), base_url="http://test") as client:
        responses = [
            await client.get("/admin/chaos"),
            await client.put("/admin/chaos", json={"error_rate": 1.0}),
        ]
        screened = await client.post("/v1/screen", json=NAME)

    assert [r.status_code for r in responses] == [404, 404]
    assert screened.status_code == 200
    [warning] = [r for r in caplog.records if r.levelname == "WARNING"]
    assert "CHAOS_ADMIN_ENABLED" in warning.getMessage()
    assert "Lambda" in warning.getMessage()


async def test_on_lambda_without_the_switch_there_is_nothing_to_warn_about(
    monkeypatch: pytest.MonkeyPatch, caplog: pytest.LogCaptureFixture
) -> None:
    monkeypatch.delenv("CHAOS_ADMIN_ENABLED", raising=False)
    monkeypatch.setenv("AWS_LAMBDA_FUNCTION_NAME", "kosha-screening-sim")
    with caplog.at_level("WARNING", logger="screening_sim"):
        create_app()

    assert caplog.records == []
