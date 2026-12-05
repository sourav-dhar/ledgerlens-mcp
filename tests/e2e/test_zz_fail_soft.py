"""The rate-limit store goes away under a running gateway, and comes back (ADR 0015).

Named to run last: it stops LocalStack, and restores it whatever happens. The point is that
losing the shared buckets must neither fail the callers nor lift the limit: each instance
limits with its own buckets, says so in its log, and returns to the shared ones by itself.
"""

import subprocess
import time
from collections.abc import Iterator
from pathlib import Path

import anyio
import httpx
import pytest
from e2e_stack import (
    GATEWAY,
    MCP_HEADERS,
    RATE_LIMIT_TABLE,
    CallerFactory,
    rpc_body,
    stored_tokens,
)

from mcp_gateway.auth.scopes import Role

pytestmark = pytest.mark.anyio

ROOT = Path(__file__).parents[2]
COMPOSE = ["docker", "compose", "-f", "compose.yaml", "-f", "compose.e2e.yaml"]


def compose(*args: str) -> str:
    done = subprocess.run(  # noqa: S603 — fixed docker compose commands
        [*COMPOSE, *args], cwd=ROOT, capture_output=True, text=True, check=True
    )
    return done.stdout + done.stderr


def wait_until_healthy(service: str, seconds: int = 90) -> None:
    deadline = time.monotonic() + seconds
    while time.monotonic() < deadline:
        if compose("ps", service, "--format", "{{.Health}}").strip() == "healthy":
            return
        time.sleep(2)
    pytest.fail(f"{service} did not become healthy within {seconds}s")


@pytest.fixture
def store_down() -> Iterator[None]:
    compose("stop", "localstack")
    try:
        yield
    finally:
        compose("start", "localstack")
        wait_until_healthy("localstack")


async def call(http: httpx.AsyncClient, token: str) -> httpx.Response:
    return await http.post(
        f"{GATEWAY}/mcp",
        headers={**MCP_HEADERS, "Authorization": f"Bearer {token}"},
        json=rpc_body("get_service_health"),
    )


async def test_losing_the_store_neither_fails_callers_nor_lifts_the_limit(
    caller: CallerFactory, store_down: None
) -> None:
    who = caller(Role.ANALYST)
    started = time.monotonic()
    async with httpx.AsyncClient(timeout=10) as http:
        # Call until the first refusal, however fast the machine is: the bucket refills at one
        # token a second, so a fixed count of calls assumes a speed (it failed on a slow runner).
        statuses: list[int] = []
        for _ in range(60):
            statuses.append((await call(http, who.token)).status_code)
            if statuses[-1] == 429:
                break

    assert set(statuses) <= {200, 429}, statuses  # a dead store fails no caller
    assert statuses[-1] == 429, "the limit was lifted: the principal never ran dry"
    assert len(statuses) > 20, "the burst of 20 was cut short"
    assert time.monotonic() - started < 10, (
        "a dead store must fail in milliseconds, not stall calls"
    )
    assert "limiting per instance" in compose("logs", "mcp-gateway", "--since", "2m")


async def test_the_gateway_returns_to_the_shared_buckets_by_itself(caller: CallerFactory) -> None:
    """Runs after the store was restored: no restart of the gateway is needed."""
    who = caller(Role.ANALYST)
    key = f"rl#p#{who.client_id}#{who.sub}"
    deadline = time.monotonic() + 30
    async with httpx.AsyncClient(timeout=10) as http:
        while time.monotonic() < deadline:
            assert (await call(http, who.token)).status_code == 200
            if stored_tokens(key) is not None:
                break
            await anyio.sleep(1)

    assert stored_tokens(key) is not None, f"no bucket reached {RATE_LIMIT_TABLE}"
    assert "limiting is shared again" in compose("logs", "mcp-gateway", "--since", "5m")
