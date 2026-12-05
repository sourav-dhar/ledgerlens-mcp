"""End-to-end fixtures: the running compose stack, an identity provider it trusts, real data.

The stack is started separately (`uv run poe up-e2e`, with the seeded database from
`poe seed`); these tests talk to it only over the network, the way a client would. The one
thing they host themselves is the identity provider: a JWKS served from this process, which
the gateway container fetches (`compose.e2e.yaml` points it here), and tokens signed with
the matching key. Every test uses its own principal and client, so none shares a rate-limit
bucket with another.

These tests write to the local database (audit records, a few disputes and reviews). Audit
records cannot be deleted by design; `docker compose down -v && poe up-e2e && poe seed` resets.
"""

import random
import threading
import uuid
from collections.abc import Iterator

import db_rows as rows
import httpx
import psycopg
import pytest
import uvicorn
from e2e_stack import (
    CORE_API,
    DATABASE,
    GATEWAY,
    IDP_PORT,
    NO_STACK,
    Caller,
    CallerFactory,
    Seed,
)
from identity_provider import FakeIdentityProvider
from psycopg import sql
from starlette.applications import Starlette
from starlette.requests import Request
from starlette.responses import JSONResponse
from starlette.routing import Route

from mcp_gateway.auth.scopes import Role


def pytest_collection_modifyitems(items: list[pytest.Item]) -> None:
    for item in items:
        if "tests/e2e" in str(item.path).replace("\\", "/"):
            item.add_marker(pytest.mark.e2e)


@pytest.fixture(scope="session")
def stack() -> None:
    """Fail clearly, not with a connection error, when the stack is missing or not the e2e one."""
    try:
        health = httpx.get(f"{GATEWAY}/healthz", timeout=2)
        ready = httpx.get(f"{CORE_API}/readyz", timeout=2)
        metadata = httpx.get(f"{GATEWAY}/.well-known/oauth-protected-resource/mcp", timeout=2)
    except httpx.TransportError:
        pytest.fail(NO_STACK)
    if (health.status_code, ready.status_code, metadata.status_code) != (200, 200, 200):
        pytest.fail(
            f"{NO_STACK} (gateway {health.status_code}, core-api {ready.status_code}, "
            f"identity metadata {metadata.status_code})"
        )


class _IdentityServer(uvicorn.Server):
    def install_signal_handlers(self) -> None:  # runs in a thread: nothing to install
        pass


@pytest.fixture(scope="session")
def idp(stack: None) -> Iterator[FakeIdentityProvider]:
    """The identity provider the gateway container trusts, for the length of the session."""
    provider = FakeIdentityProvider(kid=f"e2e-{uuid.uuid4().hex[:10]}")

    async def jwks(_: Request) -> JSONResponse:
        return JSONResponse(provider.jwks())

    app = Starlette(routes=[Route("/jwks.json", jwks)])
    server = _IdentityServer(
        uvicorn.Config(app, host="0.0.0.0", port=IDP_PORT, log_level="warning")
    )
    thread = threading.Thread(target=server.run, daemon=True)
    thread.start()
    for _ in range(100):
        if server.started:
            break
        threading.Event().wait(0.05)
    assert server.started, f"could not serve the JWKS on port {IDP_PORT}"
    yield provider
    server.should_exit = True
    thread.join(timeout=5)


@pytest.fixture
def caller(idp: FakeIdentityProvider) -> CallerFactory:
    def make(role: Role | None = Role.ANALYST, **token_args: object) -> Caller:
        sub = f"e2e-{uuid.uuid4().hex[:10]}"
        client_id = f"e2e-client-{uuid.uuid4().hex[:8]}"
        token = idp.token(role, sub=sub, client_id=client_id, **token_args)  # pyright: ignore[reportArgumentType]
        return Caller(token, sub, client_id, role)

    return make


