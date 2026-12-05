# API Versioning and Deprecation Policy

| Document control | |
|---|---|
| Document code | ENG-POL-007 |
| Version | 1.1 |
| Status | Effective |
| Effective date | 2025-09-08 |
| Review due | 2026-09-08 |
| Department | Engineering |
| Document type | Policy |
| Owner | Head of Platform Engineering |
| Approver | Chief Technology Officer |
| Classification | Public |
| Regulatory references | RFC 9745, The Deprecation HTTP Response Header Field (IETF, Standards Track, March 2025); RFC 8594, The Sunset HTTP Header Field (IETF, Informational, May 2019); OpenAPI Specification v3.1.1 (OpenAPI Initiative, 24 October 2024): the deprecated field of the Operation and Schema Objects |
| Tags | versioning, deprecation, sunset, breaking-change, notice-period, extended-support, preview |

## Revision history

| Version | Date | Summary |
|---|---|---|
| 1.1 | 2025-09-08 | Added the 90-day notice for field changes, the extended-support rule, the preview category for draft-based behaviour, and the rule that notice runs from the announcement and not from the Deprecation header date. |
| 1.0 | 2024-03-18 | First edition with the public API. |

> Kosha Financial and Nilgiri Bank are fictional. The regulations cited are real; nothing here is legal or compliance advice.

## 1 Purpose

Partners build products on the Kosha Public API, and an unannounced change can stop a payout or a V-CIP session in production. This policy sets how Kosha numbers its API, what it treats as a breaking change, how much notice it gives before removing something, and which signals it puts on the wire and in the documentation so that clients can see a retirement coming.

## 2 Scope

The policy covers every operation, field, parameter, enum value, error code, webhook event and authentication behaviour described in the Public API reference (ENG-API-001) and the guides ENG-GDL-002 to ENG-GDL-006. It does not cover the Kosha apps or internal APIs. The Head of Platform Engineering owns it and the Chief Technology Officer approves it.

## 3 Policy statements

### 3.1 Versioning scheme

1. The API has a **major version in the path** (`/v1`). A major version changes only by a breaking release, which Kosha avoids.
2. Within a major version Kosha makes **additive changes only**: new operations, new optional request fields, new response fields, new event types and new enum values.
3. Releases are published as dated entries in the API Changelog (ENG-GDL-009) with a `YYYY.MM` label. The version of the OpenAPI document (ENG-API-001) is a separate, document-level number and does not change the API's behaviour.
4. Clients must **ignore unknown response fields** and **treat enums as open sets**, because points 2 and 3 allow new ones at any time.

### 3.2 What is a breaking change

| Breaking | Not breaking |
|---|---|
| Removing or renaming an operation, field, parameter, enum value or event type | Adding an operation, optional field or event type |
| Changing a type, format or unit (for example paise to rupees) | Adding an enum value |
| Making an optional field required, or tightening validation | Loosening validation |
| Changing the meaning of an error `code` or an HTTP status | Adding a new error `code` for a new situation |
| Changing an authentication requirement, a token lifetime or a limit class to the detriment of clients | Improving latency, adding headers |
| Changing the signed content or signature scheme of webhooks | Adding a second signature scheme alongside the old one |

### 3.3 Notice periods

Notice runs from the date the change is **announced** in the changelog and by email to the technical contacts, and not from the date in a `Deprecation` header.

| Change | Minimum notice |
|---|---|
| Retire a major version | 12 months |
| Remove an operation | 12 months |
| Remove or rename a field, parameter or enum value; tighten validation; change a type | 90 days |
| Change forced by a regulator or a payment network | The time between Kosha learning of the rule and its effective date, announced within 5 working days of Kosha learning of it |
| Security fix with no compatible form | 30 days where possible; immediately when the flaw is being exploited |

The periods are Kosha's own commitments. A longer period may be given. A **sunset date may be extended but is never brought forward** except under the exception in section 3.7.

### 3.4 Signals on the wire

From the day of announcement, a deprecated operation returns:

| Header | Content |
|---|---|
| `Deprecation` | An Item Structured Header holding a Date, for example `Deprecation: @1759276800` (1 October 2025, 00:00 UTC). RFC 9745 allows a date in the future, meaning "will be deprecated", and a date in the past |
| `Sunset` | The HTTP-date after which the operation is expected to stop responding, for example `Sunset: Wed, 30 Sep 2026 23:59:59 GMT` (RFC 8594). It must **not be earlier than** the `Deprecation` date |
| `Link` | `<https://developers.kosha.example/docs/migrations/...>; rel="deprecation"; type="text/html"` and, once a sunset is set, a second link with `rel="sunset"` |

The `Deprecation` header applies to the resource that returns it. A deprecated operation also has `deprecated: true` in the OpenAPI document; a deprecated field has `deprecated: true` on its schema property. The two signals must agree: a header without the flag, or the reverse, is a defect. Both headers are hints, so Kosha also announces by email.

| Stage | Wire signal | Date source |
|---|---|---|
| Announced | `Deprecation` with the announcement date (or a future date) and a `Link` | Announcement date |
| Sunset scheduled | `Sunset` added | At least the notice period after announcement |
| Retired | `410 Gone` | After the sunset date |

