"""`screen_entity`: one name against the screening vendor, or a deferral the agent can act on.

The vendor is a script (`FakeScreeningSim`); core-api only receives the audit record. A
deferral is a normal result with `status: "deferred"`, never an `isError` one: the agent
reads `status` and comes back after `retry_after_s`.
"""

import asyncio
import json
from typing import Any

import httpx
import pytest
from fake_screening import (
    CLEAR,
    POTENTIAL_MATCH,
    TRUE_MATCH,
    FakeScreeningSim,
    rejected,
    unavailable,
)
from fake_time import FakeClock
from fastmcp import Client
from fastmcp.server.auth import AccessToken
from gateway_harness import SETTINGS, FakeCoreApi, access_token, gateway
from gateway_http import call, serve
from identity_provider import FakeIdentityProvider

from mcp_gateway.auth.scopes import ROLE_SCOPES, Role, Scope
from mcp_gateway.settings import Settings

pytestmark = pytest.mark.anyio

SCREENERS = [Role.ANALYST, Role.COMPLIANCE_OFFICER]
NOT_SCREENERS = [Role.SUPPORT_AGENT, Role.DEMO_READONLY]


async def _call(
    vendor: httpx.AsyncBaseTransport,
    token: AccessToken | None,
    args: dict[str, Any],
    *,
    settings: Settings = SETTINGS,
    core: FakeCoreApi | None = None,
) -> Any:
    server = gateway(core or FakeCoreApi(), token, settings=settings, screening_transport=vendor)
    async with Client(server) as client:
        return await client.call_tool("screen_entity", args, raise_on_error=False)


async def _ok(
    vendor: httpx.AsyncBaseTransport,
    args: dict[str, Any] | None = None,
    *,
    settings: Settings = SETTINGS,
) -> dict[str, Any]:
    result = await _call(
        vendor, access_token(Role.ANALYST), args or {"name": "Ravi Kumar"}, settings=settings
    )
    assert not result.is_error, result.content
    content: dict[str, Any] = result.structured_content
    return content


async def test_a_clear_name_comes_back_completed() -> None:
    vendor = FakeScreeningSim(httpx.Response(200, json=CLEAR))

    result = await _ok(vendor)

    assert result == {
        "status": "completed",
        "decision": "clear",
        "matches": [],
        "vendor_ref": "VND-0123456789",
        "screened_at": "2026-12-05T10:15:00Z",
        "retry_after_s": None,
        "reason": None,
    }
    [request] = vendor.requests
    assert json.loads(request.content) == {"name": "Ravi Kumar"}


@pytest.mark.parametrize(
    ("answer", "decision", "lists"),
    [
        (POTENTIAL_MATCH, "potential_match", ["ofac_sdn"]),
        (TRUE_MATCH, "true_match", ["un_sc", "internal_pep"]),
    ],
)
async def test_a_match_names_each_list_and_score(
    answer: dict[str, Any], decision: str, lists: list[str]
) -> None:
    result = await _ok(FakeScreeningSim(httpx.Response(200, json=answer)))

    assert (result["status"], result["decision"]) == ("completed", decision)
    assert [m["list_source"] for m in result["matches"]] == lists
    assert result["matches"][0]["matched_name"] == answer["matches"][0]["matched_name"]
    assert result["matches"][0]["match_score"] == answer["matches"][0]["match_score"]


@pytest.mark.parametrize("role", SCREENERS)
async def test_roles_that_screen_may(role: Role) -> None:
    vendor = FakeScreeningSim()

    result = await _call(vendor, access_token(role), {"name": "Ravi Kumar"})

    assert not result.is_error
    assert len(vendor.requests) == 1


@pytest.mark.parametrize("role", NOT_SCREENERS)
async def test_roles_without_screening_run_are_refused(role: Role) -> None:
    vendor = FakeScreeningSim()

    result = await _call(vendor, access_token(role), {"name": "Ravi Kumar"})

    body = result.structured_content["error"]
    assert (body["code"], body["message"]) == ("forbidden", "the screening:run scope is required")
    assert vendor.requests == []


