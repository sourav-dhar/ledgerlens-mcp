# LLD — `mcp-gateway`

The gateway is the only component MCP clients talk to. It owns the protocol, identity, authorization, data minimisation and the resilience policy toward everything downstream. It holds **no domain state**.

## 1. Module structure

```
services/mcp-gateway/src/mcp_gateway/
├── app.py               # create_app(settings) -> ASGI app; FastMCP server + /healthz + RFC 9728 route
├── server.py            # create_server(settings): pipeline order, tool registration, probes
├── chaos.py             # the header's parser and HMAC check (ArmedFault), and ChaosTransport: wraps a downstream's httpx transport and applies the armed fault
├── runtime.py           # lifespan: one core-api client per instance; typed accessors for tools
├── settings.py          # pydantic-settings; every timeout and limit is explicit
├── auth/
│   ├── provider.py      # build_auth(settings): RemoteAuthProvider + RFC 9728 metadata, or none when no issuer is configured (ADR 0018)
│   ├── verifier.py      # AccessTokenVerifier: FastMCP's JWTVerifier (JWKS, RS256, iss, exp, optional aud) + token_use == access
│   ├── principal.py     # Principal(sub, client_id, role, scopes); one Role, scopes capped by it (ADR 0016)
│   └── scopes.py        # Scope, Role, ROLE_SCOPES, ROLE_KB_CEILING, TOOL_SCOPES (plan §4, §6 below)
├── middleware/
│   ├── authorize.py     # stage 4: principal from the token, scope from TOOL_SCOPES (fail closed)
│   ├── rate_limit.py    # stage 3, ASGI: prices the call from its body, charges the verified principal, 429 + RateLimit headers (ADR 0015)
│   ├── deadline.py      # request budget, X-Request-Deadline propagation
│   ├── load_shed.py     # stage 1, ASGI, outermost: in-flight limit
│   ├── chaos.py         # stage 5: arms the fault of a signed X-Kosha-Chaos header for an allow-listed operator client; every other header is ignored and logged
│   └── audit.py         # stage 9: wraps Authorize, one record per tool call, bounded write that never fails the call
├── tools/
│   ├── common.py        # READ_ONLY annotations, ID types, View base (ignores fields it does not declare)
│   ├── customers.py     # search_customers, get_customer_profile
│   ├── kyc.py           # get_kyc_status, list_kyc_documents
│   ├── payments.py      # get_account_summary, search_transactions, get_transaction, get_spending_insights
│   ├── risk.py          # list_aml_alerts, get_aml_alert, screen_entity (deferred, never an error, when the vendor cannot be asked)
│   ├── writes.py        # raise_dispute, flag_transaction_for_review
│   ├── knowledge.py     # search_knowledge_base, get_document
│   └── ops.py           # get_service_health
├── resources.py         # customer://{customer_id}, kb://{department}/{doc_code}{?version,from_chunk}: the tools' own views, validated URI parts
├── prompts.py           # investigate_suspicious_activity, kyc_periodic_review, dispute_triage: data-free templates
├── ratelimit/
│   ├── buckets.py       # Limit, Policy, BucketStore port (compare-and-set), InMemoryStore
│   ├── limiter.py       # RateLimiter: principal and client buckets in parallel, refund on refusal, fail soft
│   ├── dynamodb.py      # DynamoDbStore: conditional writes, TTL, short timeouts (boto3 on worker threads)
│   ├── weights.py       # TOOL_WEIGHTS (resilience LLD §6)
│   └── factory.py       # build_limiter(settings)
├── audit.py             # the record: args_hash, resource_ids, outcome mapping (arguments are hashed, never stored)
├── masking.py           # role-aware field masking (pure functions)
├── cursors.py           # HMAC-signed opaque pagination cursors
├── confirmation.py      # has the user agreed to this write? elicitation in either era, else confirm (ADR 0017)
├── errors.py            # error taxonomy; ErrorResults middleware -> isError results with a structured body
└── clients/
    ├── core_api.py      # typed httpx client wrapped in kosha_resilience policies
    └── screening.py     # typed httpx client for screening-sim: own breaker, bulkhead, retries and outbound token bucket; unsigned; answers Screened or Deferred
```

Tools are thin: validate input, check scope, call one `clients.*` method, mask, return. Domain logic lives in `core-api`.

