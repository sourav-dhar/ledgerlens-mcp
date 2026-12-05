# Webhooks Guide

| Document control | |
|---|---|
| Document code | ENG-GDL-003 |
| Version | 1.0 |
| Status | Superseded |
| Effective date | 2025-06-02 |
| Review due | 2026-06-02 |
| Department | Engineering |
| Document type | Guideline |
| Owner | Head of Platform Engineering |
| Approver | Chief Technology Officer |
| Classification | Public |
| Regulatory references | Standard Webhooks specification v1.0.0 (standard-webhooks.org); Reserve Bank of India, Storage of Payment System Data (RBI/2017-18/153, 6 April 2018): payment-system data is stored only in India |
| Tags | webhooks, signature, ed25519, v1a, retries, deduplication, timestamp-tolerance |

> Kosha Financial and Nilgiri Bank are fictional. The regulations cited are real; nothing here is legal or compliance advice.

## Revision history

| Version | Date | Summary |
|---|---|---|
| 1.0 | 2025-06-02 | First edition: webhooks general availability with v1a signatures. |

## 1 Purpose

This guide explains how Kosha delivers webhook events to a partner's HTTPS endpoint, how a receiver verifies that a delivery is genuine and fresh, and how retries and duplicates behave. It follows the Standard Webhooks specification, so libraries written for that specification work with Kosha. Endpoints are registered with `POST /v1/webhooks/endpoints` (ENG-API-001, `registerWebhookEndpoint`).

## 2 Delivery model

Kosha sends each event as an HTTP `POST` with a JSON body of three members: `type` (dot-delimited, for example `payment.succeeded`), `timestamp` (the time of the *event* in RFC 3339 UTC, not of the delivery attempt) and `data`.

| Event type | Sent when |
|---|---|
| `payment.succeeded` | A payment reaches `success` |
| `payment.failed` | A payment reaches `failed`, `declined`, `timed_out` or `returned` |
| `kyc.status_changed` | A Customer's KYC profile changes status |

Events can arrive out of order, and an event can arrive more than once. Receivers must therefore read the current state from the API when order matters, and must deduplicate (section 7). Filtering by event type is done by Kosha: an endpoint receives only the types it subscribed to. Credit delays and reversals are not events in this edition; read them by polling `GET /v1/payments/{transaction_id}` as ENG-GDL-005 allows, or list payments with `status=credit_delayed`.

## 3 Headers

| Header | Content |
|---|---|
| `webhook-id` | Unique per event, for example `evt_01KKJNJ1XPQ820GX6C0VVYRYSC`. **Identical on every retry of the same event** |
| `webhook-timestamp` | Integer Unix seconds of *this delivery attempt* (it changes on every retry) |
| `webhook-signature` | One or more space-delimited signatures, each written `version,base64`, for example `v1a,<base64_signature>` |

## 4 Signing

### 4.1 Signed content

Kosha signs with asymmetric keys. It does not offer the shared-secret HMAC scheme, so a receiver holds only a public key and cannot forge a delivery.

| Scheme | Signed content | Status |
|---|---|---|
| `v1a` | `webhook-id.webhook-timestamp.raw_body`, signed with ed25519 | Current |

The parts are joined with a full stop. Because a full stop is the delimiter, Kosha never puts a `.` in an event ID.

### 4.2 Keys

Each endpoint has its own key pair, per environment. Kosha keeps the private key (`whsk_`). The public key (`whpk_` followed by the base64 of the raw 32-byte key) is returned when you register the endpoint and by `GET /v1/webhooks/endpoints`. Sandbox and production endpoints have different key pairs, so a sandbox delivery never verifies in production.

When Kosha rotates a key it signs every delivery with both the old and the new key for 14 days, so the header carries two signatures of the same version. A receiver accepts a delivery if **any** signature verifies.

### 4.3 Verification steps

1. Read the **raw request body bytes** before any JSON parsing.
2. Check that `webhook-timestamp` is within 5 minutes of your clock (section 5).
3. Build the signed content.
4. For each signature in `webhook-signature`, verify it with the public key.
5. If none verifies, return `400` and do not process the event.
6. Check `webhook-id` against your deduplication store (section 7), then process, then return `2xx`.

### 4.4 Example

```python
import base64
import time

from cryptography.exceptions import InvalidSignature
from cryptography.hazmat.primitives.asymmetric.ed25519 import Ed25519PublicKey

TOLERANCE_SECONDS = 300


def verify_delivery(public_key: str, headers: dict[str, str], raw_body: bytes) -> None:
    msg_id = headers["webhook-id"]
    timestamp = headers["webhook-timestamp"]
    if abs(time.time() - int(timestamp)) > TOLERANCE_SECONDS:
        raise ValueError("timestamp outside the 5-minute tolerance")
    content = f"{msg_id}.{timestamp}.".encode() + raw_body
    key = Ed25519PublicKey.from_public_bytes(base64.b64decode(public_key.removeprefix("whpk_")))
    for entry in headers["webhook-signature"].split(" "):
        version, _, signature = entry.partition(",")
        if version != "v1a":
            continue
        try:
            key.verify(base64.b64decode(signature), content)
            return
        except InvalidSignature:
            continue
    raise ValueError("no valid v1a signature")
```