async def test_a_token_narrowed_below_screening_run_is_refused() -> None:
    vendor = FakeScreeningSim()
    scopes = ROLE_SCOPES[Role.COMPLIANCE_OFFICER] - {Scope.SCREENING_RUN}

    result = await _call(
        vendor, access_token(Role.COMPLIANCE_OFFICER, scopes=scopes), {"name": "Ravi Kumar"}
    )

    assert result.structured_content["error"]["code"] == "forbidden"
    assert vendor.requests == []


async def test_without_a_verified_identity_the_call_is_unauthenticated() -> None:
    vendor = FakeScreeningSim()

    result = await _call(vendor, None, {"name": "Ravi Kumar"})

    assert result.structured_content["error"]["code"] == "unauthenticated"
    assert vendor.requests == []


@pytest.mark.parametrize(
    "args",
    [
        {},
        {"name": ""},
        {"name": "   \t "},
        {"name": "x" * 201},
        {"name": 7},
        {"name": "Ravi", "x": 1},
    ],
    ids=["missing", "empty", "blank", "too long", "not a string", "unknown argument"],
)
async def test_a_bad_name_is_refused_before_the_vendor_is_asked(args: dict[str, Any]) -> None:
    vendor = FakeScreeningSim()

    result = await _call(vendor, access_token(Role.ANALYST), args)

    assert result.structured_content["error"]["code"] == "invalid_argument"
    assert vendor.requests == []


async def test_a_refused_name_is_not_echoed_back() -> None:
    result = await _call(FakeScreeningSim(), access_token(Role.ANALYST), {"name": "Zed" * 100})

    assert "Zed" not in json.dumps(result.structured_content)


async def test_a_name_is_trimmed_and_may_be_exactly_200_characters() -> None:
    vendor = FakeScreeningSim()

    await _ok(vendor, {"name": "  " + "n" * 200 + "\n"})

    assert json.loads(vendor.requests[0].content) == {"name": "n" * 200}


async def test_the_vendor_rejecting_a_name_is_an_invalid_argument() -> None:
    result = await _call(
        FakeScreeningSim(rejected("the name has no letters")),
        access_token(Role.ANALYST),
        {"name": "1234"},
    )

    body = result.structured_content["error"]
    assert (body["code"], body["message"]) == (
        "invalid_argument",
        "the screening vendor rejected the name",  # its own words, free text, go no further
    )


async def test_a_vendor_that_fails_once_is_retried_and_the_answer_is_completed() -> None:
    vendor = FakeScreeningSim(unavailable(), httpx.Response(200, json=CLEAR))

    result = await _ok(vendor)

    assert result["status"] == "completed"
    assert len(vendor.requests) == 2


async def test_a_vendor_that_stays_down_is_a_deferral_not_an_error() -> None:
    vendor = FakeScreeningSim(unavailable())

    result = await _call(vendor, access_token(Role.ANALYST), {"name": "Ravi Kumar"})

    assert not result.is_error
    assert result.structured_content == {
        "status": "deferred",
        "decision": None,
        "matches": [],
        "vendor_ref": None,
        "screened_at": None,
        "retry_after_s": 1.0,
        "reason": "vendor_unavailable",
    }
    assert len(vendor.requests) == 2


async def test_a_vendor_that_times_out_is_a_deferral() -> None:
    vendor = FakeScreeningSim(httpx.ReadTimeout("no answer"))

    result = await _ok(vendor)

    assert (result["status"], result["reason"]) == ("deferred", "vendor_unavailable")


async def test_once_the_breaker_opens_the_vendor_is_not_asked_at_all() -> None:
    vendor = FakeScreeningSim(unavailable())
    settings = SETTINGS.model_copy(update={"screening_breaker_window": 2})
    server = gateway(FakeCoreApi(), access_token(), settings=settings, screening_transport=vendor)
    async with Client(server) as client:
        for _ in range(2):
            await client.call_tool("screen_entity", {"name": "Ravi Kumar"})
        asked = len(vendor.requests)

        third = await client.call_tool("screen_entity", {"name": "Ravi Kumar"})

    assert third.structured_content is not None
    assert (third.structured_content["status"], third.structured_content["reason"]) == (
        "deferred",
        "circuit_open",
    )
    assert 29 <= third.structured_content["retry_after_s"] <= 30  # what is left of the 30 s
    assert len(vendor.requests) == asked


