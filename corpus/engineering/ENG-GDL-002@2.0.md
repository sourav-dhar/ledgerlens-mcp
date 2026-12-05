# Authentication Guide (OAuth 2.1)

| Document control | |
|---|---|
| Document code | ENG-GDL-002 |
| Version | 2.0 |
| Status | Effective |
| Effective date | 2026-03-02 |
| Review due | 2027-03-02 |
| Department | Engineering |
| Document type | Guideline |
| Owner | Head of Platform Engineering |
| Approver | Chief Information Security Officer |
| Classification | Public |
| Regulatory references | RFC 9700 (BCP 240), Best Current Practice for OAuth 2.0 Security, IETF, January 2025; RFC 6749, The OAuth 2.0 Authorization Framework; RFC 6750, Bearer Token Usage; RFC 7636, Proof Key for Code Exchange by OAuth Public Clients (PKCE), September 2015; RFC 9068, JWT Profile for OAuth 2.0 Access Tokens; draft-ietf-oauth-v2-1, The OAuth 2.1 Authorization Framework (IETF Internet-Draft; not an RFC); Reserve Bank of India, Authentication mechanisms for digital payment transactions Directions, 2025 (RBI/2025-26/79, 25 September 2025), in force from 1 April 2026 |
| Tags | oauth, authentication, pkce, client-credentials, refresh-token, scopes, mtls, token-lifetime |

> Kosha Financial and Nilgiri Bank are fictional. The regulations cited are real; nothing here is legal or compliance advice.

## Revision history

| Version | Date | Summary |
|---|---|---|
| 2.0 | 2026-03-02 | Re-based on RFC 9700 and the OAuth 2.1 Internet-Draft; access token lifetime cut from 15 to 10 minutes; tokens for payments:write and kyc:pii bound to the client's mutual TLS certificate; PKCE plain removed. |
| 1.1 | 2025-07-31 | Removed the password grant; implicit grant no longer offered. |
| 1.0 | 2024-03-18 | First edition for the Public API. |

## 1 Purpose and status of the standard

This guide tells partner developers how to obtain, use, refresh and protect access tokens for the Kosha Public API (ENG-API-001). It applies to production (`https://auth.kosha.example`) and to the sandbox (`https://auth.sandbox.kosha.example`), which behave the same way except for the limits in ENG-GDL-006.

Kosha's design follows the OAuth 2.1 Internet-Draft (`draft-ietf-oauth-v2-1`) and the security baseline in RFC 9700 (BCP 240, January 2025). OAuth 2.1 is **still a draft and not an RFC**, so Kosha does not claim "OAuth 2.1 compliance" as a certified property: it says its authorization server is *aligned with the draft* and *conforms to RFC 9700*. Where the draft and an RFC differ, the stricter rule applies.

## 2 Which grant to use

| Caller | Grant | Client type | Tokens issued |
|---|---|---|---|
| Partner back-end acting on its own tenant | Client credentials | Confidential | Access token only |
| Partner mobile or web app acting for a Customer | Authorization code with PKCE (S256) | Public or confidential | Access token and rotating refresh token |
| Any caller | Implicit, resource owner password credentials | Not offered | None |

The implicit grant (`response_type=token`) and the password grant are not in the OAuth 2.1 draft, and RFC 9700 says clients must not use the password grant. Kosha withdrew the password grant on 31 July 2025 (ENG-GDL-009).

## 3 Client credentials for partners

### 3.1 Token request

```http
POST /oauth2/token HTTP/1.1
Host: auth.kosha.example
Content-Type: application/x-www-form-urlencoded
Authorization: Basic <base64(client_id:client_secret)>

grant_type=client_credentials&scope=accounts%3Aread%20payments%3Aread
```

```json
{
  "access_token": "<access_token>",
  "token_type": "Bearer",
  "expires_in": 600,
  "scope": "accounts:read payments:read"
}
```

The same credentials may instead be sent in the form body as `client_id` and `client_secret`; Kosha accepts both forms, as the OAuth 2.1 draft requires of an authorization server. No refresh token is issued: request a new access token when `expires_in` runs out. A request for a scope the client was not registered for fails with `invalid_scope`.

