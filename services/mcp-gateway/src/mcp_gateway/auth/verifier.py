"""Verify the access tokens the identity provider (Cognito) issues (ADR 0004, ADR 0018).

FastMCP's ``JWTVerifier`` checks the signature against a cached JWKS (refetched at most once
per refresh interval on an unknown ``kid``), the algorithm (RS256 only, so ``none`` and
HS256-with-the-public-key tokens fail), ``exp``, ``nbf``, the issuer, and the audience when
one is configured. Cognito also issues ID tokens, which carry the same signature, issuer
and groups, so what separates an access token from an ID token is ``token_use``.
"""

import logging
from typing import override

from fastmcp.server.auth import AccessToken, JWTVerifier

logger = logging.getLogger(__name__)

ACCESS = "access"


class AccessTokenVerifier(JWTVerifier):
    """A ``JWTVerifier`` that accepts only access tokens, never ID tokens."""

    @override
    async def load_access_token(self, token: str) -> AccessToken | None:
        verified = await super().load_access_token(token)
        if verified is None:
            return None
        if (verified.claims or {}).get("token_use") != ACCESS:
            logger.warning(
                "Bearer token rejected for client %s: not an access token", verified.client_id
            )
            return None
        return verified
