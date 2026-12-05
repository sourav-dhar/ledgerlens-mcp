---
doc_code: ENG-GDL-006
version: "1.5"
review_due: 2027-05-11
regulatory_refs:
  - "Reserve Bank of India, Storage of Payment System Data (RBI/2017-18/153, 6 April 2018): payment-system data is stored only in India"
  - "Reserve Bank of India, Authentication mechanisms for digital payment transactions Directions, 2025 (RBI/2025-26/79, 25 September 2025), in force from 1 April 2026"
  - "Digital Personal Data Protection Act, 2023, and the Digital Personal Data Protection Rules, 2025: personal data is protected wherever it sits, including test systems"
tags: [sandbox, test-data, magic-values, reset, webhooks, v-cip, pii-guard, go-live]
revision_history:
  - { version: "1.5", date: 2026-05-11, summary: "Added the amount-ending 21, 37, 66 and 99 magic values, the returned-NEFT account number and the personal-data guard; purge window set at 30 days; clarified that sandbox webhooks use their own key pair." }
  - { version: "1.4", date: 2025-12-15, summary: "Weekly reset moved to Sunday 20:30 UTC." }
  - { version: "1.0", date: 2024-03-18, summary: "First edition." }
---

## 1 Purpose

The sandbox lets a partner build and test an integration against the Kosha Public API without moving money or touching real people's data. It behaves like production except for the differences in section 6. Everything in it is synthetic: the Customers, Accounts, balances and KYC records are invented, and Kosha Financial and Nilgiri Bank are fictional.

## 2 Environments

| | Production | Sandbox |
|---|---|---|
| API base URL | `https://api.kosha.example/v1` | `https://api.sandbox.kosha.example/v1` |
| Token endpoint | `https://auth.kosha.example/oauth2/token` | `https://auth.sandbox.kosha.example/oauth2/token` |
| Developer console | `https://developers.kosha.example` | `https://developers.kosha.example` (sandbox tab) |
| V-CIP session host | `vcip.kosha.example` | `vcip.sandbox.kosha.example` |

Clients, secrets, signing keys and tokens are separate in each environment. A sandbox token presented to production returns `401 invalid_token`, and a production client ID does not exist in the sandbox.

## 3 Getting test credentials

1. Sign in to the developer console with your partner account and open the sandbox tab.
2. Create a client. Choose the grant (client credentials for servers, authorization code with PKCE for apps) and the scopes you need. The client secret is shown once, as `<client_secret>` in your own notes; store it in a secret manager.
3. Request a token as in ENG-GDL-002. Sandbox tokens last 10 minutes, as in production.
4. Call `GET /v1/accounts` to see the seeded Accounts.

## 4 Synthetic data and the reset schedule

Each sandbox client has a private tenant seeded with **10 Customers and 14 Accounts**. Savings Accounts start with **₹5,00,000** (50000000 paise) available. The seed includes Customers whose KYC status is `verified`, `pending_vcip`, `re_kyc_due` and `rejected`, and one Account in `debit_freeze`, so that error paths can be tested.

| Event | When | What happens |
|---|---|---|
| Weekly reset | Every Sunday at 20:30 UTC (Monday 02:00 IST) | Balances return to the seed values; payments, Transactions, V-CIP sessions and delivery logs are deleted; clients, secrets, webhook endpoints and keys are kept |
| Nightly purge | Every day at 01:00 UTC | Records older than 30 days are deleted |
| On-demand reset | From the console, at most once an hour | Resets one client's data only |

## 5 Magic values

Magic values force an outcome so that you can test failure paths. They work **only in the sandbox**; in production they are ordinary values.

### 5.1 Amounts

The rule reads the last two digits of `amount_paise` (the paise part). Amounts must still be integers of at least 100.

| `amount_paise` ends in | Example | Outcome |
|---|---|---|
| any other value | 125000 | `success` about 2 seconds after creation |
| `13` | 10013 (₹100.13) | `failed` with `failure_reason_code` `U30` |
| `21` | 10021 | `credit_delayed` for 120 seconds, then `success` |
| `37` | 10037 | `deemed_success`, then `success` after 300 seconds |
| `51` | 10051 | Immediate `422 insufficient_funds` |
| `66` | 10066 | Immediate `409 duplicate_payment_suspected` |
| `99` | 10099 | No answer from the rail: `pending`, then `timed_out` after 30 seconds |

### 5.2 VPAs and bank accounts

Sandbox VPAs use the handle `sbx`. Any other handle is unknown: `validateVpa` returns `valid: false` and `createPayment` returns `422 validation_failed`.

| Beneficiary | Outcome |
|---|---|
| `valid@sbx` and any other `@sbx` VPA | Normal; the amount rule applies |
| `unknown@sbx` | `validateVpa` returns `valid: false` |
| `timeout@sbx` | No answer from the rail: `pending`, then `timed_out` after 30 seconds, whatever the amount |
| `failed@sbx` | `failed`, whatever the amount |
| Bank account number ending `9999` (IMPS or NEFT) | `returned` 60 seconds after creation |

The beneficiary rule is applied before the amount rule.

### 5.3 KYC and V-CIP

The sandbox V-CIP session is simulated: there is no camera and no official. Opening `session_url` marks the session `in_progress`.

| `partner_reference` starts with | Outcome |
|---|---|
| anything else | `completed` after 60 seconds; the Customer's KYC status becomes `verified` |
| `reject-` | `rejected` after 30 seconds with `outcome_reason: face_match_failed` |
| `expire-` | Never opened: `expired` after 5 minutes (30 minutes in production) |

