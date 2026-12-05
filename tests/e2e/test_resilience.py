"""What P4 built, seen on the running stack: a lost response, a forced breaker, a healing one.

These need the e2e override (`compose.e2e.yaml`): chaos is on for one operator client, and the
simulator's own fault knobs are reachable on its published port. Each test puts back what it
changed, whatever happens: a breaker the test left open would fail the tests after it.
"""

import asyncio
import time
import uuid
from collections.abc import AsyncGenerator
from contextlib import asynccontextmanager
from typing import Any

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


def table() -> Any:
    return boto3.client(  # pyright: ignore[reportUnknownMemberType]
        "dynamodb",
        endpoint_url=DYNAMODB,
        region_name="eu-north-1",
        aws_access_key_id="test",
        aws_secret_access_key="test",  # noqa: S106 (LocalStack accepts any credentials)
    )


@asynccontextmanager
async def vendor_down() -> AsyncGenerator[None]:
    """The simulator answers every screening with a 503, until the block ends."""
    async with httpx.AsyncClient(base_url=SCREENING) as sim:
        put = await sim.put("/admin/chaos", json={"error_rate": 1.0})
        assert put.status_code == 200, "the simulator's chaos admin is off: use `poe up-e2e`"
        try:
            yield
        finally:
            await sim.delete("/admin/chaos")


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
        assert (
            count(
                db, "SELECT count(*) FROM ops.transaction_reviews WHERE txn_id = %s", args["txn_id"]
            )
            == 1
        )
        [(review_id,)] = db.execute(
            "SELECT review_id FROM ops.transaction_reviews WHERE txn_id = %s", [args["txn_id"]]
        ).fetchall()

        retried = await flag(http, fault=None)  # the caller asks again with the same key

    assert not retried["isError"], retried
    assert retried["structuredContent"]["replayed"] is True
    assert retried["structuredContent"]["review_id"] == review_id
    # Two lost attempts and a retry, and still one review and one outbox event.
    assert (
        count(db, "SELECT count(*) FROM ops.transaction_reviews WHERE txn_id = %s", args["txn_id"])
        == 1
    )
    assert count(db, "SELECT count(*) FROM ops.outbox WHERE aggregate_id = %s", review_id) == 1


async def test_an_operator_can_force_the_vendor_breaker_open_and_clear_it_for_every_instance(
    caller: CallerFactory,
) -> None:
    flag = {"pk": {"S": "breaker#screening-sim"}, "forced": {"BOOL": True}}
    table().put_item(TableName=RATE_LIMIT_TABLE, Item=flag)
    try:
        await until_state(caller, "screening-sim", "forced_open", within_s=20)
        report = await health(caller(Role.ANALYST))
        assert report["status"] == "degraded"
        assert breaker_state(report, "core-api") == "closed"  # only the named dependency

        refused = await screen(caller(Role.ANALYST))
        assert (refused["status"], refused["reason"]) == ("deferred", "circuit_open")
    finally:
        table().delete_item(TableName=RATE_LIMIT_TABLE, Key={"pk": flag["pk"]})

    await until_state(caller, "screening-sim", "closed", within_s=20)
    assert (await screen(caller(Role.ANALYST)))["status"] == "completed"


async def test_the_vendor_breaker_opens_when_the_vendor_fails_and_closes_when_it_heals(
    caller: CallerFactory,
) -> None:
    async with vendor_down():
        reasons: list[str] = []
        for _ in range(14):
            # A fresh principal each time: a session costs its handshake as well as the call,
            # so a few screenings empty one principal's bucket. The pause keeps under the
            # instance's own quota of five screenings a second.
            answer = await screen(caller(Role.ANALYST))
            assert answer["status"] == "deferred", answer  # never an error result
            reasons.append(answer["reason"])
            if answer["reason"] == "circuit_open":
                break
            await asyncio.sleep(0.3)

        assert reasons[0] == "vendor_unavailable"
        assert reasons[-1] == "circuit_open", reasons  # it opened, within a window of ten
        assert breaker_state(await health(caller(Role.ANALYST)), "core-api") == "closed"

    # The vendor is back. The breaker lets calls through again after its open duration (30 s),
    # three probes in a row close it, and a screening completes again.
    await until_state(caller, "screening-sim", "half_open", within_s=45, every_s=3)
    for _ in range(3):
        assert (await screen(caller(Role.ANALYST)))["status"] == "completed"
    await until_state(caller, "screening-sim", "closed", within_s=10)
