# Access tokens are verified with FastMCP's JWT verifier plus a `token_use` check; the audience is enforced when the issuer provides one

[ADR 0004](0004-jwt-validated-in-app-not-api-gateway.md) put token validation in the gateway so a missing or bad token gets the `401` and `WWW-Authenticate` challenge that MCP clients need for discovery. The gateway configures FastMCP's `JWTVerifier` and wraps it as `AccessTokenVerifier`; it does not hand-roll JWT code. The verifier fetches the issuer's JWKS over HTTPS, caches it, and checks the signature, the algorithm (RS256 only, so `alg: none` and HS256-signed-with-the-public-key tokens fail), `exp`, `nbf`, `iss` and, when `JWT_AUDIENCE` is set, `aud`. At most one key-set fetch happens per `JWKS_REFRESH_INTERVAL_S` however many unknown `kid` values arrive, so a flood of forged key IDs cannot turn the gateway into a client that hammers the issuer. The wrapper adds the one check the library cannot know: `token_use` must be `access`, because Cognito signs ID tokens with the same keys, issuer and groups, and an ID token must never act as a bearer credential. `RemoteAuthProvider` wraps the verifier to publish RFC 9728 Protected Resource Metadata (`/.well-known/oauth-protected-resource/mcp`) naming the issuer as the authorization server and listing the scopes. Identity is configured as a set (`JWT_ISSUER`, `JWT_JWKS_URI`, `PUBLIC_URL`): all three or none, and the JWKS must be HTTPS. With none set the gateway still starts, and `Authorize` refuses every tool call as `unauthenticated`, so an unconfigured gateway fails closed.

Cognito access tokens carry `client_id` and no `aud` unless resource binding is enabled on the user pool, so `JWT_AUDIENCE` is optional. Set it once resource binding gives access tokens the gateway's resource identifier (RFC 8707); until then the issuer, the app client's scopes and the Role cap are what bind a token to this gateway.

## Considered Options

- **Hand-rolled verification with PyJWT or joserfc**: more control, but caching, key rotation, refresh throttling and algorithm pinning are exactly where homemade code goes wrong, and the handoff's own guidance was to configure and test the library's.
- **API Gateway's JWT authorizer**: rejected in ADR 0004; its bare `401` breaks discovery.
- **Require `aud` always**: matches the security LLD's audience check, but today's Cognito access tokens have none, so every real token would be refused.
- **Check `client_id` against an allow-list instead of `aud`**: binds tokens to known apps, but duplicates what the Role table already caps and adds a second list to keep in step; revisit if resource binding is unavailable.
- **Answer `503` when the JWKS cannot be fetched**: more honest for an issuer outage, but FastMCP's bearer backend has no path for "verification unavailable" (an exception there is a `500`), so it would need custom middleware.

## Consequences

- A request without a valid access token is answered `401` with `WWW-Authenticate: Bearer resource_metadata="…"` before any tool or rate limit runs; probes stay open.
- An unreachable issuer reads as `401 invalid_token`, which can make a client discard good tokens. The window is narrow, because the JWKS is cached for an hour and only a cold start or an unknown `kid` needs a fetch; a distinct `503` is deferred.
- `tests/test_authentication.py` mints tokens with `FakeIdentityProvider` (`tests/support`) and runs them over the deployed transport: expired, wrong audience, wrong issuer, ID token, `alg: none`, HS256 confusion, unknown and unpublished `kid`, refetch counts, and scopes capped by Role. The CI image smoke test checks the challenge and the metadata on the built image.
