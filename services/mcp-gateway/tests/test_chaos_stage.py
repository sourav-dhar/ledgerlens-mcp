"""Stage 5: a signed chaos header arms a fault, and anything else is ignored (resilience LLD §9).

Over the deployed transport, as an operator's client would send it. A fault shows as the
tool failing without core-api having been asked; a header that is not honoured shows as the
call succeeding exactly as it would without one.
"""

import hmac
import logging
import time
from collections.abc import Callable
from functools import partial
from types import SimpleNamespace
from typing import Any

import pytest
from chaos_header import CHAOS_KEY, HEADER, OPERATOR, chaos_header, sign
from gateway_harness import FakeCoreApi
from gateway_http import call, serve
from httpx import AsyncClient
from identity_provider import FakeIdentityProvider
from pydantic import ValidationError

from core_api.schemas.customers import CustomerSearchResult
from mcp_gateway import chaos
from mcp_gateway.auth.scopes import ROLE_SCOPES, Role
from mcp_gateway.middleware.chaos import ChaosStage
from mcp_gateway.settings import Settings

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
    http: AsyncClient,
    idp: FakeIdentityProvider,
    header: str | None,
    *,
    client_id: str = OPERATOR,
    sub: str | None = None,
) -> dict[str, Any]:
    """Search as ``client_id``; unless told otherwise the caller is the client itself, as a
    client-credentials token is."""
    result = await call(
        http,
        "search_customers",
        {"name": "Ravi"},
        idp.token(client_id=client_id, sub=sub or client_id),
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


OTHER_KEY = "another-key-" + "z" * 24
DIGITS = "9" * 5000


def _tampered() -> str:
    return chaos_header().replace("fault=error", "fault=latency")


def _unsigned() -> str:
    return chaos_header().rsplit(";sig=", 1)[0]


def _without_client() -> str:
    return sign(f"v1;target=core-api;fault=error;exp={int(time.time()) + 300}")


def _expired() -> str:
    return chaos_header(exp=int(time.time()) - 1)


def _too_far_ahead() -> str:
    return chaos_header(exp=int(time.time()) + 16 * 60)


type Make = Callable[[], str]
"""Headers are made inside the test, so none depends on when the module was imported."""


def _case(
    make: Make,
    reason: str | None,
    id_: str,
    *,
    settings: dict[str, Any] | None = None,
    client_id: str = OPERATOR,
    sub: str | None = None,
) -> Any:
    return pytest.param(settings or {}, make, client_id, sub, reason, id=id_)


NOT_HONOURED = [
    _case(chaos_header, None, "chaos-disabled", settings={"chaos_enabled": False}),
    # A disabled gateway has no chaos stage to notice, let alone note, an attempt.
    _case(
        partial(chaos_header, key=OTHER_KEY),
        None,
        "chaos-disabled-bad-signature",
        settings={"chaos_enabled": False},
    ),
    _case(chaos_header, "no_key", "no-key", settings={"chaos_key": None}),
    _case(chaos_header, "not_operator", "client-not-listed", client_id="console"),
    _case(
        chaos_header,  # minted for the operator client itself: only the machine check stops it
        "not_machine_client",
        "operator-client-with-a-person-behind-it",
        sub="staff-0042",
    ),
    _case(partial(chaos_header, key=OTHER_KEY), "bad_signature", "wrong-key"),
    _case(_tampered, "bad_signature", "tampered-field"),
    _case(_unsigned, "malformed", "unsigned"),
    _case(lambda: "gibberish", "malformed", "not-a-header"),
    _case(_without_client, "malformed", "no-client-field"),
    _case(
        partial(chaos_header, client="other-ops"), "client_mismatch", "minted-for-another-client"
    ),
    _case(_expired, "expired", "expired"),
    _case(_too_far_ahead, "too_far_ahead", "too-far-ahead"),
    _case(partial(chaos_header, target="openai"), "unknown_target", "not-a-dependency"),
    _case(partial(chaos_header, target="nowhere"), "unknown_target", "unknown-target"),
    _case(partial(chaos_header, "explode"), "unknown_fault", "unknown-fault"),
    _case(partial(chaos_header, "latency", ms="soon"), "bad_number", "ms-not-a-number"),
    _case(partial(chaos_header, "latency", ms="60001"), "bad_number", "ms-too-big"),
    _case(partial(chaos_header, p="1.5"), "bad_number", "p-above-one"),
    _case(partial(chaos_header, p="nan"), "bad_number", "p-nan"),
    _case(partial(chaos_header, version="v2"), "unsupported_version", "wrong-version"),
    _case(partial(chaos_header, exp=DIGITS), "bad_number", "expiry-of-5000-digits"),
    _case(partial(chaos_header, "latency", ms=DIGITS), "bad_number", "ms-of-5000-digits"),
    _case(partial(chaos_header, p=DIGITS), "bad_number", "p-of-5000-digits"),
]


@pytest.mark.parametrize(("settings", "make", "client_id", "sub", "reason"), NOT_HONOURED)
async def test_a_header_that_is_not_honoured_is_ignored_and_noted(
    *,
    idp: FakeIdentityProvider,
    core: FakeCoreApi,
    caplog: pytest.LogCaptureFixture,
    settings: dict[str, Any],
    make: Make,
    client_id: str,
    sub: str | None,
    reason: str | None,
) -> None:
    caplog.set_level(logging.WARNING)
    header = make()

    async with serve(idp, core_api=core, **{**ENABLED, **settings}) as http:
        result = await _search(http, idp, header, client_id=client_id, sub=sub)

    assert not result["isError"]  # the call went through exactly as without the header
    assert len(core.requests) == 1
    noted = [r.getMessage() for r in caplog.records if "chaos" in r.getMessage()]
    if reason is None:
        assert noted == []
    else:
        [line] = noted
        assert f"reason={reason}" in line
        assert f"client_id={client_id}" in line
        assert f"sub={sub or client_id}" in line
        assert "tool=search_customers" in line
    assert CHAOS_KEY not in caplog.text
    assert header.rsplit(";sig=", 1)[-1] not in caplog.text


async def test_an_operator_may_use_a_header_minted_for_it_among_several_listed(
    idp: FakeIdentityProvider, core: FakeCoreApi
) -> None:
    listed: dict[str, Any] = {**ENABLED, "chaos_operator_clients": f"other-ops, {OPERATOR}"}
    async with serve(idp, core_api=core, **listed) as http:
        result = await _search(http, idp, chaos_header("error", client=OPERATOR))

    assert result["isError"]


async def test_a_real_client_credentials_token_arms_the_fault(
    idp: FakeIdentityProvider, core: FakeCoreApi
) -> None:
    """Cognito's shape: no group, the client is its own subject, its Role is configured."""
    token = idp.token(None, scopes=ROLE_SCOPES[Role.ANALYST], sub=OPERATOR, client_id=OPERATOR)
    configured: dict[str, Any] = {**ENABLED, "machine_client_roles": {OPERATOR: Role.ANALYST}}

    async with serve(idp, core_api=core, **configured) as http:
        response = await call(
            http,
            "search_customers",
            {"name": "Ravi"},
            token,
            headers={HEADER: chaos_header("error")},
        )

    assert response.json()["result"]["isError"]
    assert core.requests == []


async def test_an_honoured_fault_is_traced_with_who_armed_what(
    idp: FakeIdentityProvider, core: FakeCoreApi, caplog: pytest.LogCaptureFixture
) -> None:
    caplog.set_level(logging.WARNING)
    exp = int(time.time()) + 120
    header = chaos_header("latency", ms="250", p="0.5", exp=exp)

    async with serve(idp, core_api=core, **ENABLED) as http:
        await _search(http, idp, header)

    [line] = [r.getMessage() for r in caplog.records if "chaos" in r.getMessage()]
    assert line == (
        f"chaos fault armed: client_id={OPERATOR} sub={OPERATOR} tool=search_customers "
        f"target=core-api fault=latency ms=250 p=0.5 exp={exp}"
    )
    assert CHAOS_KEY not in caplog.text
    assert header.rsplit(";sig=", 1)[-1] not in caplog.text


async def test_a_chaos_header_can_never_fail_the_call_whatever_goes_wrong_with_it(
    idp: FakeIdentityProvider,
    core: FakeCoreApi,
    caplog: pytest.LogCaptureFixture,
    monkeypatch: pytest.MonkeyPatch,
) -> None:
    def broken(*_: object, **__: object) -> chaos.ArmedFault:
        msg = "echoes a field value"
        raise RuntimeError(msg)

    monkeypatch.setattr(chaos, "parse", broken)
    caplog.set_level(logging.WARNING)

    async with serve(idp, core_api=core, **ENABLED) as http:
        result = await _search(http, idp, chaos_header())

    assert not result["isError"]
    assert "reason=malformed" in caplog.text
    assert "error=RuntimeError" in caplog.text  # a bug in the parser is told from a bad header
    assert "echoes a field value" not in caplog.text  # but its message may echo the header


async def test_the_signature_is_compared_with_compare_digest(
    idp: FakeIdentityProvider, core: FakeCoreApi, monkeypatch: pytest.MonkeyPatch
) -> None:
    header = chaos_header()
    signature = header.rsplit(";sig=", 1)[1].encode()
    compared: list[tuple[bytes, bytes]] = []

    def compare(a: bytes, b: bytes) -> bool:
        compared.append((a, b))
        return hmac.compare_digest(a, b)

    monkeypatch.setattr(chaos, "hmac", SimpleNamespace(new=hmac.new, compare_digest=compare))

    async with serve(idp, core_api=core, **ENABLED) as http:
        await _search(http, idp, header)

    assert compared == [(signature, signature)]  # the one it computed, and the one it was sent


@pytest.mark.parametrize("key", ["", ",", "   ", " , ", "k" * 31])
def test_a_chaos_key_that_is_empty_or_short_stops_the_gateway_starting(key: str) -> None:
    with pytest.raises(ValueError, match="at least 32 bytes"):
        Settings.model_validate({"chaos_key": key})


def test_a_chaos_key_is_one_key_not_a_list() -> None:
    assert Settings.model_validate({"chaos_key": "k" * 40 + ",x"}).chaos_key is not None


def test_a_stage_will_not_be_built_with_a_key_too_short_to_sign_with() -> None:
    with pytest.raises(ValueError, match="at least 32 bytes"):
        ChaosStage(key=b"", operators=[OPERATOR])


def test_a_header_signed_with_no_key_is_not_honoured_by_a_verifier_given_no_key() -> None:
    header = chaos_header(key="")

    with pytest.raises(ValueError, match="at least 32 bytes"):
        chaos.parse(header, b"", now=time.time(), client_id=OPERATOR)


@pytest.mark.parametrize(
    ("setting", "value"),
    [
        ("chaos_key", "SECRETSECRETSECRETSECRET"),
        ("internal_signing_key", "SECRETSECRETSECRETSECRET"),
        ("cursor_keys", "SECRETSECRETSECRETSECRET"),
    ],
)
def test_a_rejected_secret_is_not_printed_in_the_startup_error(setting: str, value: str) -> None:
    with pytest.raises(ValidationError) as failed:
        Settings.model_validate({setting: value})

    text = str(failed.value)
    assert value not in text
    assert setting in text
    assert "at least 32 bytes" in text