### 3.2 Client authentication methods

| Method | Use | Notes |
|---|---|---|
| `client_secret_basic` or `client_secret_post` | Default | The secret is shown once, rotated every 90 days |
| `private_key_jwt` | Recommended for payments | Assertion signed with a registered key; `iss` and `sub` are the client ID, `aud` the token endpoint URL, lifetime at most 5 minutes, unique `jti` |
| `tls_client_auth` (mutual TLS) | Required for `payments:write` and `kyc:pii` | Client certificate registered on the client; validity at most 398 days |

### 3.3 Sender-constrained tokens

An access token carrying `payments:write` or `kyc:pii` is bound to the caller's mutual TLS certificate, so a client authenticated with `tls_client_auth` is the only one that can obtain and use it. A stolen bound token is useless without the matching private key. Tokens for read-only scopes are plain bearer tokens and are sent only in the `Authorization: Bearer` header, never in the URL query string.

## 4 Authorization code with PKCE

### 4.1 Authorization request

Apps send the Customer to the authorization endpoint with a PKCE challenge. `S256` is the only method; `plain` was removed.

```python
import base64
import hashlib
import secrets

code_verifier = secrets.token_urlsafe(64)  # 86 characters; the permitted range is 43 to 128
code_challenge = (
    base64.urlsafe_b64encode(hashlib.sha256(code_verifier.encode("ascii")).digest())
    .rstrip(b"=")
    .decode("ascii")
)
```

```http
GET /oauth2/authorize?response_type=code&client_id=<client_id>
    &redirect_uri=https%3A%2F%2Fapp.partner.example%2Fcallback
    &scope=accounts%3Aread&state=<state>
    &code_challenge=<code_challenge>&code_challenge_method=S256 HTTP/1.1
Host: auth.kosha.example
```

The authorization code lives **60 seconds** and can be used once. Kosha's limit is far shorter than the 10 minutes that RFC 6749 recommends as a maximum, because the exchange is automatic.

### 4.2 Token request

```http
POST /oauth2/token HTTP/1.1
Host: auth.kosha.example
Content-Type: application/x-www-form-urlencoded

grant_type=authorization_code&code=<authorization_code>
&client_id=<client_id>&code_verifier=<code_verifier>
```

The token request does not carry `redirect_uri`; OAuth 2.1 dropped it because PKCE binds the exchange. Public clients send no secret.

### 4.3 Redirect URIs

Redirect URIs are compared by **exact string match** at registration and on every request. Wildcards, fragments and `http` URLs are refused, and a client may register at most 10. The single exception follows RFC 9700: a native app may use a loopback address (`http://127.0.0.1:<port>/callback`) whose port may vary.

## 5 Behaviours that are refused

| Request | Response |
|---|---|
| `grant_type=password` | `400` `{"error":"unsupported_grant_type"}` |
| `response_type=token` (implicit) | Redirect with `error=unsupported_response_type` |
| `code_challenge_method=plain` or no challenge | `invalid_request` |
| Redirect URI not an exact match | The Customer is shown an error and is not redirected |
| `access_token` in the query string | `400 invalid_request` (RFC 9700 forbids it; the OAuth 2.1 draft omits it) |
| Authorization code used twice | `invalid_grant`, and tokens issued from the first use are revoked |

Token-endpoint errors use the RFC 6749 JSON shape (`error`, `error_description`). Errors from the API itself are RFC 9457 problem details (ENG-GDL-005).

## 6 Token lifetimes

| Token | Lifetime | Binding |
|---|---|---|
| Authorization code | 60 seconds, single use | PKCE challenge |
| Access token (JWT, `typ: at+jwt`, RFC 9068) | 600 seconds (10 minutes) | Mutual TLS certificate for `payments:write` and `kyc:pii` |
| Refresh token | Rotating; 30 days **absolute** from the first issue | One-time use |
| Client secret | Rotated every 90 days | Not applicable |
| `private_key_jwt` assertion | At most 5 minutes | Single use (`jti`) |
| Kosha JWKS (`https://auth.kosha.example/.well-known/jwks.json`) | Cache for at most 24 hours | `kid` |

