# Handoff

> Read at the start of every session; rewrite at the end of every session. Durable lessons go to [MEMORY.md](MEMORY.md), standing rules to [CLAUDE.md](CLAUDE.md).

**Last updated:** 2026-12-05 · **Current release:** v0.3.0 (0.3.1 pending in #39) · **Phase in progress:** P3 MCP gateway: foundation (#23), real-data tests and KYC (#28), payments tools (#30), AML-alert tools (#31), knowledge tools (#32), write tools (#33), PII guard and HTTP authentication (#36), rate limits (#37), audit (this PR) · **Next:** load shedding, resources and prompts

## Where things stand

P2 is complete (see the core-api LLD §8 failure matrix). P3's foundation landed in #23. Every tool built on it follows LLD §3, and its pieces are:

| Piece | Module | What it guarantees |
|---|---|---|
| Error taxonomy | `errors.py` | Every failure is an `isError` result with `{"error": {code, message, trace_id, retry_after_s?, dependency?}}`; validation errors name the field without echoing the value; anything unexpected is `internal` with only a trace ID |
| core-api client | `clients/core_api.py` | Signs the final encoded target per attempt (ADR 0013); maps core-api codes to the taxonomy (`401` from core-api is `internal`: a key mismatch); retries connect errors, timeouts, `503`, `504` once, writes only with their original `Idempotency-Key` |
| Principal | `auth/principal.py`, `auth/scopes.py` | Exactly one Role per principal (Cognito group, or `MACHINE_CLIENT_ROLES` for service clients); scopes = token ∩ Role ([ADR 0016](docs/adr/0016-one-role-per-principal-scopes-capped-by-role.md)); KB ceiling sent only with `kb:read`. The role table is tested against plan v1.0 §4 |
| Authorization | `middleware/authorize.py` | Stage 4: principal resolved once per call; scope from `TOOL_SCOPES` (all 16 tools, tested against LLD §6); an unlisted tool is refused; no identity is `unauthenticated` |
| Masking | `masking.py` | Rules declared on field types (`Mobile`, `Email`, `BirthDate`, `Pan`, `Aadhaar`, `AccountNumber`, `CounterpartyVpa`, `OwnVpa`; `Withheld` via `AML_ONLY` for device and location); one pure `mask(model, scopes)`; Hypothesis properties: no Role sees what its scopes do not reveal, idempotent, at most last four digits |
| Cursors | `cursors.py` | HMAC-signed `{v, k, q, sub, exp}` (LLD §5), wired with `CURSOR_KEYS`; `search_transactions` and `list_aml_alerts` bind their filters (lists sorted, `limit` excluded) and the caller, so a cursor cannot cross searches |
| Authentication | `auth/verifier.py`, `auth/provider.py` | Stage 2: FastMCP's `JWTVerifier` (RS256 only, cached JWKS, one refetch per `JWKS_REFRESH_INTERVAL_S` on an unknown `kid`, `iss`, `exp`, `nbf`, `aud` when `JWT_AUDIENCE` is set) plus `token_use == access`; a missing or bad token is `401` with `WWW-Authenticate` naming the RFC 9728 metadata (`/.well-known/oauth-protected-resource/mcp`). `JWT_ISSUER`, `JWT_JWKS_URI` (https) and `PUBLIC_URL` are all-or-none; with none the gateway starts and `Authorize` refuses every call ([ADR 0018](docs/adr/0018-access-tokens-verified-by-fastmcp-jwt-with-a-token-use-check.md)) |
| PII guard | `tests/test_pii_guard.py` | Walks every registered tool's output model, however nested, and fails on a mobile, email, date of birth, PAN, Aadhaar, account number or VPA field with no masking rule |
| Audit | `audit.py`, `middleware/audit.py` | Stage 9: wraps `Authorize`, inside `ErrorResults`. One record per tool call with the caller's Role and client, the tool, the identifiers among the arguments, outcome (`denied` for an identity or scope refusal), error code, latency and the trace ID the caller was given; arguments are only hashed. `audit_id` is minted once per call; the write is bounded by `AUDIT_TIMEOUT_S` (1 s) and never fails the call (logged). A tool marks `pii_unmasked` through the call's trail (`note_pii_unmasked`), as `get_kyc_status` does on a reveal, which leaves two records: core-api's, in the unmasking transaction, and the gateway's. A verified caller with no Role is recorded as `unassigned`; with no verified identity nothing is written (nobody to sign as) |
| Rate limiting | `ratelimit/`, `middleware/rate_limit.py` | Stage 3, after authentication and before dispatch: two token buckets per verified call, `(client_id, sub)` 60/min burst 20 and `client_id` 300/min burst 100 (settings `PRINCIPAL_*`, `CLIENT_*`), charged the tool's weight from `TOOL_WEIGHTS` (held to the resilience LLD by a test) and any other MCP request 1 token. Over the limit: `429`, `Retry-After`, `RateLimit-Policy`, `RateLimit` and the error body with `retry_after_s`; allowed answers carry the same headers. Anonymous and forged requests are never charged (`401`); bodies over 1 MiB are `413`. Buckets are shared in DynamoDB (`RATE_LIMIT_TABLE`, conditional writes, TTL one hour, boto3 on threads with short timeouts); a refusal refunds the other bucket; when the table is down or contended the instance limits with its own buckets (`RateLimiter.degraded`) and returns to the shared ones on the next success. Without `RATE_LIMIT_TABLE` each instance limits by itself ([ADR 0015](docs/adr/0015-layered-rate-limits-weighted-and-fail-soft.md)) |
| Runtime | `runtime.py`, `server.py` | Lifespan opens one core-api client per instance; without `INTERNAL_SIGNING_KEY` tools answer `dependency_unavailable`. Middleware order: `ErrorResults` outermost, then `Authorize` |
| Tools | `tools/customers.py`, `tools/kyc.py`, `tools/payments.py`, `tools/risk.py`, `tools/knowledge.py`, `tools/writes.py`, `tools/ops.py` | `search_customers`, `get_customer_profile`, `get_kyc_status`, `list_kyc_documents`, `get_account_summary`, `search_transactions`, `get_transaction`, `get_spending_insights`, `list_aml_alerts` (soonest SLA first), `get_aml_alert` (rule thresholds and triggering Transactions in the payments view), `search_knowledge_base` and `get_document` (the Role's KB ceiling enforced by row-level security; reference-only `notice`; at most 12 KB per result, with `omitted` and `next_chunk`), `raise_dispute` and `flag_transaction_for_review` (required `idempotency_key`, `replayed` on a retry) with their failure matrix; amounts carry `*_display` strings; `get_service_health` (needs `customers:read`). The full PAN only via `reveal_pan: true` with `kyc:pii` (owner's decision, LLD §6) |
| Write confirmation | `confirmation.py` | The user agrees to every write: `input_required` on 2026-07-28 connections, `elicitation/create` before, `confirm: true` only for clients that cannot ask (ignored when they can); no/decline/dismiss is `declined` ([ADR 0017](docs/adr/0017-writes-confirmed-by-elicitation-in-either-protocol-era.md)) |
| Contract | `tests/test_contract.py` | Tool names, schemas and annotations snapshotted in wire form (syrupy); `ErrorCode` held to LLD §4 by `tests/test_errors.py` |

Test harness: `tests/support/gateway_harness.py` runs the gateway in-process with an injected token (`access_token(role)`) and a `FakeCoreApi` that **verifies every request's HMAC** and answers with core-api's own response models. `tests/support/api_database.py` (moved from core-api) gives every suite the committed scratch database; `services/mcp-gateway/tests/integration/` runs tools through real core-api on it (its `conftest.py` provides `core_api_app`). compose passes `CORE_API_URL` and `INTERNAL_SIGNING_KEY` to the gateway.

### Verification status

- **2026-12-05, on the Mac:** `uv run poe test-all` passes 1176 tests (unit, tool and integration) at 99% combined coverage; the gateway image was built and both smoke containers passed locally: without an identity provider `tools/list` works and an anonymous `tools/call` is `unauthenticated`; with one, an anonymous call is `401` with the challenge and the metadata is served. Authentication is tested over the deployed transport with tokens from `tests/support/identity_provider.py`; it has **not** been run against a real Cognito user pool (P6). Rate limiting is proved against a real DynamoDB (LocalStack 4.14, pinned by digest in `compose.yaml`; the tests read that line), including two limiter instances sharing a bucket; compose starts the same LocalStack and creates `kosha-rate-limits` (checked: healthy, TTL on `expires_at`). Not run: a gateway behind compose with an identity provider configured, so no end-to-end `429` through the compose stack yet (P3 exit run).
- **Real data, verified locally on 2026-11-25 and in CI:** 19 gateway integration tests run every tool module through real core-api on Postgres, including a real PAN reveal that leaves exactly one audit record, a transaction search and an alert queue each paged to the last row through real cursors, a confidential Document an analyst reads but a support agent cannot find, and a retried dispute written once with one outbox event. Every new tool module adds its own end-to-end file the same way.
- The P3 exit criterion, "tool matrix green against compose", still needs the remaining tools and a run against the compose stack itself.
- **Full seed, verified 2026-12-05 on the Mac:** `uv run poe seed` loaded 5,000 Customers (10,729,778 rows in 176 s) and the ledger reconciles: 7,396 accounts, every entry balanced, every foreign key holds, postings sum to zero. Counts: 7,396 Accounts, 1,297,864 Transactions (5,458,722 status changes), 1,282,878 journal entries, 2,581,806 postings, 5,000 KYC profiles, 22,670 KYC documents, 456 AML alerts, 712 disputes, 379 reviews; the knowledge base is empty until P5. The database is 3.7 GB and the compose `db` is left running with it (volume `ledgerlens-mcp_pgdata`).

## Decisions taken in P3 so far

| Topic | Decision |
|---|---|
| Identity | One Role per principal; scopes capped by the Role; role-less principals refused (ADR 0016) |
| Tool errors | `GatewayError` subclasses FastMCP's `ToolError` (passes through unmasked); `ErrorResults` middleware renders the body as structured content and as JSON text |
| Tool inputs | Flat, annotated arguments (LLD §3 updated), strict input validation, IDs checked by pattern before any call |
| Views | Gateway-owned models with `extra="ignore"`: the gateway publishes only fields it declares |
| Own VPAs, device detail | A Customer's own VPA is masked like the mobile (it often is the mobile); a Transaction's device ID, IP and coordinates are withheld without `aml:read` (LLD §7) |
| PAN unmasking | Only on request: `reveal_pan: true` with `kyc:pii` calls the audited `/kyc/pan`; a status check never unmasks (owner, 2026-11-25) |
| Write confirmation | Elicitation in either protocol era; `confirm: true` only where the client cannot ask; over the deployed stateless transport 2025-era clients confirm with `confirm` (ADR 0017) |
| KB result size | At most 12 KB of encoded JSON per knowledge result: a search drops its lowest-ranked passages (`omitted`); a Document is read in windows (`next_chunk` is a plain chunk index, as nothing in it is sensitive); a chunk too large alone is clipped |
| JWT verification | FastMCP's `JWTVerifier` configured, not hand-rolled, wrapped to require `token_use == access`; the audience is optional until Cognito resource binding gives access tokens one (ADR 0018) |

## Next session: P3 continued, test-first

Read first: LLD mcp-gateway §2-§7, ADR 0015 (rate limits) and 0017 (write confirmation), `tests/support/gateway_harness.py`, `middleware/authorize.py` (the middleware pattern) and `tests/test_write_tools.py` (both protocol eras and the deployed transport, `serve_http`, in memory).

1. Branch `feat/p3-<slug>` from an up-to-date `main`.
2. 15 of 16 tools are live; `screen_entity` waits for P4's screening client.
3. **Load shedding** (stage 1, resilience LLD §7): `503` with `Retry-After` when in-flight requests exceed `MAX_IN_FLIGHT` (default 64) or the remaining budget is too small; an ASGI middleware outside authentication, so it must not need a verified identity; and the deadline stage (6) it shares a budget with.
4. **Resources and prompts** (LLD §2: `resources.py` for `kb://{department}/{doc_code}` and `customer://{customer_id}`, through the same ceiling, masking and 12 KB budget as the tools; `prompts.py`). Every tool module already has an end-to-end file; new modules follow `tests/integration/test_knowledge_end_to_end.py` (real core-api, committed rows, unique per test).
5. **The P3 exit run:** the tool matrix against the compose stack itself (`uv run poe up`), once the seed below is done.

## Open items

- **Injection-suspect `warning`** on a passage (RAG LLD §4) needs ingestion's heuristic scanner (P5) and a core-api field; the gateway's reference-only `notice` and 12 KB cap are in place.
- **Release PR #39 (0.3.1)** is open: dependency bumps only. Merging a release is the owner's call.
- **Audit hash chain** (`row_hash = sha256(prev_row_hash || row)`, security LLD §5) is still *Proposed*: `ops.audit_log` is insert-only for `kosha_app` and `kosha.forbid_change()` rejects edits, but tampering by a superuser would not be detectable yet. Decide and build it with the audit metric and alarm in P6, or drop it by ADR.
- **Audit latency:** every tool call now waits for one more core-api round trip (up to 1 s) and core-api's 2-connection pool takes two requests per call; measure it in P6 against the 300 ms p95 SLO and move the write off the request path (an SQS hand-off) if it does not fit.
- **Seeding RDS (P6):** PANs sealed by the local keyring cannot be opened by KMS; seal under KMS when seeding a deployed database. The master user also needs `SET` on `session_replication_role`, or the load runs with triggers on.
- KB ingestion (P5) needs a write role with `INSERT`/`UPDATE` policies on `kb.*`; `/v1/kb/search` then adds vector hits and RRF and reports `retrieval: "hybrid"`.
- A scheduled job must call `kosha.create_transaction_partitions()` to keep 3 months ahead, and can run `kosha_datagen.reconcile` (P6).
- **Cognito audience:** settled in ADR 0018: `JWT_AUDIENCE` is optional because access tokens carry no `aud` unless resource binding is on. In P6, turn resource binding on and set `JWT_AUDIENCE` to the gateway's resource identifier (`PUBLIC_URL` plus the MCP path). Also in P6: the OAuth proxy for interactive clients (Cognito has no Dynamic Client Registration, ADR 0004).
- **Issuer outage reads as `401`:** an unreachable JWKS makes `invalid_token`, which can make a client discard good tokens; FastMCP has no path for a distinct `503`, so it needs custom middleware (ADR 0018). The JWKS is cached for an hour, which narrows the window.

## Suggested opening prompt for the next session

> Continue LedgerLens: P3 continued per HANDOFF.md, starting with load shedding.
