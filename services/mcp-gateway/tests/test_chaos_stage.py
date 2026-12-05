"""Stage 5: a signed chaos header arms a fault, and anything else is ignored (resilience LLD §9).

Over the deployed transport, as an operator's client would send it. A fault shows as the
tool failing without core-api having been asked; a header that is not honoured shows as the
call succeeding exactly as it would without one.
"""

import logging
import time
from typing import Any

import pytest
from chaos_header import CHAOS_KEY, HEADER, OPERATOR, chaos_header
from gateway_harness import FakeCoreApi
from gateway_http import call, serve
from httpx import AsyncClient
from identity_provider import FakeIdentityProvider

from core_api.schemas.customers import CustomerSearchResult

pytestmark = pytest.mark.anyio

ENABLED: dict[str, Any] = {
    "chaos_enabled": True,
    "chaos_key": CHAOS_KEY,
    "chaos_operator_clients": OPERATOR,
}


@pytest.fixture
def idp() -> FakeIdentityProvider:
    return FakeIdentityProvider()


@pytest.fixture
def core() -> FakeCoreApi:
    return FakeCoreApi({"GET /v1/customers": CustomerSearchResult(customers=[])})


async def _search(
    http: AsyncClient, idp: FakeIdentityProvider, header: str | None, client_id: str = OPERATOR
) -> dict[str, Any]:
    result = await call(
        http,
        "search_customers",
        {"name": "Ravi"},
        idp.token(client_id=client_id),
        headers=None if header is None else {HEADER: header},
    )
    body: dict[str, Any] = result.json()["result"]
    return body


async def test_an_operators_signed_header_arms_the_fault(
    idp: FakeIdentityProvider, core: FakeCoreApi
) -> None:
    async with serve(idp, core_api=core, **ENABLED) as http:
        result = await _search(http, idp, chaos_header("error"))

    assert result["isError"]
    assert result["structuredContent"]["error"]["code"] == "dependency_unavailable"
    assert core.requests == []  # the fault struck before core-api was asked


def _tampered(header: str) -> str:
    return header.replace("fault=error", "fault=latency")


NOT_HONOURED = [
    pytest.param({"chaos_enabled": False}, chaos_header(), OPERATOR, None, id="chaos-disabled"),
    pytest.param(
        {"chaos_enabled": False},
        chaos_header(key="another-key-" + "z" * 24),
        OPERATOR,
        None,  # a disabled gateway has no chaos stage to notice, let alone note, an attempt
        id="chaos-disabled-bad-signature",
    ),
    pytest.param({"chaos_key": None}, chaos_header(), OPERATOR, "no_key", id="no-key"),
    pytest.param({}, chaos_header(), "console", "not_operator", id="client-not-listed"),
    pytest.param(
        {}, chaos_header(key="another-key-" + "z" * 24), OPERATOR, "bad_signature", id="wrong-key"
    ),
    pytest.param({}, _tampered(chaos_header()), OPERATOR, "bad_signature", id="tampered-field"),
    pytest.param({}, chaos_header().rsplit(";sig=", 1)[0], OPERATOR, "malformed", id="unsigned"),
    pytest.param({}, "gibberish", OPERATOR, "malformed", id="not-a-header"),
    pytest.param({}, chaos_header(exp=int(time.time()) - 1), OPERATOR, "expired", id="expired"),
    pytest.param(
        {},
        chaos_header(exp=int(time.time()) + 16 * 60),
        OPERATOR,
        "too_far_ahead",
        id="too-far-ahead",
    ),
    pytest.param(
        {}, chaos_header(target="openai"), OPERATOR, "unknown_target", id="not-a-dependency"
    ),
    pytest.param(
        {}, chaos_header(target="nowhere"), OPERATOR, "unknown_target", id="unknown-target"
    ),
    pytest.param({}, chaos_header("explode"), OPERATOR, "unknown_fault", id="unknown-fault"),
    pytest.param(
        {}, chaos_header("latency", ms="soon"), OPERATOR, "bad_number", id="ms-not-a-number"
    ),
    pytest.param({}, chaos_header("latency", ms="60001"), OPERATOR, "bad_number", id="ms-too-big"),
    pytest.param({}, chaos_header(p="1.5"), OPERATOR, "bad_number", id="p-above-one"),
    pytest.param({}, chaos_header(p="nan"), OPERATOR, "bad_number", id="p-nan"),
    pytest.param(
        {}, chaos_header(version="v2"), OPERATOR, "unsupported_version", id="wrong-version"
    ),
]


@pytest.mark.parametrize(("settings", "header", "client_id", "reason"), NOT_HONOURED)
async def test_a_header_that_is_not_honoured_is_ignored_and_noted(
    *,
    idp: FakeIdentityProvider,
    core: FakeCoreApi,
    caplog: pytest.LogCaptureFixture,
    settings: dict[str, Any],
    header: str,
    client_id: str,
    reason: str | None,
) -> None:
    caplog.set_level(logging.WARNING)

    async with serve(idp, core_api=core, **{**ENABLED, **settings}) as http:
        result = await _search(http, idp, header, client_id)

    assert not result["isError"]  # the call went through exactly as without the header
    assert len(core.requests) == 1
    noted = [r.getMessage() for r in caplog.records if "chaos" in r.getMessage()]
    if reason is None:
        assert noted == []
    else:
        [line] = noted
        assert f"reason={reason}" in line
    assert CHAOS_KEY not in caplog.text
    assert header.rsplit(";sig=", 1)[-1] not in caplog.text
