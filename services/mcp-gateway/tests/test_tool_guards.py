"""Guards that hold for every tool, including ones added later.

The scope table is the LLD's (§6), every registered tool appears in it, and a tool missing
from it cannot be called: forgetting to declare a scope fails closed.
"""

import json
import re
from pathlib import Path
from urllib.parse import urlsplit

import pytest
from fastmcp import Client
from gateway_harness import FakeCoreApi, access_token, gateway
from mcp import MCPError

from mcp_gateway.auth.scopes import RESOURCE_SCOPES, TOOL_SCOPES, Role, Scope

pytestmark = pytest.mark.anyio

LLD = Path(__file__).parents[3] / "docs" / "architecture" / "lld" / "mcp-gateway.md"


def _lld_tool_scopes() -> dict[str, Scope]:
    section = LLD.read_text(encoding="utf-8").split("## 6. Tool scopes", 1)[1].split("\n## ", 1)[0]
    rows = re.findall(r"^\| `(\w+)` \| `([a-z:]+)` \|", section, flags=re.MULTILINE)
    return {tool: Scope(scope) for tool, scope in rows}


def test_tool_scopes_are_the_llds() -> None:
    assert dict(TOOL_SCOPES) == _lld_tool_scopes()


async def test_every_registered_tool_declares_a_scope() -> None:
    async with Client(gateway(FakeCoreApi(), access_token())) as client:
        names = {tool.name for tool in await client.list_tools()}

    assert names <= set(TOOL_SCOPES), names - set(TOOL_SCOPES)


async def test_a_tool_without_a_declared_scope_cannot_be_called() -> None:
    server = gateway(FakeCoreApi(), access_token(Role.COMPLIANCE_OFFICER))

    @server.tool
    async def undeclared() -> str:  # pyright: ignore[reportUnusedFunction]
        return "should never run"

    async with Client(server) as client:
        result = await client.call_tool("undeclared", {}, raise_on_error=False)

    assert result.is_error
    assert result.structured_content is not None
    assert result.structured_content["error"]["code"] == "forbidden"


async def test_every_registered_resource_declares_a_scope() -> None:
    async with Client(gateway(FakeCoreApi(), access_token())) as client:
        templates = await client.list_resource_templates()
        resources = await client.list_resources()

    schemes = {
        urlsplit(uri).scheme
        for uri in [t.uri_template for t in templates] + [str(r.uri) for r in resources]
    }
    assert schemes <= set(RESOURCE_SCOPES), schemes - set(RESOURCE_SCOPES)


async def test_a_resource_without_a_declared_scope_cannot_be_read() -> None:
    server = gateway(FakeCoreApi(), access_token(Role.COMPLIANCE_OFFICER))

    @server.resource("undeclared://thing")
    def undeclared() -> str:  # pyright: ignore[reportUnusedFunction]
        return "should never be read"

    async with Client(server) as client:
        with pytest.raises(MCPError) as caught:
            await client.read_resource("undeclared://thing")

    assert json.loads(caught.value.message)["error"]["code"] == "forbidden"
