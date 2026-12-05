"""Wire HTTP authentication from settings: verify bearer tokens, publish where to get one.

With an identity provider configured, a request without a valid access token is answered
``401`` with a ``WWW-Authenticate`` challenge that points at the RFC 9728 Protected Resource
Metadata, which names the authorization server, so MCP clients can discover how to sign in
(ADR 0004). Without one the gateway starts unauthenticated, and `Authorize` still refuses
every tool call: an unconfigured gateway fails closed, it does not fall open.
"""

import logging

import httpx2
from fastmcp.server.auth import AuthProvider, RemoteAuthProvider
from pydantic import AnyHttpUrl

from mcp_gateway.auth.scopes import Scope
from mcp_gateway.auth.verifier import AccessTokenVerifier
from mcp_gateway.settings import Settings

logger = logging.getLogger(__name__)


def build_auth(
    settings: Settings, jwks_client: httpx2.AsyncClient | None = None
) -> AuthProvider | None:
    """The auth provider ``settings`` describe; ``None`` when no identity provider is set.

    ``jwks_client`` replaces the HTTP client the key set is fetched with, for tests.
    """
    if settings.jwt_issuer is None or settings.jwt_jwks_uri is None or settings.public_url is None:
        return None
    if settings.jwt_allow_insecure_jwks:
        logger.warning(
            "JWT_ALLOW_INSECURE_JWKS is set: signing keys are fetched over plain http. "
            "This is for the local end-to-end stack only."
        )
    verifier = AccessTokenVerifier(
        jwks_uri=settings.jwt_jwks_uri,
        issuer=settings.jwt_issuer,
        audience=settings.jwt_audience,
        algorithm="RS256",
        jwks_refresh_interval=settings.jwks_refresh_interval_s,
        http_client=jwks_client,
    )
    return RemoteAuthProvider(
        token_verifier=verifier,
        authorization_servers=[AnyHttpUrl(settings.jwt_issuer)],
        base_url=settings.public_url,
        scopes_supported=[scope.value for scope in Scope],
        resource_name="LedgerLens",
    )
