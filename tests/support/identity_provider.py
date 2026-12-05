"""A stand-in for Cognito: mints access tokens and serves the JWKS that verifies them.

Tests state exactly which token reaches the gateway (who, in which Role, issued by whom,
for which audience, signed by which key) and can see how often the gateway fetched the key
set. Rotation adds a key to the JWKS the way an issuer does, without telling the gateway.
"""

import base64
import hashlib
import hmac
import json
import time
from collections.abc import Iterable
from typing import Any

import httpx2
from fastmcp.server.auth.providers.jwt import RSAKeyPair
from joserfc.jwk import RSAKey

from mcp_gateway.auth.scopes import ROLE_SCOPES, Role, Scope

ISSUER = "https://idp.test/eu-north-1_TESTPOOL"
JWKS_URI = f"{ISSUER}/.well-known/jwks.json"
PUBLIC_URL = "https://gateway.test"
AUDIENCE = f"{PUBLIC_URL}/mcp"


def _segment(value: dict[str, Any]) -> str:
    return base64.urlsafe_b64encode(json.dumps(value).encode()).rstrip(b"=").decode()


class FakeIdentityProvider:
    def __init__(self, kid: str = "key-1") -> None:
        """``kid`` names the signing key: a long-lived gateway caches keys by ``kid``, so a
        session that talks to one must not reuse another session's."""
        self.kid = kid
        self.keys: dict[str, RSAKeyPair] = {kid: RSAKeyPair.generate()}
        self.published: set[str] = {kid}
        self.jwks_fetches = 0
        self.jwks_down = False

    def rotate(self, kid: str, *, publish: bool = True) -> None:
        """Start signing with a new key; publish it so a verifier can find it."""
        self.keys[kid] = RSAKeyPair.generate()
        if publish:
            self.published.add(kid)

    def jwks(self) -> dict[str, Any]:
        return {
            "keys": [
                RSAKey.import_key(self.keys[kid].public_key).as_dict(
                    private=False, kid=kid, use="sig", alg="RS256"
                )
                for kid in sorted(self.published)
            ]
        }

    def client(self) -> httpx2.AsyncClient:
        """The HTTP client the gateway fetches the key set with."""

        def handler(_: httpx2.Request) -> httpx2.Response:
            self.jwks_fetches += 1
            if self.jwks_down:
                return httpx2.Response(503)
            return httpx2.Response(200, json=self.jwks())

        return httpx2.AsyncClient(transport=httpx2.MockTransport(handler))

    def token(
        self,
        role: Role | None = Role.ANALYST,
        *,
        scopes: Iterable[Scope] | None = None,
        sub: str = "staff-0042",
        client_id: str = "console",
        issuer: str = ISSUER,
        audience: str | None = AUDIENCE,
        expires_in_s: int = 3600,
        use: str | None = "access",
        kid: str | None = None,
        extra: dict[str, Any] | None = None,
    ) -> str:
        """An access token for a Staff member in ``role``, with that Role's scopes by default."""
        granted = ROLE_SCOPES[role] if role and scopes is None else scopes or ()
        claims: dict[str, Any] = {"client_id": client_id}
        if role is not None:
            claims["cognito:groups"] = [role.value]
        if use is not None:
            claims["token_use"] = use
        claims.update(extra or {})
        kid = kid or self.kid
        return self.keys[kid].create_token(
            subject=sub,
            issuer=issuer,
            audience=audience,
            scopes=sorted(scope.value for scope in granted),
            expires_in_seconds=expires_in_s,
            additional_claims=claims,
            kid=kid,
        )

    def forged_with_public_key_as_secret(self) -> str:
        """HS256 signed with the published public key as the secret (algorithm confusion)."""
        claims = {
            "sub": "attacker",
            "iss": ISSUER,
            "aud": AUDIENCE,
            "exp": int(time.time()) + 3600,
            "scope": " ".join(scope.value for scope in Scope),
            "token_use": "access",
            "cognito:groups": [Role.COMPLIANCE_OFFICER.value],
        }
        signing_input = (
            f"{_segment({'alg': 'HS256', 'typ': 'JWT', 'kid': self.kid})}.{_segment(claims)}"
        )
        secret = self.keys[self.kid].public_key.encode()
        digest = hmac.new(secret, signing_input.encode(), hashlib.sha256).digest()
        return f"{signing_input}.{base64.urlsafe_b64encode(digest).rstrip(b'=').decode()}"

    def unsigned(self) -> str:
        """A token claiming `alg: none`: no signature at all."""
        claims = {
            "sub": "attacker",
            "iss": ISSUER,
            "aud": AUDIENCE,
            "exp": int(time.time()) + 3600,
            "scope": " ".join(scope.value for scope in Scope),
            "token_use": "access",
            "cognito:groups": [Role.COMPLIANCE_OFFICER.value],
        }
        return f"{_segment({'alg': 'none', 'typ': 'JWT'})}.{_segment(claims)}."
