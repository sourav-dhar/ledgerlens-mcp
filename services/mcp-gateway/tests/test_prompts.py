"""The investigation prompts: templates that tell an agent how to use the tools, and nothing else.

A prompt is text a person picks and a model then follows, so it is held to three things: it
contains no data (only the identifier it was given, security LLD LLM07), it names only tools
and arguments that exist (a stale prompt would send an agent after a tool that is gone), and
it is as hard to misuse as a tool: a verified caller only, bad identifiers refused.
"""

import json
import re
from typing import cast

import pytest
from fastmcp import Client
from fastmcp.server.auth import AccessToken
from gateway_harness import FakeCoreApi, access_token, gateway
from mcp import MCPError
from mcp.types import TextContent

from kosha_domain.ids import IdPrefix, new_id
from mcp_gateway.auth.scopes import Role

pytestmark = pytest.mark.anyio

CUSTOMER_ID = new_id(IdPrefix.CUSTOMER)
OTHER_CUSTOMER_ID = new_id(IdPrefix.CUSTOMER)
ALERT_ID = new_id(IdPrefix.AML_ALERT)
TXN_ID = new_id(IdPrefix.TRANSACTION)
OTHER_TXN_ID = new_id(IdPrefix.TRANSACTION)

PROMPTS = {
    "investigate_suspicious_activity": {"customer_id": CUSTOMER_ID},
    "kyc_periodic_review": {"customer_id": CUSTOMER_ID},
    "dispute_triage": {"txn_id": TXN_ID},
}
TOOLS_EACH_NAMES = {
    "investigate_suspicious_activity": {
        "get_customer_profile",
        "get_kyc_status",
        "list_aml_alerts",
        "get_aml_alert",
        "list_accounts",
        "search_transactions",
        "get_spending_insights",
        "search_knowledge_base",
        "flag_transaction_for_review",
    },
    "kyc_periodic_review": {
        "get_kyc_status",
        "list_kyc_documents",
        "get_customer_profile",
        "list_aml_alerts",
        "search_knowledge_base",
    },
    "dispute_triage": {
        "get_transaction",
        "get_account_summary",
        "search_knowledge_base",
        "raise_dispute",
    },
}


def property_names(schema: object) -> set[str]:
    """Every property name anywhere in a JSON schema, `$defs` included."""
    names: set[str] = set()
    if isinstance(schema, dict):
        for key, value in cast("dict[str, object]", schema).items():
            if key == "properties" and isinstance(value, dict):
                names.update(cast("dict[str, object]", value))
            names |= property_names(cast("object", value))
    elif isinstance(schema, list):
        for item in cast("list[object]", schema):
            names |= property_names(item)
    return names


async def render(name: str, arguments: dict[str, str], token: AccessToken | None) -> str:
    async with Client(gateway(FakeCoreApi(), token)) as client:
        result = await client.get_prompt(name, arguments)
    [message] = result.messages
    assert message.role == "user"
    assert isinstance(message.content, TextContent)
    return message.content.text


async def refusal(name: str, arguments: dict[str, str], token: AccessToken | None) -> str:
    async with Client(gateway(FakeCoreApi(), token)) as client:
        with pytest.raises(MCPError) as caught:
            await client.get_prompt(name, arguments)
    return json.loads(caught.value.message)["error"]["code"]


async def test_the_three_investigation_prompts_are_offered_with_their_arguments() -> None:
    async with Client(gateway(FakeCoreApi(), access_token())) as client:
        prompts = await client.list_prompts()

    offered = {p.name: {(a.name, bool(a.required)) for a in p.arguments or []} for p in prompts}
    assert offered == {
        "investigate_suspicious_activity": {("customer_id", True), ("alert_id", False)},
        "kyc_periodic_review": {("customer_id", True)},
        "dispute_triage": {("txn_id", True)},
    }