async def test_an_empty_outbound_quota_defers_with_the_wait_for_a_token() -> None:
    vendor = FakeScreeningSim()
    settings = SETTINGS.model_copy(update={"screening_rate_per_s": 0.01, "screening_burst": 2})
    server = gateway(FakeCoreApi(), access_token(), settings=settings, screening_transport=vendor)
    async with Client(server) as client:
        await client.call_tool("screen_entity", {"name": "a"})
        await client.call_tool("screen_entity", {"name": "b"})

        third = await client.call_tool("screen_entity", {"name": "c"})

    assert third.structured_content is not None
    assert third.structured_content["status"] == "deferred"
    assert third.structured_content["reason"] == "rate_limited"
    # One token at 0.01 a second is 100 s, less what the first two calls took: a few ms.
    assert 99 <= third.structured_content["retry_after_s"] <= 100
    assert len(vendor.requests) == 2


class Held(httpx.AsyncBaseTransport):
    """A vendor that answers only once released."""

    def __init__(self) -> None:
        self.release = asyncio.Event()
        self.asked = asyncio.Event()
        self.requests: list[httpx.Request] = []

    async def handle_async_request(self, request: httpx.Request) -> httpx.Response:
        self.requests.append(request)
        self.asked.set()
        await self.release.wait()
        return httpx.Response(200, json=CLEAR)


async def test_a_full_bulkhead_defers_as_busy() -> None:
    vendor = Held()
    settings = SETTINGS.model_copy(update={"screening_bulkhead": 1})
    server = gateway(FakeCoreApi(), access_token(), settings=settings, screening_transport=vendor)
    async with Client(server) as client:
        first = asyncio.create_task(client.call_tool("screen_entity", {"name": "a"}))
        await vendor.asked.wait()

        second = await client.call_tool("screen_entity", {"name": "b"})
        vendor.release.set()
        completed = await first

    assert second.structured_content is not None
    assert (second.structured_content["status"], second.structured_content["reason"]) == (
        "deferred",
        "busy",
    )
    assert completed.structured_content is not None
    assert completed.structured_content["status"] == "completed"
    assert len(vendor.requests) == 1


async def test_a_call_with_no_time_left_is_refused_before_the_vendor_is_asked() -> None:
    idp, vendor = FakeIdentityProvider(), FakeScreeningSim()
    async with serve(idp, screening=vendor) as http:
        response = await call(
            http,
            "screen_entity",
            {"name": "Ravi Kumar"},
            idp.token(),
            headers={"X-Client-Timeout-Ms": "100"},
        )

    result = response.json()["result"]
    assert result["isError"]
    assert result["structuredContent"]["error"]["code"] == "deadline_exceeded"
    assert vendor.requests == []


async def test_the_audit_record_names_the_tool_and_not_the_name() -> None:
    core = FakeCoreApi()

    await _call(FakeScreeningSim(), access_token(Role.ANALYST), {"name": "Ravi Kumar"}, core=core)

    [record] = [json.loads(r.content) for r in core.audit_requests]
    assert (record["tool_name"], record["outcome"]) == ("screen_entity", "success")
    assert "Ravi" not in core.audit_requests[0].content.decode()


async def test_a_deferral_is_audited_as_a_success() -> None:
    core = FakeCoreApi()

    await _call(FakeScreeningSim(unavailable()), access_token(), {"name": "Ravi"}, core=core)

    [record] = [json.loads(r.content) for r in core.audit_requests]
    assert (record["tool_name"], record["outcome"]) == ("screen_entity", "success")


async def test_the_vendor_is_never_sent_the_signature_or_deadline_headers() -> None:
    vendor = FakeScreeningSim()

    await _ok(vendor)

    names = {name.lower() for name in vendor.requests[0].headers}
    assert names.isdisjoint({"x-request-deadline", "x-kosha-actor", "x-kosha-signature"})


