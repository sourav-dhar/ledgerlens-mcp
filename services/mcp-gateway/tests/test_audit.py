"""One audit record per tool call, success or failure (LLD §2 stage 9, security LLD §5).

Tools are called through the in-memory client as a Staff member in a given Role; the gateway
posts to a `FakeCoreApi` that verifies the signature, and the tests read what was posted.
Every posted body is also validated against core-api's own `AuditRecord`, so the two
services cannot drift apart on the contract.
"""

import hashlib
import json
import logging
from typing import Any

import anyio
import httpx
import pytest
from fastmcp import Client
from gateway_harness import SETTINGS, FakeCoreApi, access_token, core_api_error, gateway
from sample_data import customer_profile

from core_api.schemas.audit import AuditRecord
from core_api.schemas.customers import CustomerSearchResult, CustomerSummary
from kosha_domain.ids import IdPrefix, new_id
from kosha_domain.signing import ACTOR
from kosha_domain.vocabulary import CustomerStatus, Segment
from mcp_gateway.auth.scopes import Role

pytestmark = pytest.mark.anyio

CUSTOMER_ID = new_id(IdPrefix.CUSTOMER)
SHA256_OF_EMPTY_OBJECT = "44136fa355b3678a1146ad16f7e8649e94fb4fc21fe77e8310c060f61caaff8a"


def core_api(**routes: Any) -> FakeCoreApi:
    return FakeCoreApi(dict(routes))


def audits(api: FakeCoreApi) -> list[dict[str, Any]]:
    """The audit bodies the gateway posted, each checked against core-api's contract."""
    bodies: list[dict[str, Any]] = []
    for request in api.audit_requests:
        AuditRecord.model_validate_json(request.content)
        bodies.append(json.loads(request.content))
    return bodies


async def call(api: FakeCoreApi, tool: str, arguments: dict[str, Any] | None = None, **kw: Any):
    token = kw.pop("token", access_token(Role.ANALYST))
    async with Client(gateway(api, token, **kw)) as client:
        return await client.call_tool(tool, arguments or {}, raise_on_error=False)


async def test_a_successful_call_is_recorded_under_the_callers_name() -> None:
    api = core_api()

    await call(api, "get_service_health")

    [record] = audits(api)
    assert record["audit_id"].startswith("aud_")
    assert record["client_id"] == "console"
    assert record["roles"] == ["analyst"]
    assert record["tool_name"] == "get_service_health"
    assert record["args_hash"] == SHA256_OF_EMPTY_OBJECT
    assert record["outcome"] == "success"
    assert record["error_code"] is None
    assert record["pii_unmasked"] is False
    assert record["latency_ms"] >= 0
    assert api.audit_requests[0].headers[ACTOR] == "staff-0042"


async def test_every_call_gets_its_own_record() -> None:
    api = core_api()
    async with Client(gateway(api, access_token())) as client:
        for _ in range(3):
            await client.call_tool("get_service_health", {})

    ids = [record["audit_id"] for record in audits(api)]
    assert len(set(ids)) == 3


async def test_a_denied_call_is_recorded_and_never_reaches_the_tool() -> None:
    api = core_api()

    result = await call(api, "list_aml_alerts", token=access_token(Role.SUPPORT_AGENT))

    [record] = audits(api)
    assert result.is_error
    assert (record["outcome"], record["error_code"]) == ("denied", "forbidden")
    assert record["roles"] == ["support_agent"]
    assert not [r for r in api.requests if r.url.path.startswith("/v1/aml")]


async def test_a_verified_caller_without_a_role_is_recorded_as_unassigned() -> None:
    api = core_api()

    await call(api, "get_service_health", token=access_token(role=None))

    [record] = audits(api)
    assert (record["outcome"], record["error_code"]) == ("denied", "forbidden")
    assert record["roles"] == ["unassigned"]


async def test_a_failed_call_records_its_error_and_the_resource_it_asked_for() -> None:
    api = core_api(**{f"GET /v1/customers/{CUSTOMER_ID}": core_api_error(404, "not_found")})

    result = await call(api, "get_customer_profile", {"customer_id": CUSTOMER_ID})

    [record] = audits(api)
    assert result.is_error
    assert (record["outcome"], record["error_code"]) == ("error", "not_found")
    assert record["resource_ids"] == [CUSTOMER_ID]
    expected = hashlib.sha256(f'{{"customer_id":"{CUSTOMER_ID}"}}'.encode()).hexdigest()
    assert record["args_hash"] == expected


async def test_a_call_with_invalid_arguments_is_recorded_as_such() -> None:
    api = core_api()

    await call(api, "get_customer_profile", {"customer_id": "not-an-id"})

    [record] = audits(api)
    assert (record["outcome"], record["error_code"]) == ("error", "invalid_argument")
    assert record["resource_ids"] == []


async def test_an_unexpected_failure_is_recorded_as_internal() -> None:
    answer = httpx.Response(200, json={"nothing": "like the contract"})
    api = core_api(**{f"GET /v1/customers/{CUSTOMER_ID}": answer})

    await call(api, "get_customer_profile", {"customer_id": CUSTOMER_ID})

    [record] = audits(api)
    assert (record["outcome"], record["error_code"]) == ("error", "internal")