@pytest.mark.parametrize("name", list(PROMPTS))
async def test_a_prompt_mentions_the_identifier_it_was_given(name: str) -> None:
    (value,) = PROMPTS[name].values()

    text = await render(name, PROMPTS[name], access_token(Role.ANALYST))

    assert value in text


@pytest.mark.parametrize("name", list(PROMPTS))
async def test_a_prompt_is_a_template_with_no_data_in_it(name: str) -> None:
    """Two different identifiers give the same text apart from the identifier."""
    ((key, first),) = PROMPTS[name].items()
    second = OTHER_TXN_ID if key == "txn_id" else OTHER_CUSTOMER_ID
    token = access_token(Role.ANALYST)

    one = await render(name, {key: first}, token)
    two = await render(name, {key: second}, token)

    assert one.replace(first, "<ID>") == two.replace(second, "<ID>")


async def test_the_optional_alert_is_named_when_given_and_absent_when_not() -> None:
    token = access_token(Role.ANALYST)
    name = "investigate_suspicious_activity"

    with_alert = await render(name, {"customer_id": CUSTOMER_ID, "alert_id": ALERT_ID}, token)
    without = await render(name, {"customer_id": CUSTOMER_ID}, token)

    assert ALERT_ID in with_alert
    assert ALERT_ID not in without


@pytest.mark.parametrize("name", list(PROMPTS))
async def test_a_prompt_names_the_tools_it_relies_on_and_only_tools_that_exist(name: str) -> None:
    async with Client(gateway(FakeCoreApi(), access_token())) as client:
        tools = await client.list_tools()
    known = {t.name for t in tools}
    parameters = {name for t in tools for name in property_names(cast("object", t.input_schema))}
    fields = {f for t in tools for f in property_names(cast("object", t.output_schema))}

    text = await render(name, PROMPTS[name], access_token(Role.ANALYST))

    named = set(re.findall(r"`([a-z]+(?:_[a-z0-9]+)+)`", text))
    assert TOOLS_EACH_NAMES[name] <= named
    assert named <= known | parameters | fields, named - known - parameters - fields


@pytest.mark.parametrize("name", list(PROMPTS))
async def test_a_prompt_tells_the_agent_to_stop_when_refused_and_to_ask_before_writing(
    name: str,
) -> None:
    text = await render(name, PROMPTS[name], access_token(Role.ANALYST))

    assert "forbidden" in text
    assert "reference material" in text
    assert "agree" in text


@pytest.mark.parametrize("role", list(Role))
async def test_every_role_can_fetch_a_prompt(role: Role) -> None:
    text = await render("kyc_periodic_review", {"customer_id": CUSTOMER_ID}, access_token(role))

    assert CUSTOMER_ID in text


@pytest.mark.parametrize(
    ("name", "arguments"),
    [
        ("investigate_suspicious_activity", {"customer_id": "not-an-id"}),
        ("investigate_suspicious_activity", {"customer_id": CUSTOMER_ID, "alert_id": "alr_bad"}),
        ("kyc_periodic_review", {"customer_id": TXN_ID}),
        ("dispute_triage", {"txn_id": CUSTOMER_ID}),
    ],
)
async def test_a_malformed_identifier_is_refused(name: str, arguments: dict[str, str]) -> None:
    assert await refusal(name, arguments, access_token(Role.ANALYST)) == "invalid_argument"


async def test_a_prompt_needs_a_verified_caller() -> None:
    assert await refusal("dispute_triage", {"txn_id": TXN_ID}, None) == "unauthenticated"


async def test_a_verified_caller_without_a_role_is_refused() -> None:
    token = access_token(role=None)

    assert await refusal("dispute_triage", {"txn_id": TXN_ID}, token) == "forbidden"


async def test_no_prompt_says_that_a_tool_for_finding_accounts_is_missing() -> None:
    token = access_token(Role.ANALYST)

    for name, arguments in PROMPTS.items():
        text = await render(name, arguments, token)
        assert "no tool lists" not in text.lower(), name
