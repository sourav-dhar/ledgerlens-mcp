"""HTTP authentication (LLD §2 stage 2, ADR 0004, ADR 0018).

Every test goes over the deployed transport: a bearer token in, an HTTP status or a tool
result out. Tokens are minted and signed by `FakeIdentityProvider`, which also serves the
JWKS the gateway fetches, so what is verified here is the real verification path.
"""

import re
from collections.abc import Callable

import pytest
from gateway_http import AUTH, call, health, serve
from httpx import Response
from identity_provider import AUDIENCE, ISSUER, PUBLIC_URL, FakeIdentityProvider
from pydantic import ValidationError

from mcp_gateway.auth.scopes import Role, Scope
from mcp_gateway.settings import Settings

pytestmark = pytest.mark.anyio

CUSTOMER = "cus_01ARZ3NDEKTSV4RRFFQ69G5FAV"


def error_code(response: Response) -> str:
    result = response.json()["result"]
    assert result["isError"], result
    return result["structuredContent"]["error"]["code"]


@pytest.fixture
def idp() -> FakeIdentityProvider:
    return FakeIdentityProvider()


async def test_a_call_without_a_token_is_challenged_with_where_to_authenticate(
    idp: FakeIdentityProvider,
) -> None:
    async with serve(idp) as http:
        response = await health(http, None)

    assert response.status_code == 401
    challenge = response.headers["www-authenticate"]
    assert challenge.startswith("Bearer")
    assert f'resource_metadata="{PUBLIC_URL}/.well-known/oauth-protected-resource/mcp"' in challenge


async def test_a_valid_token_reaches_the_tool(idp: FakeIdentityProvider) -> None:
    async with serve(idp) as http:
        response = await health(http, idp.token())

    assert response.status_code == 200
    assert response.json()["result"]["structuredContent"]["status"] == "ok"


type Mint = Callable[[FakeIdentityProvider], str]

UNTRUSTWORTHY: dict[str, Mint] = {
    "expired": lambda idp: idp.token(expires_in_s=-60),
    "wrong-audience": lambda idp: idp.token(audience="https://other.test/mcp"),
    "no-audience": lambda idp: idp.token(audience=None),
    "wrong-issuer": lambda idp: idp.token(issuer="https://evil.test/pool"),
    "id-token-not-access-token": lambda idp: idp.token(use="id"),
    "no-token-use": lambda idp: idp.token(use=None),
    "hs256-confusion": lambda idp: idp.forged_with_public_key_as_secret(),
    "alg-none": lambda idp: idp.unsigned(),
    "garbage": lambda _: "not-a-jwt",
}


@pytest.mark.parametrize("name", list(UNTRUSTWORTHY))
async def test_a_token_that_cannot_be_trusted_is_refused_with_a_challenge(
    idp: FakeIdentityProvider, name: str
) -> None:
    async with serve(idp) as http:
        response = await health(http, UNTRUSTWORTHY[name](idp))

    assert response.status_code == 401
    assert response.headers["www-authenticate"].startswith("Bearer")
    assert "result" not in response.text


async def test_a_token_signed_by_a_key_the_issuer_does_not_publish_is_refused(
    idp: FakeIdentityProvider,
) -> None:
    idp.rotate("key-rogue", publish=False)

    async with serve(idp) as http:
        response = await health(http, idp.token(kid="key-rogue"))

    assert response.status_code == 401


async def test_the_key_set_is_fetched_once_and_reused(idp: FakeIdentityProvider) -> None:
    async with serve(idp) as http:
        for _ in range(3):
            assert (await health(http, idp.token())).status_code == 200

    assert idp.jwks_fetches == 1


async def test_a_rotated_key_is_found_by_refetching_the_key_set_once(
    idp: FakeIdentityProvider,
) -> None:
    async with serve(idp, jwks_refresh_interval_s=0) as http:
        assert (await health(http, idp.token())).status_code == 200
        idp.rotate("key-2")

        response = await health(http, idp.token(kid="key-2"))

    assert response.status_code == 200
    assert idp.jwks_fetches == 2


async def test_unknown_keys_cannot_make_the_gateway_hammer_the_issuer(
    idp: FakeIdentityProvider,
) -> None:
    idp.rotate("key-rogue", publish=False)

    async with serve(idp) as http:
        assert (await health(http, idp.token())).status_code == 200
        for _ in range(5):
            assert (await health(http, idp.token(kid="key-rogue"))).status_code == 401

    assert idp.jwks_fetches <= 2