async def test_the_record_carries_the_trace_id_the_caller_was_given() -> None:
    api = core_api(**{f"GET /v1/customers/{CUSTOMER_ID}": core_api_error(404, "not_found")})

    result = await call(api, "get_customer_profile", {"customer_id": CUSTOMER_ID})

    assert result.structured_content is not None
    [record] = audits(api)
    assert record["trace_id"] == result.structured_content["error"]["trace_id"]


async def test_arguments_are_hashed_never_stored() -> None:
    api = core_api(**{"GET /v1/customers": core_api_error(404, "not_found")})

    await call(api, "search_customers", {"name": "Ravi Kumar", "mobile_last4": "4321"})

    [record] = audits(api)
    body = api.audit_requests[0].content.decode()
    assert "Ravi" not in body
    assert "4321" not in body
    assert len(record["args_hash"]) == 64


async def test_an_audit_write_that_fails_never_fails_the_call(
    caplog: pytest.LogCaptureFixture,
) -> None:
    api = core_api(**{"POST /v1/audit": core_api_error(503, "dependency_unavailable")})

    with caplog.at_level(logging.ERROR, logger="mcp_gateway"):
        result = await call(api, "get_service_health")

    assert not result.is_error
    assert any("audit" in r.getMessage().lower() for r in caplog.records)


class SlowAudit(FakeCoreApi):
    async def handle_async_request(self, request: httpx.Request) -> httpx.Response:
        if request.url.path == "/v1/audit":
            await anyio.sleep(5)
        return await super().handle_async_request(request)


async def test_a_slow_audit_write_cannot_hold_the_call_for_long() -> None:
    api = SlowAudit()
    settings = SETTINGS.model_copy(update={"audit_timeout_s": 0.2})

    with anyio.fail_after(2):
        result = await call(api, "get_service_health", settings=settings)

    assert not result.is_error


class FlakyAudit(FakeCoreApi):
    """Fails the first audit write with a 503, as a deploy or a failover might."""

    def __init__(self) -> None:
        super().__init__()
        self.failed_once = False

    async def handle_async_request(self, request: httpx.Request) -> httpx.Response:
        if request.url.path == "/v1/audit" and not self.failed_once:
            self.failed_once = True
            self.audit_requests.append(request)
            return core_api_error(503, "dependency_unavailable")
        return await super().handle_async_request(request)


async def test_a_retried_audit_write_carries_the_same_audit_id() -> None:
    api = FlakyAudit()

    await call(api, "get_service_health")

    bodies = [json.loads(r.content) for r in api.audit_requests]
    assert len(bodies) == 2
    assert bodies[0]["audit_id"] == bodies[1]["audit_id"]


async def test_a_call_with_no_verified_identity_has_nobody_to_record_it_for() -> None:
    api = core_api()

    result = await call(api, "get_service_health", token=None)

    assert result.is_error
    assert audits(api) == []


# --- pii_unmasked: any personal data a call shows that masking would have hidden

PROFILE_ID = new_id(IdPrefix.CUSTOMER)


def profile_core() -> FakeCoreApi:
    summary = CustomerSummary(
        customer_id=PROFILE_ID,
        cif_number="4000012345",
        full_name="Ravi Kumar",
        mobile="9876547890",
        segment=Segment.MASS,
        status=CustomerStatus.ACTIVE,
    )
    return FakeCoreApi(
        {
            f"GET /v1/customers/{PROFILE_ID}": customer_profile(PROFILE_ID),
            "GET /v1/customers": CustomerSearchResult(customers=[summary]),
        }
    )


@pytest.mark.parametrize(
    ("role", "unmasked"),
    [
        (Role.COMPLIANCE_OFFICER, True),
        (Role.ANALYST, False),
        (Role.SUPPORT_AGENT, False),
        (Role.DEMO_READONLY, False),
    ],
)
@pytest.mark.parametrize(
    ("tool", "arguments"),
    [
        ("get_customer_profile", {"customer_id": PROFILE_ID}),
        ("search_customers", {"cif_number": "4000012345"}),
    ],
)
async def test_a_call_is_flagged_when_it_shows_personal_data_the_role_would_not_see_masked(
    role: Role, unmasked: bool, tool: str, arguments: dict[str, Any]
) -> None:
    api = profile_core()

    await call(api, tool, arguments, token=access_token(role))

    [record] = audits(api)
    assert record["pii_unmasked"] is unmasked


@pytest.mark.parametrize(
    ("role", "unmasked"), [(Role.COMPLIANCE_OFFICER, True), (Role.ANALYST, False)]
)
async def test_reading_the_profile_as_a_resource_is_flagged_the_same_way(
    role: Role, unmasked: bool
) -> None:
    api = profile_core()

    async with Client(gateway(api, access_token(role))) as client:
        await client.read_resource(f"customer://{PROFILE_ID}")

    [record] = audits(api)
    assert record["pii_unmasked"] is unmasked


async def test_a_call_that_is_refused_shows_nothing_and_is_not_flagged() -> None:
    api = profile_core()
    token = access_token(Role.COMPLIANCE_OFFICER, scopes=frozenset())

    await call(api, "get_customer_profile", {"customer_id": PROFILE_ID}, token=token)

    [record] = audits(api)
    assert (record["outcome"], record["pii_unmasked"]) == ("denied", False)
