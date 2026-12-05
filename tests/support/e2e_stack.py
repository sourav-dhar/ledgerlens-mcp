"""What the end-to-end tests share: where the stack is, who is calling, what data it holds.

Kept apart from `tests/e2e/conftest.py` because pytest's importlib mode cannot import a
conftest; the fixtures there build these.
"""

import os
from collections.abc import AsyncGenerator, Callable
from contextlib import asynccontextmanager
from dataclasses import dataclass
from typing import Any

import boto3
from fastmcp import Client

from mcp_gateway.auth.scopes import Role

GATEWAY = os.environ.get("E2E_GATEWAY_URL", "http://127.0.0.1:8700")
CORE_API = os.environ.get("E2E_CORE_API_URL", "http://127.0.0.1:8701")
DATABASE = os.environ.get(
    "E2E_DATABASE_URL", "postgresql://kosha:kosha-local-only@127.0.0.1:55432/kosha"
)
DYNAMODB = os.environ.get("E2E_DYNAMODB_URL", "http://127.0.0.1:4566")
SCREENING = os.environ.get("E2E_SCREENING_URL", "http://127.0.0.1:8702")
RATE_LIMIT_TABLE = "kosha-rate-limits"
IDP_PORT = 8710
"""Fixed, because `compose.e2e.yaml` tells the gateway where to fetch the JWKS."""

NO_STACK = "the stack is not up as the end-to-end tests need it: run `uv run poe up-e2e` first"


@dataclass(frozen=True)
class Caller:
    """A principal of its own: tokens for it share no rate-limit bucket with any other test."""

    token: str
    sub: str
    client_id: str
    role: Role | None


type CallerFactory = Callable[..., Caller]
"""Makes a principal of its own: `caller(Role.ANALYST)`, with token options as keywords."""


@asynccontextmanager
async def mcp(who: Caller) -> AsyncGenerator[Client[Any]]:
    """An MCP client on the gateway's real Streamable HTTP endpoint, signed in as ``who``."""
    async with Client(f"{GATEWAY}/mcp", auth=who.token) as client:
        yield client


@dataclass(frozen=True)
class Seed:
    """Real rows the seeded database already holds."""

    customer_id: str
    pan_last4: str
    cif_number: str
    mobile: str
    account_id: str
    busy_account_id: str
    txn_id: str
    alert_id: str
    dispute_txn_id: str
    review_txn_id: str
    lost_txn_id: str
    doc_code: str


def rpc_body(tool: str, arguments: dict[str, Any] | None = None) -> dict[str, Any]:
    """The JSON-RPC request for one tool call, for tests that need the raw HTTP answer."""
    return {
        "jsonrpc": "2.0",
        "id": 1,
        "method": "tools/call",
        "params": {"name": tool, "arguments": arguments or {}},
    }


MCP_HEADERS = {"Accept": "application/json, text/event-stream"}


def stored_tokens(key: str) -> float | None:
    table = boto3.client(  # pyright: ignore[reportUnknownMemberType]
        "dynamodb",
        endpoint_url=DYNAMODB,
        region_name="eu-north-1",
        aws_access_key_id="test",
        aws_secret_access_key="test",  # noqa: S106 — LocalStack accepts any credentials
    )
    item = table.get_item(TableName=RATE_LIMIT_TABLE, Key={"pk": {"S": key}}).get("Item")
    return float(item["tokens"]["N"]) if item else None  # pyright: ignore[reportTypedDictNotRequiredAccess]