@pytest.fixture(scope="session")
def db(stack: None) -> Iterator[psycopg.Connection]:
    with psycopg.connect(DATABASE, autocommit=True) as connection:
        yield connection


def _scalar(db: psycopg.Connection, sql: str, *params: object) -> tuple[object, ...]:
    row = db.execute(sql, params).fetchone()  # pyright: ignore[reportArgumentType]
    assert row is not None, f"the seeded database has nothing for: {sql}"
    return row


@pytest.fixture(scope="session")
def seed(db: psycopg.Connection) -> Iterator[Seed]:
    customer_id, pan_last4, account_id, cif_number, mobile = _scalar(
        db,
        "SELECT k.customer_id, k.pan_last4, a.account_id, c.cif_number, c.mobile"
        " FROM kyc.kyc_profiles k"
        " JOIN core.customers c ON c.customer_id = k.customer_id"
        " JOIN core.accounts a ON a.customer_id = k.customer_id"
        " WHERE k.pan_token IS NOT NULL ORDER BY k.customer_id LIMIT 1",
    )
    [(busy_account_id,)] = db.execute(
        "SELECT account_id FROM core.accounts a WHERE"
        " (SELECT count(*) FROM core.transactions t WHERE t.account_id = a.account_id) > 80"
        " ORDER BY account_id LIMIT 1"
    ).fetchall()
    [(txn_id,)] = db.execute(
        "SELECT txn_id FROM core.transactions WHERE account_id = %s"
        " ORDER BY initiated_at DESC LIMIT 1",
        [account_id],
    ).fetchall()
    [(alert_id,)] = db.execute(
        "SELECT alert_id FROM risk.aml_alerts ORDER BY alert_id LIMIT 1"
    ).fetchall()

    def fresh_debit(table: str) -> str:
        # A recent successful debit that has not been disputed or reviewed; a random start
        # so repeated runs do not all go after the same one.
        query = sql.SQL(
            "SELECT t.txn_id FROM core.transactions t"
            " WHERE t.direction = 'debit' AND t.status = 'success'"
            "   AND t.initiated_at > now() - interval '40 days'"
            "   AND NOT EXISTS (SELECT 1 FROM {table} x WHERE x.txn_id = t.txn_id)"
            " OFFSET %s LIMIT 1"
        ).format(table=sql.Identifier(*table.split(".")))
        [(found,)] = db.execute(query, [random.randrange(0, 400)]).fetchall()
        return str(found)

    review_txn_id = fresh_debit("ops.transaction_reviews")
    lost_txn_id = fresh_debit("ops.transaction_reviews")
    while lost_txn_id == review_txn_id:  # each needs a transaction no other test has reviewed
        lost_txn_id = fresh_debit("ops.transaction_reviews")

    doc_id = rows.document(db, classification="confidential")
    # A word no corpus document uses, so the real corpus cannot crowd this chunk out.
    tagged = "Escalate structuring alerts tagged zygocactus."
    rows.chunk(db, doc_id, "confidential", chunk_index=0, content=tagged)
    rows.chunk(db, doc_id, "confidential", chunk_index=1, content="Record the reason in the case.")
    [(doc_code,)] = db.execute(
        "SELECT doc_code FROM kb.documents WHERE doc_id = %s", [doc_id]
    ).fetchall()
    try:
        yield Seed(
            customer_id=str(customer_id),
            pan_last4=str(pan_last4),
            cif_number=str(cif_number),
            mobile=str(mobile),
            account_id=str(account_id),
            busy_account_id=str(busy_account_id),
            txn_id=str(txn_id),
            alert_id=str(alert_id),
            dispute_txn_id=fresh_debit("ops.disputes"),
            review_txn_id=review_txn_id,
            lost_txn_id=lost_txn_id,
            doc_code=str(doc_code),
        )
    finally:
        db.execute("DELETE FROM kb.chunks WHERE doc_id = %s", [doc_id])
        db.execute("DELETE FROM kb.documents WHERE doc_id = %s", [doc_id])
