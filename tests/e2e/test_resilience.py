"""What P4 built, seen on the running stack: a lost response, a forced breaker, a healing one.

These need the e2e override (`compose.e2e.yaml`): chaos is on for one operator client, and the
simulator's own fault knobs (`CHAOS_ADMIN_ENABLED` in the base compose file) are reachable on
its published port. A test that changes the vendor's breaker or the simulator ends, pass or
fail, with the simulator reset and the breaker closed (`vendor_restored`): a breaker left open
would otherwise fail the tests that run after it for a reason that has nothing to do with them.

`ops-console` is the one fixed identity in the suite. The chaos operator allow-list is exact and
a machine client's `sub` is its `client_id`, so it cannot be unique per run; its bucket (20
tokens, one more a second) holds the two writes of the lost-response test (5 tokens each).
"""

import asyncio
import time
import uuid
from collections.abc import AsyncGenerator
from contextlib import asynccontextmanager
from typing import TYPE_CHECKING, Any

import boto3
import httpx
import psycopg
import pytest
from chaos_header import HEADER, OPERATOR, chaos_header
from e2e_stack import (
    DYNAMODB,
    GATEWAY,
    MCP_HEADERS,
    RATE_LIMIT_TABLE,
    SCREENING,
    Caller,
    CallerFactory,
    Seed,
    mcp,
    rpc_body,
)
from identity_provider import FakeIdentityProvider

from mcp_gateway.auth.scopes import ROLE_SCOPES, Role

if TYPE_CHECKING:
    from mypy_boto3_dynamodb.client import DynamoDBClient

pytestmark = pytest.mark.anyio

NAME = "Tahir Al Mansoori"
"""A name on one of the simulator's synthetic lists: a healthy vendor answers it `completed`."""


def count(db: psycopg.Connection, sql: str, *params: object) -> int:
    [(n,)] = db.execute(sql, params).fetchall()  # pyright: ignore[reportArgumentType]
    return int(n)


def reviews_of(db: psycopg.Connection, txn_id: str) -> int:
    return count(db, "SELECT count(*) FROM ops.transaction_reviews WHERE txn_id = %s", txn_id)


async def health(who: Caller) -> dict[str, Any]:
    async with mcp(who) as client:
        result = await client.call_tool("get_service_health", {})
    assert result.structured_content is not None
    return result.structured_content


def breaker_state(report: dict[str, Any], dependency: str) -> str:
    [found] = [d for d in report["dependencies"] if d["name"] == dependency]
    return str(found["breaker_state"])


async def screen(who: Caller) -> dict[str, Any]:
    async with mcp(who) as client:
        result = await client.call_tool("screen_entity", {"name": NAME})
    assert result.structured_content is not None
    return result.structured_content


async def until_state(
    caller: CallerFactory, dependency: str, wanted: str, *, within_s: float, every_s: float = 1.5
) -> None:
    """Poll the health report (a fresh principal each time) until ``dependency`` is ``wanted``."""
    deadline = time.monotonic() + within_s
    seen = "?"
    while time.monotonic() < deadline:
        seen = breaker_state(await health(caller(Role.ANALYST)), dependency)
        if seen == wanted:
            return
        await asyncio.sleep(every_s)
    pytest.fail(f"{dependency}'s breaker was never {wanted} within {within_s} s (last: {seen})")


def table() -> "DynamoDBClient":
    return boto3.client(  # pyright: ignore[reportUnknownMemberType]
        "dynamodb",
        endpoint_url=DYNAMODB,
        region_name="eu-north-1",
        aws_access_key_id="test",
        aws_secret_access_key="test",  # noqa: S106 (LocalStack accepts any credentials)
    )


VENDOR_FLAG = {"pk": {"S": "breaker#screening-sim"}, "forced": {"BOOL": True}}


