"""Writes and the audit trail, through the real container, on the seeded database.

A write the user has agreed to happens once however often it is retried with its key; one
refused for scope or lacking agreement leaves nothing. Every call, successful or refused,
leaves a record under the caller's name, and a PAN reveal leaves two.

These really write: a review and a dispute on seeded transactions, and audit records, which
cannot be deleted by design (`docker compose down -v` and a reseed reset them).
"""

import hashlib
import uuid
from typing import Any

import psycopg
import pytest
from e2e_stack import CallerFactory, Seed, mcp
from fastmcp.client.client import CallToolResult

from mcp_gateway.auth.scopes import Role

pytestmark = pytest.mark.anyio


def structured(result: CallToolResult) -> dict[str, Any]:
    assert result.structured_content is not None, result
    return result.structured_content


def count(db: psycopg.Connection, sql: str, *params: object) -> int:
    [(n,)] = db.execute(sql, params).fetchall()  # pyright: ignore[reportArgumentType]
    return int(n)


async def test_a_review_is_written_once_however_often_it_is_retried(
    caller: CallerFactory, seed: Seed, db: psycopg.Connection
) -> None:
    who = caller(Role.ANALYST)
    key = str(uuid.uuid4())
    args: dict[str, Any] = {
        "txn_id": seed.review_txn_id,
        "reason": "e2e: round-amount pattern across three payees",
        "priority": "high",
        "idempotency_key": key,
        "confirm": True,
    }

    async with mcp(who) as client:
        first = structured(await client.call_tool("flag_transaction_for_review", args))
        retry = structured(await client.call_tool("flag_transaction_for_review", args))
        changed = await client.call_tool(
            "flag_transaction_for_review",
            {**args, "reason": "something else"},
            raise_on_error=False,
        )

    assert first["replayed"] is False
    assert retry["replayed"] is True
    assert retry["review_id"] == first["review_id"]
    assert (
        structured(changed)["error"]["code"] == "conflict"
    )  # the key was used for another request
    assert (
        count(
            db, "SELECT count(*) FROM ops.transaction_reviews WHERE txn_id = %s", seed.review_txn_id
        )
        == 1
    )
    assert (
        count(
            db,
            "SELECT count(*) FROM ops.outbox WHERE aggregate_id = %s",
            first["review_id"],
        )
        == 1
    )


async def test_a_dispute_is_written_once_and_a_second_is_refused_while_it_is_open(
    caller: CallerFactory, seed: Seed, db: psycopg.Connection
) -> None:
    who = caller(Role.SUPPORT_AGENT)
    key = str(uuid.uuid4())
    args: dict[str, Any] = {
        "txn_id": seed.dispute_txn_id,
        "reason_code": "unauthorised",
        "idempotency_key": key,
        "confirm": True,
    }

    async with mcp(who) as client:
        first = structured(await client.call_tool("raise_dispute", args))
        retry = structured(await client.call_tool("raise_dispute", args))
        second = await client.call_tool(
            "raise_dispute", {**args, "idempotency_key": str(uuid.uuid4())}, raise_on_error=False
        )

    assert (first["replayed"], retry["replayed"]) == (False, True)
    assert first["dispute_id"] == retry["dispute_id"]
    assert first["status"] == "raised"
    assert first["amount_display"].startswith("₹")
    assert structured(second)["error"]["code"] == "conflict"
    assert (
        count(db, "SELECT count(*) FROM ops.disputes WHERE txn_id = %s", seed.dispute_txn_id) == 1
    )
    assert (
        count(db, "SELECT count(*) FROM ops.outbox WHERE aggregate_id = %s", first["dispute_id"])
        == 1
    )


async def test_a_client_that_cannot_ask_its_user_must_say_the_user_agreed(
    caller: CallerFactory, seed: Seed, db: psycopg.Connection
) -> None:
    who = caller(Role.ANALYST)
    args: dict[str, Any] = {
        "txn_id": seed.txn_id,
        "reason": "e2e: no agreement given",
        "idempotency_key": str(uuid.uuid4()),
    }

    async with mcp(who) as client:
        result = await client.call_tool("flag_transaction_for_review", args, raise_on_error=False)

    assert structured(result)["error"]["code"] == "invalid_argument"
    assert (
        count(db, "SELECT count(*) FROM ops.transaction_reviews WHERE reason = %s", args["reason"])
        == 0
    )


async def test_every_call_leaves_a_record_under_the_callers_name(
    caller: CallerFactory, seed: Seed, db: psycopg.Connection
) -> None:
    who = caller(Role.COMPLIANCE_OFFICER)
    profile = {"customer_id": seed.customer_id}
    async with mcp(who) as client:
        await client.call_tool("get_service_health", {})
        await client.call_tool("get_customer_profile", profile)
        await client.call_tool("get_kyc_status", {**profile, "reveal_pan": True})
        await client.call_tool(
            "get_customer_profile",
            {"customer_id": "cus_01ARZ3NDEKTSV4RRFFQ69G5FAV"},
            raise_on_error=False,
        )

    trail = db.execute(
        "SELECT tool_name, outcome, error_code, pii_unmasked FROM ops.audit_log"
        " WHERE actor_sub = %s",
        [who.sub],
    ).fetchall()
    assert sorted(trail) == sorted(
        [
            ("get_service_health", "success", None, False),
            ("get_customer_profile", "success", None, True),  # a kyc:pii holder sees it unmasked
            ("get_customer_profile", "error", "not_found", False),
            ("get_kyc_status", "success", None, True),  # the gateway's record of the reveal
            ("unmask_pan", "success", None, True),  # core-api's, in the unmasking transaction
        ]
    )


async def test_a_refused_call_is_recorded_as_denied_under_its_role(
    caller: CallerFactory, db: psycopg.Connection
) -> None:
    who = caller(Role.SUPPORT_AGENT)
    async with mcp(who) as client:
        refused = await client.call_tool("list_aml_alerts", {}, raise_on_error=False)

    [row] = db.execute(
        "SELECT tool_name, outcome, error_code, roles FROM ops.audit_log WHERE actor_sub = %s",
        [who.sub],
    ).fetchall()
    assert structured(refused)["error"]["code"] == "forbidden"
    assert row == ("list_aml_alerts", "denied", "forbidden", ["support_agent"])


async def test_the_audit_record_ties_back_to_what_the_caller_was_shown(
    caller: CallerFactory, seed: Seed, db: psycopg.Connection
) -> None:
    who = caller(Role.ANALYST)
    arguments = {"customer_id": "cus_01ARZ3NDEKTSV4RRFFQ69G5FAV"}
    async with mcp(who) as client:
        result = await client.call_tool("get_customer_profile", arguments, raise_on_error=False)

    [row] = db.execute(
        "SELECT trace_id, args_hash, resource_ids, roles, client_id, latency_ms FROM ops.audit_log"
        " WHERE actor_sub = %s",
        [who.sub],
    ).fetchall()
    trace_id, args_hash, resource_ids, roles, client_id, latency_ms = row
    expected_hash = hashlib.sha256(b'{"customer_id":"cus_01ARZ3NDEKTSV4RRFFQ69G5FAV"}').hexdigest()
    assert trace_id == structured(result)["error"]["trace_id"]
    assert args_hash == expected_hash
    assert resource_ids == ["cus_01ARZ3NDEKTSV4RRFFQ69G5FAV"]
    assert (roles, client_id) == (["analyst"], who.client_id)
    assert isinstance(latency_ms, int)
    assert 0 <= latency_ms < 5_000