## 2. Request pipeline

```mermaid
flowchart LR
    req["HTTP POST /mcp"] --> shed["1 Load shed<br/>in-flight and budget check"]
    shed --> authn["2 Authenticate<br/>JWT signature, iss, aud, exp"]
    authn --> rl["3 Rate limit<br/>token bucket per verified client_id"]
    rl --> authz["4 Authorize<br/>tool scope check"]
    authz --> chaos["5 Chaos<br/>verify HMAC, arm faults"]
    chaos --> dl["6 Deadline<br/>start budget, trace span"]
    dl --> tool["7 Tool<br/>validate input, call core-api"]
    tool --> mask["8 Mask<br/>per role"]
    mask --> audit["9 Audit<br/>always runs, also on error"]
    audit --> resp["Tool result"]
```

*Notice: the rate limit is keyed on the **verified** `client_id`, so it runs after authentication. Keying on an unverified claim would let a forged token drain a victim's bucket. Unauthenticated floods are absorbed earlier, by API Gateway throttling at the edge, and JWT verification against a cached JWKS is cheap. Audit runs in a `finally`, so denied and failed calls are recorded too.*

| Order | Stage | Rejects with | Notes |
|---|---|---|---|
| 1 | Load shed | `503` + `Retry-After: 1` + the `overloaded` error body | In-flight MCP requests >= `MAX_IN_FLIGHT` (built); a budget too small to start is refused at stage 6 instead, because the tool is not known yet at stage 1. Outside authentication, so a refused request costs no signature verification; probes are never counted or shed |
| 2 | Authenticate | `401` + `WWW-Authenticate` with `resource_metadata` | RS256 only; `iss`, `exp`, `nbf`, `token_use = access`, `aud` when configured; JWKS cached 1 h, refetched on an unknown `kid` at most once per `JWKS_REFRESH_INTERVAL_S` ([ADR 0018](../../adr/0018-access-tokens-verified-by-fastmcp-jwt-with-a-token-use-check.md)) |
| 3 | Rate limit | `429` + `Retry-After` + `RateLimit-Policy` / `RateLimit` | Two token buckets, `(client_id, sub)` and `client_id`, charged the tool's weight; only a verified identity is charged, anonymous requests fall through to `401`; body capped at 1 MiB (`413`) because it is read to price the call ([resilience §6](resilience.md#6-rate-limiting-in-layers)) |
| 4 | Authorize | tool error `forbidden` (`403` semantics) | Scope from `TOOL_SCOPES`; KB ceiling from role |
| 5 | Chaos | never rejects: an invalid header is ignored | Built only when `CHAOS_ENABLED` is true: a disabled gateway has no chaos stage and its core-api and screening clients have no chaos wrapper. Honours `X-Kosha-Chaos` only for a verified `client_id` listed in `CHAOS_OPERATOR_CLIENTS` whose token acts as itself (`sub` equals `client_id`, i.e. client credentials) and that the header was minted for (there is no operator Role: plan §4 and [ADR 0016](../../adr/0016-one-role-per-principal-scopes-capped-by-role.md) are unchanged), signed with `CHAOS_KEY` (at least 32 bytes), unexpired and at most 15 minutes ahead. After `Authorize` so the client is verified, before stage 6 so the fault is held for the whole call. A rejected header is logged at `WARNING` with a reason code, client and subject and nothing else of it, and an honoured one is traced with who armed what; the audit record has no free-form field, so the attempt is not in it ([resilience §9](resilience.md#9-chaos-header)) |
| 6 | Deadline | tool error `deadline_exceeded` | Budget = `min(client hint, TOOL_BUDGET[tool])`, held for the call in a context variable so no tool passes it along; core-api is sent `X-Request-Deadline` (the deadline less a 150 ms hop margin) and every attempt is bounded by it. A budget under 450 ms at the start (the two hops' 250 ms of margins plus 200 ms to work in) refuses the call before anyone downstream is asked, and the core-api client starts no attempt with 250 ms or less left, checked before the policy and again for each attempt, so a refusal the gateway caused is never an outcome in core-api's breaker ([resilience §7](resilience.md#7-load-shedding)). The client hint is the `X-Client-Timeout-Ms` header, a plain positive integer; it can shorten a budget and never lengthen it, and anything else is ignored |
| 7 | Tool | per taxonomy | Pydantic validation errors map to `invalid_argument` |
| 8 | Mask | — | Pure function of (payload, principal) |
| 9 | Audit | — | Wraps `Authorize` and sits inside `ErrorResults`, so denied and failed calls are recorded with the trace ID the caller was given. The write follows the tool and is bounded by `AUDIT_TIMEOUT_S` (1 s); a failure is logged, never raised. A refusal before a tool call exists (`401`, `429`, `413`) is not a tool call and not audited here |

**Tool budgets** (stage 6; the most a call may take, retries included):

| Budget | Tools | Why |
|---|---|---|
| 2 s | `get_service_health` | Answers from the gateway's own state |
| 3 s | `screen_entity` | The vendor: up to two attempts of 1.5 s (the second only after a fast failure: after a 1.5 s timeout none fits) |
| 5 s | `get_customer_profile`, `get_kyc_status`, `list_kyc_documents`, `list_accounts`, `get_account_summary`, `get_transaction`, `get_aml_alert`, `get_document`, `search_customers`, `search_transactions`, `get_spending_insights`, `list_aml_alerts` | One lookup, scan or aggregate; three attempts of up to 2 s rarely all run, and the deadline cuts them short |
| 8 s | `search_knowledge_base`, `raise_dispute`, `flag_transaction_for_review` | Embeds the query with a paid downstream (resilience §2); writes get two attempts of up to 4 s |

## 3. Tool contract template

Every tool follows the same shape so it can be tested the same way.

```python
class TransactionSearch(View):  # View: frozen, ignores fields it does not declare
    items: list[TransactionView]
    next_cursor: str | None
    truncated: bool
    as_of: datetime


async def search_transactions(
    ctx: Context,
    account_id: AccountId,  # Annotated[str, Field(pattern=...)]: checked before any call
    *,
    initiated_from: AwareDatetime | None = None,  # ISO 8601 with an offset
    initiated_before: AwareDatetime | None = None,
    min_amount_paise: Annotated[int | None, Field(gt=0)] = None,
    statuses: list[TransactionStatus] | None = None,  # sorted before the cursor hashes it
    limit: Annotated[int, Field(ge=1, le=100)] = 25,  # not part of the cursor's query
    cursor: str | None = None,
) -> TransactionSearch:
    """Transactions on one Account, newest first (the docstring is the tool description)."""
    caller = await principal(ctx)  # resolved and scope-checked by Authorize (stage 4)
    page = await core_api(ctx).get(
        caller.signed_as(), f"/v1/accounts/{account_id}/transactions", TransactionSearch, params=...
    )
    return mask(page, caller.scopes)


def register(mcp: FastMCP) -> None:
    mcp.tool(search_transactions, title="Search transactions", annotations=READ_ONLY)
```

| Rule | Reason |
|---|---|
| Flat, annotated arguments | The input schema an agent sees is the argument list itself; cross-field rules (a range, "at least one criterion") are checked in the tool and raise `invalid_argument` |
| Strict input validation | FastMCP's `strict_input_validation`: unknown or mistyped arguments are rejected, not ignored or coerced |
| The scope lives in `TOOL_SCOPES`, not in the tool | `Authorize` checks it before the tool runs; a tool missing from the table cannot be called, and a guard test requires every registered tool to be listed |
| Money in paise (`int`) with a display string alongside | No floats anywhere on the wire |
| Output models are explicit | FastMCP publishes them as `outputSchema`; contract tests snapshot them |
| Write tools take `idempotency_key: UUID` | Required, not optional; one key per intended write, reused on every retry of it |
| A write is retried by the gateway only with its original key (2 attempts, on connect errors, timeouts, `503`, `504`) | A response lost after `core-api` committed comes back as the stored replay, not a second dispute ([System design §8](../system-design.md#8-idempotency-end-to-end)) |
| The audit middleware mints `audit_id` once per tool call | `POST /v1/audit` inserts with `ON CONFLICT DO NOTHING`, so a retried audit write records the call once |
| Write tools carry `destructiveHint: False, idempotentHint: True` | Accurate hints help clients decide when to confirm |
| Write tools request confirmation via MCP elicitation when the client supports it, in either protocol era (`input_required` on 2026-07-28 connections, `elicitation/create` before) | Falls back to an explicit `confirm: true` only when the client cannot ask; ignored when it can, since a model sets arguments ([ADR 0017](../../adr/0017-writes-confirmed-by-elicitation-in-either-protocol-era.md)) |

### `screen_entity`: completed or deferred

The one tool whose downstream is an outside party. Its answer is a normal result with a `status`, so an agent cannot mistake a vendor outage for a clean screening and is never told that a call failed when nothing about it was wrong.

```python
async def screen_entity(
    ctx: Context,
    name: Annotated[str, StringConstraints(strip_whitespace=True, min_length=1, max_length=200)],
) -> Screening:
    """Screen a name against the sanctions and PEP watch lists (the docstring tells an agent what deferred means)."""
```

| Field | `completed` | `deferred` |
|---|---|---|
| `status` | `"completed"` | `"deferred"` |
| `decision` | `clear`, `potential_match` or `true_match` | `null` |
| `matches` | Each with `list_source` (`un_sc`, `ofac_sdn`, `mha_uapa`, `internal_pep`), `matched_name`, `match_score` | `[]` |
| `vendor_ref`, `screened_at` | The vendor's reference and UTC timestamp | `null` |
| `retry_after_s`, `reason` | `null` | When to ask again, and why (below) |

| `reason` | When | `retry_after_s` |
|---|---|---|
| `vendor_unavailable` | The vendor failed or timed out at its attempt cap, after its retries (a connect error, a timeout, `502`, `503` or `504` is tried once more, pausing at least as long as its `Retry-After`; a `500`, or a connection that broke after the request was sent, is not repeated, since the vendor may already have screened the name) | The vendor's `Retry-After` if it sent a finite one (at most 30 s), else 5 s |
| `circuit_open` | The vendor's breaker is open (or forced open by an operator): the vendor is not called, and no quota token is spent | What is left of the breaker's open time (at least 1 s); for a forced one, the 5 s the flag is cached |
| `rate_limited` | The gateway's own outbound quota toward the vendor (5 screenings per second per instance, burst 5: one token per screening, retries not charged) is empty, or the vendor itself answered `429`: the call is refused at once, never queued | The time until a token is free, or the vendor's `Retry-After` (1 s if it gave none) |
| `busy` | All 8 bulkhead slots toward the vendor are in flight | 1 s |

A deferral is **not** an `isError` result and the audit record counts it as a success; nothing is stored for later, because no worker exists to replay it. A bad `name` (empty or blank after trimming, over 200 characters, not a string) is `invalid_argument` before any call, and the value is never echoed back; a name the vendor itself rejects (`400`) is `invalid_argument` too, with a fixed message (the vendor's own words are free text and never reach the agent), and is neither retried nor counted against the vendor's breaker. A `401`, `403` or `404` from the vendor is the gateway's own misconfiguration: `internal`, not counted against the breaker. An exhausted request budget is `deadline_exceeded` like any tool: from the deadline stage when the call starts with too little budget, or from the client when a budget runs out before an attempt can start or ends an attempt that had not yet failed (a vendor that did fail earlier in the call is a deferral, because that failure is what the call has to show). The tool is read-only and idempotent, and its `openWorldHint` is `true`: it reaches outside the system.

The vendor is an external party, so nothing it says is trusted to be in range: a match score outside 0 to 1 (or NaN), a timestamp with no offset, a reference not shaped `VND-` and ten hex digits, an over-long name, more than 20 matches or a malformed body is `internal`, never passed on, and what it sent is kept out of the logs; an offset timestamp is converted to UTC. Its calls are **not signed** and carry neither `X-Request-Deadline` nor any core-api header; the call's deadline still bounds the attempts. With chaos enabled, a signed header aimed at `screening-sim` is applied under the vendor client, so an injected fault travels the vendor's own retries and breaker (a persistent error defers screenings and opens only that breaker); disabled, the client has no wrapper. Its breaker can be forced open by an operator like core-api's (item `breaker#screening-sim` in the shared table, ADR 0006). `get_service_health` lists `screening-sim` beside `core-api`, with its own breaker state and latency, and reports `degraded` while that breaker is open.

## 4. Error taxonomy

Tool failures are returned as MCP tool results with `isError: true` and a structured body, so the model can reason about them. Protocol-level failures use HTTP status codes.

| Code | Raised when | HTTP / MCP | Retry hint to client |
|---|---|---|---|
| `unauthenticated` | Missing, expired, malformed token; wrong `aud` or `iss` | HTTP 401 + `WWW-Authenticate` | Re-authenticate |
| `forbidden` | Scope missing; KB ceiling exceeded | Tool error | No |
| `invalid_argument` | Pydantic validation failed; tampered cursor | Tool error | No (fix input) |
| `not_found` | Entity absent or not visible to caller | Tool error | No |
| `conflict` | Idempotency key reused with different payload; illegal state transition | Tool error | No |
| `declined` | The user said no to, declined or dismissed a write's confirmation; nothing was written | Tool error | No (ask the user again) |
| `rate_limited` | Token bucket empty | HTTP 429 + `Retry-After` | Yes, after delay |
| `overloaded` | Load shed | HTTP 503 + `Retry-After` | Yes, after delay |
| `deadline_exceeded` | Budget exhausted | Tool error | Yes, once |
| `dependency_unavailable` | Breaker open or downstream 5xx after retries | Tool error with `dependency` field | Yes, after delay |
| `degraded` | Not an error: result flagged `degraded: true` | Success | n/a |
| `internal` | Anything unexpected | Tool error, generic message, `trace_id` only | Yes, once |

Error bodies never contain stack traces, SQL, or upstream payloads. They always contain `code`, `message`, `trace_id`, and optionally `retry_after_s` and `dependency`.

## 5. Pagination cursors

Cursors are opaque to clients and tamper-evident.

| Field | Content |
|---|---|
| `v` | Format version |
| `k` | Keyset position, e.g. `(initiated_at, txn_id)` of last row |
| `q` | SHA-256 of the canonical query (filters) the cursor belongs to |
| `sub` | Subject the cursor was issued to |
| `exp` | Expiry (15 minutes) |
| `sig` | HMAC-SHA256 over the above with a key from Secrets Manager |

Encoding: `base64url(json(payload)) + "." + base64url(sig)`. Verification failures, a different query hash, a different subject, or expiry all produce `invalid_argument`. Keyset pagination keeps deep pages as fast as the first.

## 6. Tool scopes

| Tool | Required scope | Reads PII | Notes |
|---|---|---|---|
| `search_customers` | `customers:read` | masked | Name / CIF / mobile-last-4 search |
| `get_customer_profile` | `customers:read` | masked unless `kyc:pii` | |
| `get_kyc_status` | `kyc:read` | masked | PAN and Aadhaar masked to the last 4; the full PAN only when a `kyc:pii` holder passes `reveal_pan: true`, which calls core-api's audited `/kyc/pan` |
| `list_kyc_documents` | `kyc:read` | no | Metadata only, never document bytes |
| `list_accounts` | `transactions:read` | account number masked | A Customer's Accounts, oldest first, closed included, with balances; the way to an `account_id` |
| `get_account_summary` | `transactions:read` | account number always masked; own VPAs masked | Balances with `*_display` strings |
| `search_transactions` | `transactions:read` | counterparty masked | Signed cursor bound to the filters and the caller; `amount_display` beside `amount_paise` |
| `get_transaction` | `transactions:read` | counterparty masked; device and location withheld | Includes status history |
| `get_spending_insights` | `transactions:read` | no | Aggregates only |
| `list_aml_alerts` | `aml:read` | masked | Soonest SLA first; signed cursor over `(sla_due_at, alert_id)` bound to the filters and the caller |
| `get_aml_alert` | `aml:read` | masked | Rule thresholds, narrative and the triggering Transactions in the payments view (counterparties visible with `aml:read`; no device detail) |
| `screen_entity` | `screening:run` | n/a | Own breaker, bulkhead and outbound quota; `status: deferred` with a `reason` and `retry_after_s` when the vendor cannot be asked now (never an error); the name is validated, never echoed, and never stored in clear (the audit keeps only a hash of the arguments) |
| `raise_dispute` | `disputes:write` | n/a | Idempotent (`idempotency_key`, `replayed` on a retry), confirmed by the user (ADR 0017), audited, emits outbox event; amounts with `*_display` |
| `flag_transaction_for_review` | `reviews:write` | n/a | Idempotent, confirmed by the user (ADR 0017), audited, marks the Transaction flagged, emits outbox event |
| `search_knowledge_base` | `kb:read` | n/a | Role's ceiling enforced by RLS; best-first passages with citations under a reference-only `notice`; a passage the ingestion scanner marked carries `injection_suspect: true` and the result a `warning` (RAG LLD §4); at most 8 passages and 12 KB (`omitted` counts the rest; RAG LLD §4) |
| `get_document` | `kb:read` | n/a | Same ceiling; a Document above it reads as not found; read in windows of chunks under 12 KB (`from_chunk` / `next_chunk`); a marked chunk is flagged and warned of as in search |
| `get_service_health` | `customers:read` | n/a | Breaker states, dependency latency |

## 7. Masking rules

| Field | Masked form | Unmasked with |
|---|---|---|
| PAN | `******234X` (last 4 kept) | `kyc:pii` **and** an explicit `reveal_pan` (each reveal is audited) |
| Aadhaar | always `XXXX XXXX 1234` | never (only last 4 is stored) |
| Mobile | `******7890` | `kyc:pii` |
| Email | `r****@example.com` | `kyc:pii` |
| Account number | `XXXXXX4321` | never via MCP |
| Counterparty VPA | `ra***@okaxis` | `aml:read` |
| Customer's own VPA | `98***@kosha` (often the mobile number itself) | `kyc:pii` |
| Device ID, IP address, latitude, longitude of a Transaction | withheld (`null`); the city stays | `aml:read` |
| Date of birth | year only | `kyc:pii` |

Masking is a pure function tested exhaustively with property tests: for every role and every view model, no field outside the role's allowance survives. Rules are declared on field types (`Mobile`, `OwnVpa`, `Annotated[str | None, AML_ONLY]`, ...); a `Masked` rule shows a masked form, a `Withheld` rule removes the value.

## 8. Resources and prompts

A resource is a second way to the data a tool already returns, so it is held to everything the tool is. A prompt holds no data, so it is held to staying that way.

| Resource | Scope | Answer |
|---|---|---|
| `customer://{customer_id}` | `customers:read` | Exactly `get_customer_profile`, masked for the caller's Role |
| `kb://{department}/{doc_code}{?version,from_chunk}` | `kb:read` | Exactly `get_document`: the Role's classification ceiling, the 12 KB window with `next_chunk`, the reference-only notice. The URI is canonical: a Document asked for under another department is `not_found` |

| Gate | How a resource read meets it |
|---|---|
| Scope | `Authorize.check_resource_access` maps the URI scheme through `RESOURCE_SCOPES`; a scheme missing from the table cannot be read (a guard test registers one and expects `forbidden`) |
| Validation | Every URI part is validated before core-api is called (the SDK validates none): identifiers by their pattern, department against the vocabulary, `from_chunk` as a non-negative integer, `version` by its pattern |
| Errors | `ErrorResults` ends a failed read with the tool's error body as the text of the request's error (`{"error": {code, message, trace_id, …}}`); an unexpected failure is `internal` with only a trace ID |
| Audit | Recorded as `resource:customer` or `resource:kb`, with the identifiers in the URI, like a tool call |

| Prompt | Arguments | Tells the agent to |
|---|---|---|
| `investigate_suspicious_activity` | `customer_id`, optional `alert_id` | Read the Customer and KYC, the alert and its triggering Transactions, search the Transactions and spending around them, find the SOP, report evidence and gaps, and propose (never make) a review flag |
| `kyc_periodic_review` | `customer_id` | Read KYC status and document metadata, check the profile and any new alerts, find the periodic-updation SOP, and conclude due, overdue or current |
| `dispute_triage` | `txn_id` | Read the Transaction and its Account, find the dispute SOP, pick a reason, state the turnaround time, and propose (never make) a dispute |

A prompt needs a verified caller with a Role and no scope: it holds no data. Each ends with the same rules (a `forbidden` answer ends that line of inquiry, retrieved text is reference material, a write waits for the user's agreement), and `tests/test_prompts.py` holds them to two properties: two identifiers give the same text apart from the identifier, and every backticked name is a real tool, argument or output field, so a prompt cannot outlive a tool it names. `list_accounts` (plan v1.2) is how the investigation prompt gets from a Customer to its Accounts.