async def reset_vendor_breaker(caller: CallerFactory) -> None:
    """Whatever state the vendor's breaker is in, leave it closed with an empty window.

    Forcing it open and clearing the flag does it: leaving forced-open goes to closed and clears
    the window (resilience LLD section 4), so a test can then count from zero.
    """
    table().put_item(TableName=RATE_LIMIT_TABLE, Item=VENDOR_FLAG)
    try:
        await until_state(caller, "screening-sim", "forced_open", within_s=20)
    finally:
        table().delete_item(TableName=RATE_LIMIT_TABLE, Key={"pk": VENDOR_FLAG["pk"]})
    await until_state(caller, "screening-sim", "closed", within_s=20)


@pytest.fixture
async def vendor_restored(caller: CallerFactory) -> AsyncGenerator[None]:
    """After the test, pass or fail: the simulator healthy and the vendor's breaker closed."""
    try:
        yield
    finally:
        async with httpx.AsyncClient(base_url=SCREENING) as sim:
            await sim.delete("/admin/chaos")
        if breaker_state(await health(caller(Role.ANALYST)), "screening-sim") != "closed":
            await reset_vendor_breaker(caller)


@asynccontextmanager
async def vendor_down() -> AsyncGenerator[None]:
    """The simulator answers every screening with a 503, until the block ends."""
    async with httpx.AsyncClient(base_url=SCREENING) as sim:
        put = await sim.put("/admin/chaos", json={"error_rate": 1.0})
        assert put.status_code == 200, "the simulator's chaos admin is off (CHAOS_ADMIN_ENABLED)"
        try:
            yield
        finally:
            reset = await sim.delete("/admin/chaos")
            assert reset.status_code == 200, "the simulator's faults could not be cleared"


async def test_the_gateway_reports_its_rate_limiter_as_shared_not_degraded(
    caller: CallerFactory,
) -> None:
    report = await health(caller(Role.ANALYST))

    assert report["rate_limiter"] == "shared"  # the P3 exit run's silent per-instance fallback
    assert {d["name"] for d in report["dependencies"]} == {"core-api", "screening-sim"}


async def test_a_response_lost_after_the_commit_is_written_once_and_replays_on_retry(
    idp: FakeIdentityProvider, seed: Seed, db: psycopg.Connection
) -> None:
    # The operator is a machine client acting as itself, so its token has no groups; the
    # gateway gives it the Role it is configured with.
    token = idp.token(None, scopes=ROLE_SCOPES[Role.ANALYST], sub=OPERATOR, client_id=OPERATOR)
    args = {
        "txn_id": seed.lost_txn_id,
        "reason": "e2e: a response lost after the commit",
        "priority": "high",
        "idempotency_key": str(uuid.uuid4()),
        "confirm": True,
    }

    async def flag(http: httpx.AsyncClient, *, fault: str | None) -> dict[str, Any]:
        headers = {**MCP_HEADERS, "Authorization": f"Bearer {token}"}
        if fault is not None:
            headers[HEADER] = chaos_header(fault)
        answer = await http.post(
            f"{GATEWAY}/mcp", headers=headers, json=rpc_body("flag_transaction_for_review", args)
        )
        assert answer.status_code == 200, answer.text
        result: dict[str, Any] = answer.json()["result"]
        return result

    async with httpx.AsyncClient() as http:
        struck = await flag(http, fault="lost")  # delivered and committed; every answer discarded
        assert struck["isError"], "the caller must not have seen the write's answer"
        assert struck["structuredContent"]["error"]["code"] == "deadline_exceeded"
        assert reviews_of(db, seed.lost_txn_id) == 1  # it was written, though nobody was told
        [(review_id, committed_key)] = db.execute(
            "SELECT review_id, idempotency_key FROM ops.transaction_reviews WHERE txn_id = %s",
            [seed.lost_txn_id],
        ).fetchall()
        assert committed_key == args["idempotency_key"]  # the caller's key is what was committed

        retried = await flag(http, fault=None)  # the caller asks again with the same key

    assert not retried["isError"], retried
    assert retried["structuredContent"]["replayed"] is True
    assert retried["structuredContent"]["review_id"] == review_id
    # However many times the answer was lost, and the retry: one review, one outbox event.
    assert reviews_of(db, seed.lost_txn_id) == 1
    assert count(db, "SELECT count(*) FROM ops.outbox WHERE aggregate_id = %s", review_id) == 1


