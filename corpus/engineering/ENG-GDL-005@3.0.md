# Rate Limits and Error Codes

| Document control | |
|---|---|
| Document code | ENG-GDL-005 |
| Version | 3.0 |
| Status | Effective |
| Effective date | 2026-06-15 |
| Review due | 2027-06-15 |
| Department | Engineering |
| Document type | Guideline |
| Owner | Head of Platform Engineering |
| Approver | Chief Technology Officer |
| Classification | Public |
| Regulatory references | draft-ietf-httpapi-ratelimit-headers, RateLimit header fields for HTTP (IETF Internet-Draft; not an RFC); RFC 9457, Problem Details for HTTP APIs, IETF, July 2023; RFC 9110, HTTP Semantics, IETF, June 2022 (Retry-After) |
| Tags | rate-limit, ratelimit-policy, retry-after, backoff, error-codes, problem-details, 429, 503 |

> Kosha Financial and Nilgiri Bank are fictional. The regulations cited are real; nothing here is legal or compliance advice.

## Revision history

| Version | Date | Summary |
|---|---|---|
| 3.0 | 2026-06-15 | RateLimit-Policy and RateLimit structured headers added; X-RateLimit-* deprecated; limit classes restated; error codes abnormal_usage_detected, version_retired and upstream_timeout added; duplicate_payment_suspected and authentication_required documented. |
| 2.1 | 2026-04-27 | Payment creation limit restored to 100 per minute. |
| 2.0 | 2025-04-14 | Daily quotas introduced; error codes aligned with RFC 9457 problem details. |
| 1.0 | 2024-03-18 | First edition. |

## 1 Purpose

This guide lists the request limits that apply to the Kosha Public API, explains the headers that report them, tells clients how to back off, and defines every error code the API returns. Both the limits and the codes are Kosha's own conventions: they are not set by a regulator, although the 60-second rule for payment status checks mirrors the way UPI participants are expected to check status.

## 2 Limits

### 2.1 Limit classes in production

Every operation belongs to one limit class. A class has a **burst** policy (a count per 60 seconds) and, except where shown, a **daily** policy (a count per 86,400 seconds, resetting at 00:00 UTC, which is 05:30 IST). Limits are counted **per OAuth client**, never per IP address, so partners behind one NAT do not affect each other.

| Class | Operations | `burst` per 60 s | `daily` per 86,400 s |
|---|---|---|---|
| `default` | Account, balance, Transaction, payment and V-CIP reads; everything not listed below | 600 | 200,000 |
| `payments_write` | `createPayment`, `validateVpa` | 100 | 20,000 |
| `status_poll` | `getPayment` while the payment is not final | 3 polls per payment, none before 60 seconds after creation | none |
| `kyc_pii` | `getKycStatus` with `reveal_pii=true` | 30 | 5,000 |
| `vcip_start` | `startVcipSession` | 20 | 2,000 |
| `webhooks_manage` | Webhook endpoint operations | 30 | 1,000 |
| `token` | `POST /oauth2/token` | 60 | none |

### 2.2 Sandbox

In the sandbox every class shares one pool: **60 requests per 60 seconds** and **5,000 per day** per client. The `status_poll` rule is the same as in production. See ENG-GDL-006.

### 2.3 How requests are counted

- Every request counts, successful or not, except that an **idempotent replay** (a response with `Idempotency-Replayed: true`, ENG-GDL-004) is not counted. A `429` response is not counted either.
- A class is exhausted when *any* of its policies is exhausted. The `429` names the policies in `violated-policies`.
- Limits can be raised temporarily for an agreed load test in the sandbox on request. Do not load-test production.

## 3 Headers

### 3.1 RateLimit-Policy and RateLimit

Kosha sends two structured-field headers on successful responses and on `429`.

`RateLimit-Policy` lists the policies of the class and does not change between requests:

```http
RateLimit-Policy: "burst";q=100;w=60, "daily";q=20000;w=86400
```

`q` is the quota and `w` the window in seconds. `RateLimit` reports the current state of the most constrained policy: the quota still available and `w`, the effective window in seconds. A positive remaining quota is **not a guarantee** that the next request will be served: other calls from the same client, in parallel, draw on the same quota. Treat the header as a hint for pacing.

Both headers follow an IETF Internet-Draft that is still being revised, so Kosha treats them as a *preview* behaviour under ENG-POL-007; the names and parameters are stable for the life of v1 unless Kosha gives notice.

### 3.2 Retry-After

A `429` and a `503` carry `Retry-After`, either as a number of seconds (`Retry-After: 23`) or as an HTTP-date (`Retry-After: Sat, 13 Jun 2026 04:31:45 GMT`). Clients must accept **both** forms. When Retry-After is present it overrides your own backoff if it is longer.

### 3.3 Legacy headers

Until 15 June 2027 Kosha also sends `X-RateLimit-Limit`, `X-RateLimit-Remaining` and `X-RateLimit-Reset` (seconds until reset, not an epoch time; other vendors differ). They are deprecated; move to the structured headers.

## 4 Backing off

When there is no usable `Retry-After`, retry with **exponential backoff and full jitter**: sleep a random time between 0 and `min(30 s, 0.5 s x 2^attempt)`.

| Attempt | Longest sleep |
|---|---|
| 1 | 1 s |
| 2 | 2 s |
| 3 | 4 s |
| 4 | 8 s |
| 5 | 16 s |
| 6 and later | 30 s |

Give up after 6 attempts and surface the failure. Retry only the codes marked retryable in section 6. For a `POST`, always resend the **same** `Idempotency-Key`. Status polling is not a retry mechanism: use webhooks for outcomes.

## 5 Error format