## 5 Timestamp tolerance and replay protection

A delivery is accepted only if `webhook-timestamp` is within **5 minutes** of the receiver's clock, in either direction. The tolerance is Kosha's recommendation; the specification names no number. A captured request replayed an hour later carries a valid signature but a stale timestamp, and is rejected. Keep clocks synchronised with NTP.

## 6 Responses, timeouts and retries

### 6.1 How Kosha reads your response

Kosha waits **15 seconds** for a response. The response body is ignored.

| Your response | What Kosha does |
|---|---|
| Any `2xx` | Success |
| `3xx` | Failure. Kosha does **not** follow redirects; update the registered URL |
| `410 Gone` | Disables the endpoint at once and stops retries |
| `429`, `502`, `504` | Failure, and Kosha slows deliveries to that endpoint; a `Retry-After` is honoured |
| Any other `4xx` or `5xx`, or a timeout | Failure, retried on the schedule |

### 6.2 Retry schedule

Delays are measured from the start of the previous attempt; an attempt never starts while the previous one is still running. Kosha adds jitter of up to 5 percent to every delay of 5 minutes or more, and never shortens a delay.

| Attempt | Delay | Nominal time since first attempt |
|---|---|---|
| 1 | immediate | 00:00:00 |
| 2 | 5 seconds | 00:00:05 |
| 3 | 5 minutes | 00:05:05 |
| 4 | 30 minutes | 00:35:05 |
| 5 | 2 hours | 02:35:05 |
| 6 | 5 hours | 07:35:05 |
| 7 | 10 hours | 17:35:05 |
| 8 | 14 hours | 31:35:05 |
| 9 | 20 hours | 51:35:05 |
| 10 | 24 hours | 75:35:05 |

The last attempt is therefore about **75 hours 35 minutes** after the first. After attempt 10 the event is marked `failed` in the delivery log, where it can be retried by hand from the developer console.

## 7 Deduplication

`webhook-id` is the idempotency key for the receiver. Store each processed ID and skip an event whose ID you have already seen, returning `2xx` so Kosha stops retrying. **Keep IDs for at least 72 hours.** A receiver that processes an event but returns a non-2xx, or answers after the 15-second timeout, will see the same `webhook-id` again.

## 8 Endpoint requirements

- HTTPS only, TLS 1.2 or higher, port 443, no credentials in the URL, no redirects.
- The host must resolve to a public address; `localhost`, private and link-local addresses are refused at registration, as a defence against server-side request forgery.
- An endpoint that receives payment events must be operated from India, in line with the RBI rule that payment-system data is stored only in India.
- Kosha disables an endpoint after 5 consecutive events exhaust the full schedule, or at once on a `410`. It emails the registered technical contact when the third such event fails, and shows `status: disabled` in the console and in `GET /v1/webhooks/endpoints`.

## 9 Worked examples and edge cases

### 9.1 A duplicate after the receiver already processed the event

At 09:00:00 UTC a receiver processes `payment.succeeded` (`webhook-id` `evt_01KKJNJ1XPQ820GX6C0VVYRYSC`) but its database commit finishes after 16 seconds, so Kosha has already timed out at 15 seconds. Attempt 2 starts at 09:00:15 with the same `webhook-id` and a new `webhook-timestamp`. A receiver that stored the ID returns `200` immediately and no second credit is posted.

### 9.2 A dedupe cache that is too short

A receiver processes an event at attempt 1 (hour 0) but returns `500` because of a later logging error, and keeps IDs for 24 hours. Attempt 7 arrives at 17 h 35 min and is caught by the cache. Attempt 9 arrives at 51 h 35 min, after the cache entry expired, and the event is processed a second time. Keep IDs for the full guidance period of section 7.

### 9.3 A receiver whose clock is 6 minutes off

A receiver's clock runs 6 minutes slow, so every `webhook-timestamp` looks 6 minutes in the future and is outside the 5-minute tolerance. The receiver rejects each delivery, Kosha records failures, and after 10 attempts the event is `failed`. A clock 6 minutes fast fails the same way. Fix the clock with NTP; do not widen the tolerance, which weakens replay protection.

### 9.4 JSON parsed and re-serialised before verifying

A framework parses the body, and the receiver verifies the signature over `json.dumps(body)`. Key order and spacing differ from the bytes Kosha signed, and every signature fails. Verify over the raw bytes.

### 9.5 A redirect

The partner moves its endpoint and the old URL answers `301`. Kosha counts the `301` as a failure and does not follow it. Register the new URL and delete the old endpoint.

### 9.6 A decommissioned system answers 410

A partner shuts down a service and its URL returns `410 Gone`. Kosha disables the endpoint at once, stops retrying and emails the technical contact. Events raised later for that endpoint are not delivered, so re-register an endpoint before turning the new service on.

## 10 Related documents

- ENG-API-001 describes registration, listing and deletion of endpoints.
- ENG-GDL-005 explains how Kosha slows deliveries after `429`, `502` and `504` and how clients back off.
- ENG-GDL-006 lists the differences in the sandbox.