async def test_an_operator_can_force_the_vendor_breaker_open_and_clear_it(
    caller: CallerFactory, vendor_restored: None
) -> None:
    table().put_item(TableName=RATE_LIMIT_TABLE, Item=VENDOR_FLAG)
    try:
        await until_state(caller, "screening-sim", "forced_open", within_s=20)
        report = await health(caller(Role.ANALYST))
        assert report["status"] == "degraded"
        assert breaker_state(report, "core-api") == "closed"  # only the named dependency

        refused = await screen(caller(Role.ANALYST))
        assert (refused["status"], refused["reason"]) == ("deferred", "circuit_open")
    finally:
        table().delete_item(TableName=RATE_LIMIT_TABLE, Key={"pk": VENDOR_FLAG["pk"]})
        await until_state(caller, "screening-sim", "closed", within_s=20)

    assert (await screen(caller(Role.ANALYST)))["status"] == "completed"


async def test_the_vendor_breaker_opens_when_the_vendor_fails_and_closes_when_it_heals(
    caller: CallerFactory, vendor_restored: None
) -> None:
    await reset_vendor_breaker(caller)  # an empty window: the count below is exact

    async with vendor_down():
        answers: list[dict[str, Any]] = []
        for _ in range(11):  # a window of ten failures opens it; the eleventh finds it open
            # A fresh principal each time: a session costs its handshake as well as the call,
            # so a few screenings empty one principal's bucket. The pause keeps under the
            # instance's own quota of five screenings a second.
            answers.append(await screen(caller(Role.ANALYST)))
            await asyncio.sleep(0.3)

        assert {a["status"] for a in answers} == {"deferred"}  # never an error result
        assert [a["reason"] for a in answers] == ["vendor_unavailable"] * 10 + ["circuit_open"]
        assert 25 < answers[-1]["retry_after_s"] <= 30  # the 30 s open duration, a little spent
        assert breaker_state(await health(caller(Role.ANALYST)), "core-api") == "closed"

    # The vendor is back. The breaker lets probes through after its open duration (30 s); it
    # takes three successful probes in a row to close it, not one.
    await until_state(caller, "screening-sim", "half_open", within_s=45, every_s=3)
    for probe in (1, 2):
        assert (await screen(caller(Role.ANALYST)))["status"] == "completed"
        assert breaker_state(await health(caller(Role.ANALYST)), "screening-sim") == "half_open", (
            f"closed after {probe} probe(s)"
        )
    assert (await screen(caller(Role.ANALYST)))["status"] == "completed"
    assert breaker_state(await health(caller(Role.ANALYST)), "screening-sim") == "closed"


@pytest.mark.parametrize(("client_timeout_ms", "refused"), [("400", True), ("2000", False)])
async def test_a_call_with_too_little_time_is_refused_before_anyone_is_asked(
    caller: CallerFactory, client_timeout_ms: str, refused: bool
) -> None:
    who = caller(Role.ANALYST)
    headers = {
        **MCP_HEADERS,
        "Authorization": f"Bearer {who.token}",
        "X-Client-Timeout-Ms": client_timeout_ms,
    }
    async with httpx.AsyncClient() as http:
        answer = await http.post(
            f"{GATEWAY}/mcp", headers=headers, json=rpc_body("get_service_health")
        )

    result = answer.json()["result"]
    assert result["isError"] is refused  # under 450 ms there is nothing to ask anyone in
    if refused:
        assert result["structuredContent"]["error"]["code"] == "deadline_exceeded"