Kosha's gateway accepts up to **60 seconds** of clock leeway on `exp`, `nbf` and `iat`. These lifetimes are Kosha's own choices; the standards say only that access tokens should be short-lived.

## 7 Refresh token rotation

Every refresh returns a new access token **and a new refresh token**, and the old refresh token stops working at once. The 30-day clock does not restart: the chain dies 30 days after the first refresh token was issued, and the Customer must sign in again. If an already-used refresh token is presented, Kosha treats it as theft: the whole token family is revoked and the next call returns `invalid_grant`.

## 8 Scopes

| Scope | Grants | Sender-constrained |
|---|---|---|
| `accounts:read` | Accounts, balances, Transactions | No |
| `payments:read` | Read payments, validate a VPA | No |
| `payments:write` | Initiate payments | Yes |
| `kyc:read` | KYC status, V-CIP sessions | No |
| `kyc:write` | Start V-CIP sessions | No |
| `kyc:pii` | Full PAN on request; separately approved and audited | Yes |
| `webhooks:manage` | Register, list, delete and test webhook endpoints | No |

Request the smallest set you need. With the authorization code grant, a token can never exceed what the Customer consented to. Customer-facing payment authentication is a separate step from OAuth: the RBI authentication Directions, in force from 1 April 2026, need two distinct factors with one created dynamically, so a payment for an individual Customer carries an `authentication_id` as ENG-API-001 describes under `createPayment`.

## 9 Secret and key rotation

1. In the developer console, create a second secret or key. Both work for up to 7 days.
2. Deploy the new secret and confirm that token requests succeed.
3. Revoke the old one. An old secret still in use after the overlap fails with `invalid_client`.

Kosha publishes a new signing key in the JWKS 7 days before it signs with it, and keeps the old key for the lifetime of the longest token it signed.

## 10 Worked examples and edge cases

### 10.1 A partner still uses the password grant

A partner's nightly job still posts `grant_type=password` on 4 December 2025. The call returns `400 {"error":"unsupported_grant_type"}`, because Kosha removed the grant on 31 July 2025. The fix is a client credentials request for a server job (section 3) or the authorization code grant with PKCE if a Customer must sign in (section 4). There is no extension.

### 10.2 A leaked refresh token

A refresh token `RT1` is issued at 10:00 IST on 5 December 2025. The app refreshes at 10:30 and receives `RT2`. At 11:00 an attacker who copied `RT1` presents it. Because `RT1` was already used, Kosha revokes the family, returns `invalid_grant`, and the app's own next refresh with `RT2` also fails. The Customer signs in again and the app gets a new family. The reverse order has the same result: if the attacker uses `RT1` first, the app's later use of `RT1` is the reuse. The partner should tell Kosha through the security contact in the developer console, and review where tokens are stored.

### 10.3 A client whose clock is 3 minutes fast

A back-end signs a `private_key_jwt` assertion with `iat` three minutes in the future. Kosha accepts only 60 seconds of leeway, so the token request fails with `invalid_client`. Synchronise the server clock with NTP; do not back-date `iat` to compensate. For access tokens, track expiry with `expires_in` and not with the local clock.

### 10.4 The same authorization code twice

An app retries the token request after a timeout and sends the code a second time at 10:00:40, 20 seconds after the first use succeeded. The second call returns `invalid_grant`, and the access token from the first call is revoked too. The app must restart the authorization flow with a new `state` and a new `code_verifier`.

### 10.5 A token is valid but the request still fails

A `payments:write` token calls `POST /v1/payments` without an `Idempotency-Key`. Authentication succeeds and the call returns `400 invalid_request`; scopes do not waive the header (ENG-GDL-004).

### 10.6 A sandbox token in production

A token issued by `auth.sandbox.kosha.example` is sent to `api.kosha.example`. Tokens carry the environment in `iss` and `aud`, so the call returns `401 invalid_token`. Production and sandbox clients, secrets and keys are separate.

## 11 Related documents

- ENG-API-001 lists the scope each operation needs.
- ENG-GDL-004 explains the `Idempotency-Key` header.
- ENG-GDL-005 lists the error codes, including `invalid_token` and `insufficient_scope`.
- ENG-POL-007 explains how Kosha deprecates grants and endpoints.