Errors are RFC 9457 `application/problem+json`. Besides `type`, `title`, `status`, `detail` and `instance`, Kosha always adds `code` (stable, machine-readable) and `request_id` (quote it when you contact Kosha). Field-level validation problems add `errors`, each with a JSON Pointer.

```json
{
  "type": "https://developers.kosha.example/problems/validation-failed",
  "title": "Validation failed",
  "status": 422,
  "detail": "amount_paise must be an integer of at least 100.",
  "instance": "/v1/payments",
  "code": "validation_failed",
  "request_id": "req_<request_id>",
  "errors": [{ "pointer": "/amount_paise", "detail": "must be an integer of at least 100" }]
}
```

A `429` for an exhausted quota uses the registered problem type `https://iana.org/assignments/http-problem-types#quota-exceeded` with the extension member `violated-policies`. The token endpoint is the exception: it returns the RFC 6749 shape (`error`, `error_description`), as ENG-GDL-002 describes.

## 6 Error codes

| HTTP | `code` | Meaning | Retryable |
|---|---|---|---|
| 400 | `invalid_request` | Malformed body, unknown parameter, or a missing or unquoted `Idempotency-Key` | No: fix the request |
| 401 | `invalid_token` | Token missing, expired, malformed, or from another environment; `WWW-Authenticate` is set | After refreshing the token |
| 403 | `insufficient_scope` | The token lacks a scope, for example `kyc:pii` | No |
| 403 | `authentication_required` | A payment from an individual Customer's Account has no valid `authentication_id` | After the Customer authenticates |
| 404 | `not_found` | Unknown ID, or one this client cannot access | No |
| 409 | `idempotency_in_flight` | A request with the same key is still running | Yes, with the same key |
| 409 | `duplicate_payment_suspected` | Same Account, beneficiary and amount within 10 minutes under another key | Only with `allow_duplicate: true` if intended |
| 410 | `version_retired` | The operation or version passed its sunset date | No: migrate |
| 422 | `validation_failed` | Semantic validation failed; see `errors` | No |
| 422 | `idempotency_key_reused` | The key was first used with a different body | No: new key |
| 422 | `insufficient_funds` | Available balance is lower than the amount | After the balance changes |
| 422 | `limit_exceeded` | Above the Kosha, Partner Bank or rail limit for the rail | No |
| 422 | `beneficiary_cooling_period` | The beneficiary was added recently and transfers are capped | After the cooling period ends |
| 422 | `account_not_operable` | The Account is frozen, `closed` or otherwise cannot send money | After the status changes |
| 429 | `quota_exceeded` | A rate or daily quota, or the status-poll rule, is exhausted | Yes, after `Retry-After` |
| 429 | `abnormal_usage_detected` | Traffic looks abusive; this is not a quota | After `Retry-After`, and contact Kosha if it recurs |
| 500 | `internal_error` | Unexpected error | Yes |
| 502 | `upstream_error` | A dependency such as a payment rail failed | Yes |
| 503 | `service_unavailable` | Maintenance, a deployment or an open circuit breaker; `Retry-After` is set | Yes |
| 504 | `upstream_timeout` | A dependency timed out | Yes; for a payment, check its status before assuming failure |

## 7 Worked examples and edge cases

### 7.1 The daily quota is exhausted but the burst is fine

At 21:10 UTC a client has used its 20,000th payment call of the day. The next `createPayment` returns `429 quota_exceeded` with `violated-policies: ["daily"]` and `Retry-After: 10200`, which is the 2 hours 50 minutes to 00:00 UTC. Waiting a few seconds cannot help. Queue the payouts and resume after the reset.

### 7.2 A 429 without Retry-After

A gateway in front of your proxy strips `Retry-After`. Fall back to the backoff table: after the first `429` sleep a random time up to 1 second, after the second up to 2 seconds, and so on, and use the window `w` of the `RateLimit` header as a guide to pacing if it is present.

### 7.3 A 503 during a deployment

A deployment makes `POST /v1/payments` return `503 service_unavailable` with `Retry-After: 5`. Retry after 5 seconds with the same `Idempotency-Key`. If the first attempt reached Kosha before the connection closed, the retry returns the stored result; otherwise it runs normally. Do not create a new key.

### 7.4 One available call and five parallel requests

A `RateLimit` header on the `burst` policy reports one request of quota remaining, and the client sends five calls at once. One is served and four get `429`. A positive remaining quota is not a promise for a burst of calls; spread the load or limit concurrency.

### 7.5 Polling a payment too early

A payment is created at 10:00:00 and the client polls `getPayment` at 10:00:45. The call returns `429 quota_exceeded` with `violated-policies: ["status_poll"]` and `Retry-After: 15`, the seconds left until the 60-second mark. Allow at most three polls and rely on `payment.succeeded` and `payment.failed` webhooks for the result.

### 7.6 Replays are free

A client replays 20 payment requests after a network failure, with the same keys as before. Every response carries `Idempotency-Replayed: true`, and none of them uses the `payments_write` quota.

### 7.7 Abnormal usage

During a credential-stuffing attack a client's token is used from many sources at once. Kosha answers `429 abnormal_usage_detected` instead of `quota_exceeded`, with a `Retry-After`. Backing off will not clear a compromised credential: rotate the secret (ENG-GDL-002 section 9) and tell Kosha.

### 7.8 Your receiver returns 429 to Kosha

A partner's webhook receiver answers Kosha's delivery with `429`. This is not a limit on the partner's API client. Kosha slows deliveries to that endpoint, honours a `Retry-After`, and counts the attempt in the retry schedule of ENG-GDL-003.

## 8 Related documents

- ENG-API-001 names the limit class of each operation.
- ENG-GDL-004 explains idempotent replays and the 409 and 422 cases.
- ENG-GDL-002 explains `invalid_token` and `insufficient_scope`.
- ENG-GDL-006 gives the sandbox differences.
