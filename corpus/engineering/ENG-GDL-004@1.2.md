# Idempotency Guide

| Document control | |
|---|---|
| Document code | ENG-GDL-004 |
| Version | 1.2 |
| Status | Effective |
| Effective date | 2026-03-02 |
| Review due | 2027-03-02 |
| Department | Engineering |
| Document type | Guideline |
| Owner | Head of Platform Engineering |
| Approver | Chief Technology Officer |
| Classification | Public |
| Regulatory references | draft-ietf-httpapi-idempotency-key-header, The Idempotency-Key HTTP Header Field (IETF Internet-Draft, intended Standards Track; not an RFC); RFC 9457, Problem Details for HTTP APIs, IETF, July 2023; RFC 9562, Universally Unique IDentifiers (UUIDs), IETF, May 2024 |
| Tags | idempotency, idempotency-key, retries, payments, duplicate-payment, 409, 422 |

## Revision history

| Version | Date | Summary |
|---|---|---|
| 1.2 | 2026-03-02 | The Idempotency-Key value must be a quoted string; unquoted keys now return 400. Stored-response and expiry rules restated. |
| 1.1 | 2025-05-19 | Added the V-CIP session operation and the Idempotency-Replayed header. |
| 1.0 | 2024-11-04 | First edition: payments only. |

> Kosha Financial and Nilgiri Bank are fictional. The regulations cited are real; nothing here is legal or compliance advice.

## 1 Purpose and status of the standard

A network can drop a response after the server has already acted. Without protection a partner that retries a `POST /v1/payments` could pay twice. The `Idempotency-Key` header lets a client repeat a request safely: Kosha performs the action once and returns the same result for every repeat.

The header is defined in an IETF Internet-Draft (`draft-ietf-httpapi-idempotency-key-header`) that is still in progress and **is not yet an RFC**. Its syntax and error guidance have moved between revisions, so Kosha treats this behaviour as a *preview* feature under ENG-POL-007 and gives notice of any change. Where the draft leaves a choice open, this guide states Kosha's own rule.

## 2 The header

### 2.1 Syntax

The value is a structured-field **String**, so it is written inside double quotes:

```http
POST /v1/payments HTTP/1.1
Host: api.kosha.example
Authorization: Bearer <access_token>
Content-Type: application/json
Idempotency-Key: "00000000-0000-4000-8000-000000000417"
```

Use a random UUID (RFC 9562) generated once for each *intent* to pay, and store it with your own record of that intent before the first attempt. A key is 1 to 128 printable ASCII characters (without a double quote) inside the quotes. Predictable keys such as `"batch-12:0007"` are allowed, but anyone who can guess a key could try to replay your request, so prefer UUIDs. An unquoted value such as `abc123` is not a valid structured field and returns `400 invalid_request`; before 2 March 2026 Kosha tolerated unquoted keys.

### 2.2 Scope and retention

- A key is scoped to **your client (the OAuth `client_id`) and to the operation**. The same key sent to `POST /v1/payments` and to `POST /v1/kyc/vcip-sessions` is two unrelated keys, and another client's identical key does not collide with yours.
- A key is kept for **24 hours from the first request that used it**, to the second. The same key sent after that is a new key.
- Environments are separate: a sandbox key means nothing in production.

## 3 Which operations need it

| Operation | Method and path | Key |
|---|---|---|
| `createPayment` | `POST /v1/payments` | Required |
| `startVcipSession` | `POST /v1/kyc/vcip-sessions` | Required |
| `validateVpa`, `registerWebhookEndpoint`, `sendWebhookTestEvent` | other `POST` | Ignored if sent |
| All `GET` and `DELETE` | | Not used |

## 4 What Kosha does

| Situation | Response |
|---|---|
| First request with this key | Processed normally; `201` is stored with the key |
| Same key, **same body**, after the first finished | The stored response again, with the original status and body and the header `Idempotency-Replayed: true` |
| Same key, **different body** | `422` with code `idempotency_key_reused`; the original result is not returned |
| Same key while the first request is **still running** | `409` with code `idempotency_in_flight` and a `Retry-After` of 1 second; retry with the same key |
| No key on a required operation | `400` with code `invalid_request` |
| Key not a quoted string, or longer than 128 characters | `400` with code `invalid_request` |
| **Different** key, identical body | A new request. The keys differ, so Kosha treats them as two intents (section 7) |

All errors are RFC 9457 problem details (ENG-GDL-005). Only `409` needs no correction before retrying; every other error needs you to fix the request first.

### 4.1 Request fingerprint

Kosha stores a SHA-256 fingerprint of the method, the path and the **entire JSON body** with the key. Any change to any field, including `remarks` or `partner_reference`, changes the fingerprint and returns `422`. Headers, including `Authorization`, are not part of the fingerprint. A genuinely different request needs a new key.

### 4.2 What is stored

Kosha writes the business change and the stored response in one database transaction, so either both exist or neither does.

