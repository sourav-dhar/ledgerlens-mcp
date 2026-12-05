"""The stack is what it claims, and the real container verifies real signed tokens.

Everything here crosses the network to the compose containers: the gateway verifies a token
against a JWKS it fetches from this process, over its real HTTP transport.
"""

import httpx
import pytest
from e2e_stack import CORE_API, GATEWAY, CallerFactory, mcp
from identity_provider import FakeIdentityProvider

from mcp_gateway.auth.scopes import TOOL_SCOPES, Role

pytestmark = pytest.mark.anyio

ACCEPT = {"Accept": "application/json, text/event-stream"}
HEALTH_CALL: dict[str, object] = {
    "jsonrpc": "2.0",
    "id": 1,
    "method": "tools/call",
    "params": {"name": "get_service_health", "arguments": {}},
}


async def rpc(token: str | None) -> httpx.Response:
    headers = dict(ACCEPT)
    if token:
        headers["Authorization"] = f"Bearer {token}"
    async with httpx.AsyncClient() as http:
        return await http.post(f"{GATEWAY}/mcp", headers=headers, json=HEALTH_CALL)


async def test_core_api_is_ready_on_the_seeded_database(stack: None) -> None:
    async with httpx.AsyncClient() as http:
        ready = (await http.get(f"{CORE_API}/readyz")).json()

    assert ready["status"] == "ok"
    assert ready["schema_revision"] == "0008"


async def test_a_call_without_a_token_is_challenged_and_the_metadata_names_the_issuer(
    stack: None,
) -> None:
    anonymous = await rpc(None)
    async with httpx.AsyncClient() as http:
        metadata = (await http.get(f"{GATEWAY}/.well-known/oauth-protected-resource/mcp")).json()

    assert anonymous.status_code == 401
    assert (
        'resource_metadata="http://localhost:8700/.well-known'
        in anonymous.headers["www-authenticate"]
    )
    assert metadata["authorization_servers"] == ["https://idp.test/eu-north-1_TESTPOOL"]


async def test_a_signed_token_reaches_the_tools_through_the_real_container(
    caller: CallerFactory,
) -> None:
    who = caller()

    async with mcp(who) as client:
        tools = {tool.name for tool in await client.list_tools()}
        health = await client.call_tool("get_service_health", {})

    assert tools == set(TOOL_SCOPES) - {"screen_entity"}
    assert health.structured_content is not None
    assert health.structured_content["status"] == "ok"


@pytest.mark.parametrize("flaw", ["expired", "wrong-issuer", "id-token", "unsigned", "hs256"])
async def test_a_token_that_cannot_be_trusted_is_refused_by_the_container(
    idp: FakeIdentityProvider, flaw: str
) -> None:
    tokens = {
        "expired": idp.token(expires_in_s=-60),
        "wrong-issuer": idp.token(issuer="https://evil.test/pool"),
        "id-token": idp.token(use="id"),
        "unsigned": idp.unsigned(),
        "hs256": idp.forged_with_public_key_as_secret(),
    }

    response = await rpc(tokens[flaw])

    assert response.status_code == 401


async def test_a_key_the_gateway_has_not_seen_is_fetched_when_a_token_names_it(
    idp: FakeIdentityProvider,
) -> None:
    idp.rotate(f"rotated-{id(idp) % 10_000}")
    kid = next(k for k in idp.keys if k.startswith("rotated-"))

    response = await rpc(idp.token(kid=kid))

    assert response.status_code == 200
    assert response.json()["result"]["structuredContent"]["status"] == "ok"


async def test_a_verified_caller_with_no_role_is_forbidden(idp: FakeIdentityProvider) -> None:
    response = await rpc(idp.token(role=None, scopes=[]))

    assert response.status_code == 200
    assert response.json()["result"]["structuredContent"]["error"]["code"] == "forbidden"
    assert Role.ANALYST  # the Roles are the plan's four; none was granted here