### 3.5 After the sunset date

An operation or version that passed its sunset date returns `410 Gone` with an RFC 9457 problem whose `code` is `version_retired` and whose `detail` names the replacement (ENG-GDL-005).

### 3.6 Preview behaviour

Behaviour that tracks an IETF Internet-Draft or another unfinished standard is labelled **preview** in the guide that describes it. An example is the `Idempotency-Key` header (ENG-GDL-004). Preview behaviour may change when the draft changes; Kosha gives at least **90 days' notice** and versions the change in the changelog, even where the draft has not yet become an RFC.

### 3.7 Exceptions

1. **Security.** If a flaw cannot be fixed compatibly, the CISO and the Head of Platform Engineering may shorten notice. The change is tagged `Security` in the changelog and takes effect after 30 days where possible and immediately where the flaw is being exploited.
2. **Regulation.** Where a rule from the Reserve Bank of India, NPCI or another authority leaves less time than section 3.3 allows, Kosha complies and records the legal driver in the changelog entry.

### 3.8 Extended support

A partner that cannot migrate by the sunset date may ask for **extended support** in writing. The Head of Platform Engineering may grant up to **6 months** after the sunset date, renewable once, with a named owner, an end date and a migration plan, and with the Chief Technology Officer's agreement. Extended support is recorded in the changelog without naming the partner, and ends with `410 Gone` like any other retirement.

### 3.9 Communication

Kosha announces through the API Changelog, the developer console banner and email to each partner's registered technical contact, and shows a usage dashboard per client so that a partner can see which deprecated operations it still calls.

## 4 Governance

The Developer Experience team publishes the entries, and Platform Engineering keeps the headers, the OpenAPI flags and the changelog consistent. Any change that is breaking under section 3.2 needs the Head of Platform Engineering's approval before it ships, and a breaking change on a payments operation also needs the Head of Payment Operations to confirm the notice plan.

## 5 Breach

A breaking change that ships without the notice in section 3.3 and without an exception under section 3.7 is a policy breach. Platform Engineering rolls it back or ships a compatible form, the Head of Platform Engineering reports it to the Chief Technology Officer, and a changelog correction is added. Corrections are new entries; earlier entries are never rewritten.

## 6 Worked examples and edge cases

### 6.1 A sunset earlier than the deprecation date

A configuration sets `Deprecation: @1775001600` (1 April 2026) and `Sunset: Wed, 31 Dec 2025 23:59:59 GMT`. The sunset is earlier than the deprecation date, which RFC 9745 forbids. Release checks reject the configuration. The correct sunset for an operation announced on 1 April 2026 is no earlier than 1 April 2027.

### 6.2 A deprecation date in the future

An operation is announced on 1 October 2025 with `Deprecation: @1775001600`, a date six months ahead. Clients read "will be deprecated on 1 April 2026". The 12-month notice still runs from 1 October 2025, so the sunset cannot be earlier than 1 October 2026.

### 6.3 A field removed on a 90-day notice

The field `ledger_bal` is renamed `ledger_balance_paise`. The change is announced on 1 October 2025 with both fields returned. The earliest the old field may be removed is 30 December 2025, which is 90 days later. The OpenAPI document marks `ledger_bal` with `deprecated: true` from the announcement, and the operation does **not** carry a `Deprecation` header because the operation itself is not deprecated.

### 6.4 A partner still calls an operation after its sunset

An operation reached its sunset on 31 March 2027 and a partner still calls it on 2 April 2027. It receives `410 Gone`:

```json
{
  "type": "https://developers.kosha.example/problems/version-retired",
  "title": "Operation retired",
  "status": 410,
  "detail": "This operation was retired on 31 March 2027. Use GET /v1/payments/{transaction_id}.",
  "code": "version_retired",
  "request_id": "req_<request_id>"
}
```

The partner cannot be given another sunset extension after the fact. If it had asked before 31 March, extended support (section 3.8) could have applied until 30 September 2027.

### 6.5 A security fix that must break compatibility

A flaw in how tokens are audience-checked cannot be fixed without rejecting tokens that previously worked. The CISO and the Head of Platform Engineering approve a 30-day notice. If the flaw were already being exploited, they could approve immediate enforcement. Either way the changelog entry is tagged `Security` and states the date.

### 6.6 A new enum value

Kosha adds the payment status `on_hold` to a response. This is not a breaking change under section 3.2, because clients must treat enums as open sets. A client that crashes on an unknown value has a defect on its side, though Kosha will still mention the addition in the changelog.

### 6.7 A regulation-forced change

A payment network circular takes effect in 20 days. Kosha announces the change within 5 working days of learning it, cites the circular in the changelog and complies by the effective date, even though that is less than the 90 days of section 3.3.

## 7 Review

The Head of Platform Engineering reviews the policy at least once a year. The next review is due on 8 September 2026.

## 8 Related documents

- ENG-GDL-009 is the changelog where announcements, deprecations and sunset extensions are recorded.
- ENG-API-001 carries `deprecated: true` and the `Deprecation` and `Sunset` header definitions.
- ENG-GDL-005 defines the `version_retired` error code.
- ENG-GDL-004 and ENG-GDL-005 describe the preview behaviours.