def _breaker_state_after(server_health: dict[str, Any]) -> str:
    [_, vendor] = server_health["dependencies"]
    state: str = vendor["breaker_state"]
    return state


async def test_a_vendor_that_recovers_is_asked_again_once_the_breaker_lets_probes_through() -> None:
    clock = FakeClock()
    vendor = FakeScreeningSim(*[unavailable()] * 4, httpx.Response(200, json=CLEAR))
    settings = SETTINGS.model_copy(update={"screening_breaker_window": 2})
    server = gateway(
        FakeCoreApi(),
        access_token(),
        settings=settings,
        screening_transport=vendor,
        screening_clock=clock,
    )
    async with Client(server) as client:
        for _ in range(2):  # two failed screenings, each after its retry: the breaker opens
            await client.call_tool("screen_entity", {"name": "Ravi Kumar"})
        refused = await client.call_tool("screen_entity", {"name": "Ravi Kumar"})
        assert refused.structured_content is not None
        assert refused.structured_content["reason"] == "circuit_open"

        clock.advance(30.0)
        probes = [await client.call_tool("screen_entity", {"name": "Ravi Kumar"}) for _ in range(3)]
        health = await client.call_tool("get_service_health", {})

    assert [p.structured_content["status"] for p in probes if p.structured_content] == [
        "completed"
    ] * 3
    assert health.structured_content is not None
    assert _breaker_state_after(health.structured_content) == "closed"


async def test_a_vendor_error_is_a_deferral_and_counts_against_its_breaker() -> None:
    vendor = FakeScreeningSim(httpx.Response(500))
    settings = SETTINGS.model_copy(update={"screening_breaker_window": 2})
    server = gateway(FakeCoreApi(), access_token(), settings=settings, screening_transport=vendor)
    async with Client(server) as client:
        answers = [
            await client.call_tool("screen_entity", {"name": "Ravi Kumar"}) for _ in range(3)
        ]

    reasons = [a.structured_content["reason"] for a in answers if a.structured_content]
    assert reasons == ["vendor_unavailable", "vendor_unavailable", "circuit_open"]
    assert len(vendor.requests) == 2  # a 500 is not repeated, and the third call never left


async def test_a_vendor_that_limits_the_gateway_is_a_deferral_with_its_wait() -> None:
    vendor = FakeScreeningSim(httpx.Response(429, headers={"Retry-After": "7"}))

    result = await _ok(vendor)

    assert (result["status"], result["reason"], result["retry_after_s"]) == (
        "deferred",
        "rate_limited",
        7.0,
    )
    assert len(vendor.requests) == 1


async def test_a_gateway_the_vendor_does_not_know_is_a_defect_not_a_deferral() -> None:
    result = await _call(
        FakeScreeningSim(httpx.Response(401)), access_token(Role.ANALYST), {"name": "Ravi Kumar"}
    )

    assert result.is_error
    assert result.structured_content["error"]["code"] == "internal"


@pytest.mark.parametrize(
    "changes",
    [{"decision": "maybe"}, {"vendor_ref": "not-a-ref"}, {"screened_at": "2026-12-05T10:15:00"}],
)
async def test_an_answer_outside_the_contract_is_internal_and_never_shown(
    changes: dict[str, Any],
) -> None:
    result = await _call(
        FakeScreeningSim(httpx.Response(200, json={**CLEAR, **changes})),
        access_token(Role.ANALYST),
        {"name": "Ravi Kumar"},
    )

    assert result.structured_content["error"]["code"] == "internal"
    assert "maybe" not in json.dumps(result.structured_content)


async def test_a_match_score_the_vendor_made_up_is_not_passed_on() -> None:
    match = {**POTENTIAL_MATCH["matches"][0], "match_score": 1.7}
    result = await _call(
        FakeScreeningSim(httpx.Response(200, json={**POTENTIAL_MATCH, "matches": [match]})),
        access_token(Role.ANALYST),
        {"name": "Ravi Kumar"},
    )

    assert result.structured_content["error"]["code"] == "internal"