- A stored response exists only for a request that was accepted and created something: a `201`.
- Responses that never changed any state are **not stored**, and the key is released: `400`, `401`, `403`, `404`, `422` (including `validation_failed` and `insufficient_funds`), `429`, and `5xx` produced before the commit. You may correct the request and send it again with the **same key**.
- A replay returns the response *as first returned*. It is a snapshot: if the first response said `status: processing`, the replay still says `processing` even if the payment has since succeeded. Call `getPayment` (ENG-API-001) for the current status.
- Replays do not count against your rate limit (ENG-GDL-005).

## 5 Client pattern

```python
import time
import uuid

import httpx

BASE = "https://api.kosha.example/v1"


def _retryable(response: httpx.Response) -> bool:
    if response.status_code in (429, 500, 502, 503, 504):
        return True
    # 409 idempotency_in_flight is retryable; 409 duplicate_payment_suspected is not
    return response.status_code == 409 and response.json().get("code") == "idempotency_in_flight"


def create_payment(client: httpx.Client, body: dict, key: str | None = None) -> httpx.Response:
    key = key or str(uuid.uuid4())  # persist this with your payout record before the first attempt
    headers = {"Idempotency-Key": f'"{key}"'}
    for attempt in range(1, 7):
        try:
            response = client.post(f"{BASE}/payments", json=body, headers=headers, timeout=20)
        except httpx.TransportError:
            response = None
        if response is not None and not _retryable(response):
            return response  # includes 201 and its replays
        delay = (
            float(response.headers.get("Retry-After", 2**attempt))
            if response is not None
            else 2**attempt
        )
        time.sleep(delay)
    raise RuntimeError(f"payment outcome unknown for key {key}; check getPayment or listPayments")
```

The same key is reused on every attempt. After the final attempt, do not generate a new key blindly: list payments with your `partner_reference` to learn whether the first one went through.

## 6 Worked examples and edge cases

### 6.1 A retry after a network timeout

At 10:00:00 UTC a partner posts a payment for 125000 paise with key `"00000000-0000-4000-8000-000000000417"`. Kosha creates `txn_01KJYS97RBZNB5ZHQ4P2KQHZGJ`, but a load balancer drops the response and the client times out at 10:00:10. The client retries at 10:00:12 with the same key and the same body. Kosha returns `201` with the same `txn_` ID and `Idempotency-Replayed: true`. The source Account is debited once.

### 6.2 A retry while the first request is still running

Two workers send the same key 50 milliseconds apart. The second gets `409 idempotency_in_flight` with `Retry-After: 1`. It waits one second and sends the same request with the same key, and receives the stored `201` once the first finishes.

### 6.3 A key reused next week

A payout was created on 1 December 2025 at 10:00:00 UTC with key K. A scheduler re-sends the same request with key K on 8 December. The key expired on 2 December at 10:00:00, so Kosha sees a new request and creates a second payment. The 10-minute duplicate check (section 7) does not help, because the first payment is a week old. Persist keys per payout and never reuse them across days.

### 6.4 Same key, different body

A client sends key K with `amount_paise` 125000, then re-sends key K with 125100 after a typo fix. Kosha returns `422 idempotency_key_reused`. Changing only `remarks` from `"December reimbursement"` to `"Dec reimbursement"` also returns `422`, because the whole body is fingerprinted. Use a new key for a different request.

### 6.5 A validation failure releases the key

A client sends key K with `amount_paise` 50, below the 100-paise minimum, and gets `422 validation_failed`. The key is not stored. The client corrects the amount to 100 and sends key K again; Kosha accepts it as a first request.

### 6.6 The expiry boundary

A key is first used at 2025-12-05T09:00:00Z. A replay at 2025-12-06T08:59:59Z returns the stored response. A request at 2025-12-06T09:00:00Z is a new request.

### 6.7 A snapshot that is out of date

The first response to a UPI payment says `processing`. The payment succeeds 3 seconds later. A replay at 30 seconds still shows `processing` with `Idempotency-Replayed: true`. This is correct: poll `getPayment` (no earlier than 60 seconds after creation) or wait for `payment.succeeded`.

## 7 The duplicate-payment check

Different keys are different intents, even with identical bodies. Because a client bug can mint a fresh key for every retry, Kosha adds a business check: a second payment with the same source Account, the same beneficiary and the same amount within **10 minutes** of a non-failed earlier payment returns `409 duplicate_payment_suspected`, unless the request sets `allow_duplicate` to `true`. This is a safety net and not a substitute for stable keys: it does not see a repeat after 10 minutes, and it does not catch a repeat to a different beneficiary.

## 8 Related documents

- ENG-API-001 shows the header on `createPayment` and `startVcipSession`.
- ENG-GDL-002 explains that a valid token with `payments:write` does not waive the header.
- ENG-GDL-005 lists the error codes `invalid_request`, `idempotency_in_flight`, `idempotency_key_reused` and `duplicate_payment_suspected`.
- ENG-GDL-006 shows magic values that force a duplicate in the sandbox.