### 5.4 One-time passwords

Wherever the sandbox sign-in or customer-authentication simulator asks for a one-time password, the value is **`123456`**. No SMS is sent. Production never accepts it. A well-formed `aut_` identifier is accepted as `authentication_id` in the sandbox.

## 6 Differences from production

| Area | Production | Sandbox |
|---|---|---|
| Rate limit | Classes in ENG-GDL-005: 600 per minute for reads, 100 per minute for payment creation | 60 per minute in total, and 5,000 per day |
| Money | Real | None moves |
| Messages | Real SMS and email alerts | None sent to anyone, ever |
| Webhook retries | 10 attempts over about 75 hours 35 minutes | 4 attempts: delays of 5 seconds, 30 seconds and 2 minutes |
| Webhook keys | Per endpoint, production | A different key pair for every sandbox endpoint |
| Data lifetime | Per retention rules | Weekly reset and 30-day purge |
| KYC values | Real masked PAN and Aadhaar | Synthetic tokens and last four characters |
| V-CIP | Live official, 30-minute session | Simulated, outcome set by `partner_reference` |
| Location | Data stored in India | Data stored in India as well |

Timestamps are UTC in both environments. The 60-second minimum before the first status poll and the limit of three polls apply in the sandbox as well.

## 7 Webhooks in the sandbox

Sandbox events are signed as ENG-GDL-003 describes, with the sandbox endpoint's own key pair, and carry the same headers. The retry schedule is compressed (section 6) so that a failing receiver is visible in minutes. Use the **send test event** button or `POST /v1/webhooks/endpoints/{endpoint_id}/test-events` to check a receiver without creating a payment. A registered URL must be a public HTTPS address; `localhost` and private addresses are refused.

## 8 Personal-data guard

The sandbox accepts only synthetic data. Free-text fields (`remarks`, `partner_reference`) are scanned: a value that looks like a real PAN (five letters, four digits, one letter), a 12-digit number that looks like an Aadhaar number, or a 13 to 19 digit number that passes the Luhn check is rejected with `422 validation_failed` and a pointer to the field. Kosha does not store the rejected value. Test PANs that the guard accepts have `X` as the fourth character, for example `ABCXE1234F`. Do not copy production records into the sandbox; the DPDP Act and Rules protect personal data wherever it sits.

## 9 Moving to production

| Step | Detail |
|---|---|
| 1. Test the paths | Successful payment, each failure in section 5, a replayed `Idempotency-Key`, a `429`, a webhook retry, a V-CIP rejection |
| 2. Request a production client | In the console; Kosha reviews the integration, normally within 5 working days |
| 3. Certificate | Register your mutual TLS certificate if you need `payments:write` or `kyc:pii` |
| 4. New credentials | Create new secrets and register new webhook endpoints: nothing carries over from the sandbox |
| 5. First payment | Make a small payment to an Account you control and confirm the `payment.succeeded` webhook |

## 10 Worked examples and edge cases

### 10.1 Forcing a failure

A partner sends a payment of 10013 paise to `valid@sbx` with key `"3f6c1c1e-2b8c-4a7e-9d55-0d4c9a1b7e10"`. The call returns `201` with `status: processing`, and about 2 seconds later the payment is `failed` with `failure_reason_code: U30` and a `payment.failed` event. A payment of ₹113.00 is 11300 paise, which ends in `00` and so succeeds; the rule reads the paise digits, not the rupee amount.

### 10.2 A timeout that looks like success

A payment of 10099 paise returns `201` and shows `pending`. A client that polls at 20 seconds still sees `pending`; at 30 seconds the rail times out and the status becomes `timed_out`. The same happens for any amount sent to `timeout@sbx`. A client that treats `pending` as success after 20 seconds will mis-handle the production behaviour. Also keep to the 60-second minimum before the first poll: an earlier call returns `429`.

### 10.3 A webhook to localhost

A developer registers `https://localhost:8443/hooks`. The call returns `422 validation_failed`. Run the receiver behind a public HTTPS tunnel with a valid certificate, or use a hosted test receiver, and register that URL. The signature check then works exactly as in production, with the sandbox key pair.

### 10.4 Test data that looks like a real PAN

A developer writes `ABCPE1234F` in `remarks` while testing a payment. The call returns `422 validation_failed` with the pointer `/remarks`, and Kosha does not keep the value. The same text with `X` as the fourth character, `ABCXE1234F`, is accepted. Real PANs must never be used, even by accident; Kosha may contact you.

### 10.5 The weekly reset in the middle of a test

A developer in Bengaluru starts a payout test at 01:45 IST on Monday 7 December 2026, which is 20:15 UTC on Sunday 6 December. At 20:30 UTC the weekly reset deletes the payments and restores the balances, so a later `getPayment` for a payment created before it returns `404 not_found`. The client and its webhook endpoint survive.

### 10.6 Sandbox retries are not production retries

A receiver that returns `500` to a sandbox event sees attempts at 00:00:00, 00:00:05, 00:00:35 and 00:02:35, and the event is then `failed`. In production the same receiver would be retried for 75 hours 35 minutes. Test dedupe with the sandbox, but size your production dedupe store from ENG-GDL-003.

### 10.7 Load-testing

A partner runs 300 requests in a minute against the sandbox and gets `429` after the 60th. Ask Kosha for a temporary higher quota instead of testing in production.

## 11 Related documents

- ENG-API-001 is the API reference.
- ENG-GDL-002 explains tokens; ENG-GDL-003 explains webhooks.
- ENG-GDL-004 explains `Idempotency-Key`; ENG-GDL-005 lists limits and errors.