async def test_an_unreachable_issuer_never_lets_a_token_through(idp: FakeIdentityProvider) -> None:
    idp.jwks_down = True

    async with serve(idp) as http:
        response = await health(http, idp.token())

    assert response.status_code in {401, 503}
    assert "result" not in response.text


async def test_the_audience_is_not_checked_when_none_is_configured(
    idp: FakeIdentityProvider,
) -> None:
    """Cognito access tokens carry no `aud` unless resource binding is on (ADR 0018)."""
    async with serve(idp, jwt_audience=None) as http:
        response = await health(http, idp.token(audience=None))

    assert response.status_code == 200


async def test_scopes_come_from_the_token_and_are_capped_by_the_role(
    idp: FakeIdentityProvider,
) -> None:
    only_customers = idp.token(Role.COMPLIANCE_OFFICER, scopes=[Scope.CUSTOMERS_READ])
    async with serve(idp) as http:
        allowed = await health(http, only_customers)
        refused = await call(http, "get_kyc_status", {"customer_id": CUSTOMER}, only_customers)

    assert allowed.status_code == 200
    assert error_code(refused) == "forbidden"


async def test_a_verified_token_without_a_role_is_forbidden(idp: FakeIdentityProvider) -> None:
    async with serve(idp) as http:
        response = await health(http, idp.token(role=None, scopes=list(Scope)))

    assert response.status_code == 200
    assert error_code(response) == "forbidden"


async def test_a_token_asking_for_more_than_its_role_allows_is_capped(
    idp: FakeIdentityProvider,
) -> None:
    greedy = idp.token(Role.SUPPORT_AGENT, scopes=list(Scope))
    async with serve(idp) as http:
        response = await call(http, "list_aml_alerts", {}, greedy)

    assert error_code(response) == "forbidden"


async def test_probes_stay_open_without_a_token(idp: FakeIdentityProvider) -> None:
    async with serve(idp) as http:
        responses = [await http.get(path) for path in ("/healthz", "/readyz")]

    assert [r.status_code for r in responses] == [200, 200]


async def test_protected_resource_metadata_names_the_issuer_and_the_scopes(
    idp: FakeIdentityProvider,
) -> None:
    async with serve(idp) as http:
        response = await http.get("/.well-known/oauth-protected-resource/mcp")

    assert response.status_code == 200
    metadata = response.json()
    assert metadata["resource"] == AUDIENCE
    assert [s.rstrip("/") for s in metadata["authorization_servers"]] == [ISSUER]
    assert set(metadata["scopes_supported"]) == {scope.value for scope in Scope}


async def test_an_expired_token_is_not_logged_with_its_value(
    idp: FakeIdentityProvider, caplog: pytest.LogCaptureFixture
) -> None:
    token = idp.token(expires_in_s=-60)
    async with serve(idp) as http:
        await health(http, token)

    assert token not in caplog.text
    assert not re.search(r"eyJ[\w-]{10,}\.", caplog.text)


class TestConfiguration:
    def test_no_identity_provider_is_a_valid_unauthenticated_gateway(self) -> None:
        assert Settings().jwt_issuer is None

    @pytest.mark.parametrize("missing", ["jwt_issuer", "jwt_jwks_uri", "public_url"])
    def test_a_half_configured_identity_provider_does_not_start(self, missing: str) -> None:
        partial = {key: value for key, value in AUTH.items() if key != missing}

        with pytest.raises(ValidationError, match="jwt_issuer, jwt_jwks_uri and public_url"):
            Settings.model_validate(partial)

    def test_the_jwks_must_be_fetched_over_https(self) -> None:
        with pytest.raises(ValidationError, match="https"):
            Settings.model_validate({**AUTH, "jwt_jwks_uri": "http://idp.test/jwks.json"})

    def test_plain_http_for_the_jwks_needs_an_explicit_local_only_switch(self) -> None:
        local = {**AUTH, "jwt_jwks_uri": "http://idp.test/jwks.json"}

        settings = Settings.model_validate({**local, "jwt_allow_insecure_jwks": True})

        assert settings.jwt_allow_insecure_jwks
        assert not Settings.model_validate(AUTH).jwt_allow_insecure_jwks

    async def test_the_switch_is_announced_at_start_up(
        self, caplog: pytest.LogCaptureFixture, idp: FakeIdentityProvider
    ) -> None:
        with caplog.at_level("WARNING", logger="mcp_gateway"):
            async with serve(
                idp, jwt_jwks_uri="http://idp.test/jwks.json", jwt_allow_insecure_jwks=True
            ):
                pass

        assert any("insecure" in r.getMessage().lower() for r in caplog.records)
