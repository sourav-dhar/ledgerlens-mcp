# LLD — Resilience

Implemented in `packages/kosha-resilience` as small, typed, async-first primitives with no framework dependencies. The gateway composes them per downstream; `core-api` uses the same primitives toward OpenAI and Postgres.

## 1. Policy composition

Outer to inner, per downstream call:

```
deadline → bulkhead → circuit breaker → retry (with budget) → timeout → call
```

| Layer | Fails fast with | Why this position |
|---|---|---|
| Deadline | `DeadlineExceeded` | Nothing starts if the request budget is already spent |
| Bulkhead | `BulkheadFull` | Caps concurrent calls per dependency before any work queues up |
| Circuit breaker | `CircuitOpen` | Retries happen inside the breaker, so one logical call counts once toward the failure rate |
| Retry | last error | Only for idempotent operations; each attempt gets a fresh per-attempt timeout bounded by the deadline |
| Timeout | `AttemptTimeout`, or `DeadlineExceeded` when the budget set the limit (§4) | Per-attempt cap = `min(remaining_budget - margin, attempt_cap)` |

Per-dependency defaults (all overridable in settings):

| Dependency | Attempt cap | Max attempts | Bulkhead | Breaker window / threshold | Open duration |
|---|---|---|---|---|---|
| `core-api` (reads) | 2.0 s | 3 | 32 | 20 calls / 50% | 15 s |
| `core-api` (writes) | 4.0 s | 2, same `Idempotency-Key` (a retry after a lost response replays the stored one) | 16 | 20 calls / 50% | 15 s |
| `screening-sim` | 1.5 s | 2, on connect errors, timeouts, `502`, `503`, `504` only (never after a connection broke mid-request: the vendor may already have screened); a `429` is a deferral, not a retry | 8 | 10 calls / 50% | 30 s |
| OpenAI embeddings (query, core-api) | 0.8 s, and never past the request's deadline less 1 s kept for the search | 1 (a 429's `Retry-After` is not waited out: the search degrades instead) | 8 | 10 calls / 50% | 30 s |
| OpenAI embeddings (chunks, ingest worker) | 10 s | 2 | 4 | 10 calls / 50% | 30 s |
| PostgreSQL | statement timeout 3 s, pool wait 0.5 s | 1 | pool max 2 | n/a | n/a |

## 2. Deadline propagation

```mermaid
sequenceDiagram
    autonumber
    participant A as Agent
    participant G as mcp-gateway
    participant C as core-api
    participant O as OpenAI
    participant P as PostgreSQL

    A->>G: tools/call (budget 8 s for search_knowledge_base)
    Note over G: deadline = now + 8 s
    G->>C: X-Request-Deadline: deadline - 150 ms
    Note over C: remaining = 7.7 s
    C->>O: timeout = min(7.7 s - 100 ms, 2 s) = 2 s
    O-->>C: vector (1.1 s)
    Note over C: remaining = 6.5 s
    C->>P: SET LOCAL statement_timeout = min(6.5 s - 100 ms, 3 s)
    P-->>C: rows (80 ms)
    C-->>G: 200 (elapsed 1.3 s)
    G-->>A: result
```

*Notice: each hop subtracts a safety margin, so the caller always gets a well-formed error before its own timeout fires.*

The deadline is an absolute UTC timestamp (not a duration), so clock time spent in queues and network counts against it. Margins absorb serialisation and network time.

On the wire it is `X-Request-Deadline`: a plain integer count of epoch milliseconds, already reduced by the hop margin. The header comes from the network, so anything else (missing, empty, non-digits, zero, more than 16 digits) means no deadline and never fails the request. A spent budget, or one smaller than the margin, starts nothing: `DeadlineExceeded` (`kosha_resilience.deadline`).

**The budget chain across the two hops.** The gateway sends its deadline less 150 ms. `core-api` keeps a further 100 ms for the response to travel home and refuses only when nothing is left after it (remaining at most 100 ms); otherwise the transaction's `statement_timeout` is `min(remaining - 100 ms, 3 s)`, measured once a connection is in hand ([core-api LLD §2a](core-api.md)). So an attempt that starts with less than 150 + 100 = 250 ms left would reach `core-api` already refused, and the gateway must not start one. It is enforced by a start floor (`START_FLOOR_S`, 250 ms), checked before the policy and again at the start of every attempt, so the gateway does not send a request it knows core-api will refuse, and such a refusal is not an outcome in core-api's breaker (a test holds the gateway's 100 ms to core-api's own margin). The same floor plus 200 ms to do the work in gives the 0.45 s minimum at the start of a call (§7). A short budget also leaves core-api only a short statement timeout, so a healthy query can end as a 504 or a timeout that the budget caused. Those are no outcome of the dependency (§4), unless an earlier attempt of the same call failed, in which case that failure is what the call shows (§3): the retrier raises `DeadlineExceeded` for an attempt whose time limit came from the budget and not from the attempt cap, and the core-api client treats a 504 to an attempt with less than the smaller of its cap and core-api's own 3 s statement cap left after both margins the same way. Only the time a request takes to arrive is not covered: it moves core-api's real edge to 250 ms plus transit.

## 3. Retry with full jitter and a budget

Delay before attempt `n` (n ≥ 1):

```
delay_n = random_uniform(0, min(cap, base * 2^n))
base = 100 ms, cap = 2 s
```

Full jitter (AWS Architecture Blog, "Exponential Backoff and Jitter") spreads retries evenly and avoids synchronised retry storms.

| Rule | Detail |
|---|---|
| Retryable | Connect errors, timeouts, `502`/`503`/`504`, `429` honouring `Retry-After` |
| Never retried | `4xx` other than `429`; any write without an idempotency key. A write is retried only with its original key, never a new one |
| Retry budget | Token bucket per dependency: each success deposits 0.1 token, each retry withdraws 1. Empty budget means no retry; retries can add at most ~10% load. Counted in whole units (`successes_per_retry = 10`) because ten additions of `0.1` do not sum to `1.0` in floating point. The LLD gave no starting balance and without one a cold instance could never retry, so a fresh budget holds 3 retries and banks at most 10. A skipped retry spends nothing |
| Deadline aware | A retry is skipped, and its pause not slept, if `delay + attempt_cap` would exceed the remaining budget. `Retry-After` is a floor under the jittered delay: the pause is the larger of the two. If a retry that did start is then ended by the budget (its limit shorter than the attempt cap), what is raised and recorded is the failure the retry followed, never the retry's own `DeadlineExceeded`: an attempt that never got the time to tell us anything must not erase one that did |

## 4. Circuit breaker

```mermaid
stateDiagram-v2
    [*] --> closed
    closed --> open: failure rate >= threshold over sliding window (min calls reached)
    open --> half_open: open duration elapsed
    half_open --> closed: probe calls succeed (3 of 3)
    half_open --> open: any probe fails
    closed --> forced_open: DynamoDB override set
    open --> forced_open: DynamoDB override set
    half_open --> forced_open: DynamoDB override set
    forced_open --> closed: override cleared
```

*Notice: `forced_open` is the fleet-wide escape hatch; normal transitions are per Lambda instance and need no network call.*

| Aspect | Design |
|---|---|
| Window | Count-based sliding window of the last N outcomes. Only a full window is judged (minimum calls = N), so a quiet instance does not trip on its first few failures |
| What counts | The caller classifies each exception (`is_failure`); an error that is not a failure, such as a `4xx`, is recorded as a healthy answer. The policy places retries inside the breaker, so one logical call is one outcome however many attempts it took. A `DeadlineExceeded` raised inside the call (the budget ran out: too little was left to start an attempt, or an attempt's limit was set by the budget and it did not finish) is no outcome at all, unless an earlier attempt of the same call failed, in which case that failure is what is raised and recorded (§3). A call that is cancelled (a caller's timeout, a shutdown) is no outcome either: not recorded, and a probe slot it took is given back while the breaker is still in the half-open episode that admitted it. An `AttemptTimeout` is different: the dependency was asked and given the attempt cap, and did not answer in time, which is a failure. But an attempt whose time limit was set by the caller's budget (less than the cap) that does not finish is `DeadlineExceeded`, not `AttemptTimeout`: a caller choosing a short budget must not be able to make a healthy dependency look slow and open its breaker for everyone |
| Counted as failure | Timeouts, connection errors, `5xx`; not `4xx` |
| Half-open | Admits a limited number of probe calls (3 in flight at a time, not 3 in total); other calls fail fast. All three must succeed to close it (a fresh window follows); one failure reopens it for a full open duration. Every outcome carries the epoch of the state it was admitted in, so a slow probe that answers after the breaker moved on is ignored |
| State scope | In memory, per Lambda execution environment |
| Override | Item `breaker#<dependency>` in DynamoDB, read at most every 5 s (cached). The package takes an injected `async () -> bool` source; the DynamoDB adapter is wiring. A source that cannot be read is ignored in both directions: it neither forces the breaker open nor lifts a force already in effect |
| Observability | State changes emit a log event and a `breaker_state` gauge (0 closed, 1 half-open, 2 open, 3 forced) |

Trade-off: with N warm instances, each instance discovers an outage on its own (up to N × min-calls failures). This is acceptable at demo scale and is recorded in an ADR; the override covers incidents an operator already knows about.

## 5. Bulkhead

A counter per dependency with a non-blocking acquire: it refuses at once (the 0 ms end of the 0–50 ms the first draft allowed; a wait can be added if a measurement asks for it), and the slot returns however the call ends, cancellation included. A full bulkhead fails fast with `overloaded` instead of queueing. Lambda reserved concurrency is the outer bulkhead: `core-api` reserved concurrency × pool max (2) stays below `max_connections` on `db.t4g.micro`.

## 6. Rate limiting, in layers

Each layer stops a different kind of excess, so no single one has to be perfect ([ADR 0015](../../adr/0015-layered-rate-limits-weighted-and-fail-soft.md)). Outside in:

| # | Layer | Where | Keyed on | Limit (defaults) | When exceeded | Phase |
|---|---|---|---|---|---|---|
| 1 | Flood guard | API Gateway HTTP API stage and route throttling | Aggregate | 50 req/s steady, burst 100 | `429` from API Gateway, before any Lambda runs | P6 |
| 2 | Per-IP guard (optional) | AWS WAF rate-based rule on CloudFront (`us-east-1`) | Source IP | 300 req per 5 min | `429` at the edge | P6, if the plan's service list allows it |
| 3 | Fair share per principal | Gateway, **after** JWT validation | `(client_id, sub)` | 60 tokens/min, burst 20 | `429` + `Retry-After` | P3 |
| 4 | Ceiling per client | Gateway, same request | `client_id` | 300 tokens/min, burst 100 | `429` + `Retry-After` | P3 |
| 5 | Cost weights | Gateway | Tool | Tokens per call, below | Fewer calls per minute for costly tools | P3 |
| 6 | Outbound quotas | Client side, per downstream | Dependency | OpenAI: the account's RPM/TPM and a daily spend cap; `screening-sim`: 5 screenings per second per instance, burst 5 (an in-memory token bucket, one token per screening, retries not charged, returned only if no attempt reached the vendor: a screening the vendor was asked keeps its token, so a short caller budget cannot lift the quota; an open breaker is answered before the bucket is asked) | Degrade (`full_text`, `deferred` with `reason: rate_limited` and the wait for a token); never queue | `screening-sim` ✅ (P4); OpenAI ✅ (P5: `kosha-embeddings`; each instance's limiter holds the account's whole RPM and TPM, so it stops one runaway instance, while across instances OpenAI's own 429 is the guard; the daily token cap is shared in `ops.embedding_spend`, raised only through a `SECURITY DEFINER` function; an open breaker is answered before the cap or the limiter is asked, and a call that reached no attempt gives its token back) |
| 7 | Concurrency ceilings | Lambda reserved concurrency; SQS event-source maximum concurrency | Function | Gateway 20; `core-api` 10; each worker 2 | Throttled invocations; SQS keeps the backlog | P6 |
| 8 | Connection budget | `core-api` pool, `statement_timeout` | Instance | 2 connections; 3 s per statement | `503` / `504` (built in P2) | ✅ |

Layer 3 is keyed on the verified identity, never on a claim the gateway has not checked, so a forged token cannot drain someone else's bucket; layers 1 and 2 absorb anonymous floods before authentication costs anything. Layer 4 stops a runaway fleet of agents that share one OAuth client from starving everyone else.

**Tool weights** (tokens taken per call):

| Weight | Tools | Why |
|---|---|---|
| 1 | `get_customer_profile`, `get_kyc_status`, `list_kyc_documents`, `list_accounts`, `get_account_summary`, `get_transaction`, `get_aml_alert`, `get_document`, `get_service_health` | One indexed lookup |
| 2 | `search_customers`, `search_transactions`, `get_spending_insights`, `list_aml_alerts` | Scans a range or aggregates |
| 3 | `search_knowledge_base`, `screen_entity` | Paid or rate-limited downstream (OpenAI, the screening vendor) |
| 5 | `raise_dispute`, `flag_transaction_for_review` | Writes: a confused agent should hit the wall after a dozen, not a thousand |

**Algorithm:** a token bucket per key in DynamoDB, one item each: `pk = "rl#p#<client_id>#<sub>"` or `"rl#c#<client_id>"`, attributes `tokens`, `updated_at` (epoch ms) and a TTL one hour after last use. Both buckets are updated in parallel; the request proceeds only if both had enough tokens.

```python
# Pseudocode: optimistic refill-and-take with a conditional write, per bucket
item = get(pk) or {"tokens": capacity, "updated_at": now}
refilled = min(capacity, item.tokens + (now - item.updated_at) / 1000 * rate)
if refilled < weight:
    raise RateLimited(retry_after=(weight - refilled) / rate)
update(
    pk,
    SET tokens = :new, updated_at = :now, expires_at = :ttl,
    ConditionExpression = "attribute_not_exists(pk) OR updated_at = :seen",
    values = {":new": refilled - weight, ":now": now, ":seen": item.updated_at},
)
# ConditionalCheckFailed -> re-read and retry (max 3)
```

| Decision | Choice |
|---|---|
| Consistency | Conditional write on `updated_at`: compare-and-set without transactions |
| Contention | Max 3 compare-and-set retries; per-principal keys are rarely hot |
| Response | HTTP `429` before MCP dispatch, with `Retry-After` and the IETF `RateLimit-Policy` / `RateLimit` fields; the JSON body carries `retry_after_s` for agents that read only the payload |
| **DynamoDB unavailable** | **Fail soft**, not open: each instance falls back to an in-memory bucket with the same parameters. With reserved concurrency 20, the worst case is 20× the limit for the duration of the outage, bounded and metered, instead of unlimited. A metric and an alarm fire |
| Clock | Lambda clocks are NTP-synchronised; the bucket tolerates small skew because refill is clamped to capacity |
| Both buckets | Charged in parallel, each with its own compare-and-set loop. If one refuses (or the store fails) after the other was charged, the charged one is refunded, so a refused call costs the caller nothing; a refund that cannot be written errs on the safe side (the caller keeps fewer tokens) |
| Pricing the call | The gateway reads the JSON-RPC body: a `tools/call` costs its tool's weight, any other authenticated request 1 token, a batch the sum. Bodies over 1 MiB are refused with `413` before they are buffered |
| Headers | `RateLimit-Policy: "principal";q=60;w=60, "client";q=300;w=60`, and `RateLimit: "<tighter bucket>";r=<tokens left>;t=<seconds to full>` on every answer, `429` or not |

## 7. Load shedding

| Signal | Threshold | Response |
|---|---|---|
| In-flight requests per instance | >= `MAX_IN_FLIGHT` (default 64), counting MCP requests only | `503` + `Retry-After: 1` (**built in P3**). On Lambda an environment serves one request at a time, so there this guards a stuck instance and local or container runs; reserved concurrency (layer 7) does the shedding |
| Remaining budget at tool start | < 0.45 s (the 250 ms two-hop floor above, plus room for the call to be worth making) | `deadline_exceeded` without calling downstream (**built in P4**, with the deadline stage) |
| Breaker open for the tool's only dependency | open | `dependency_unavailable` immediately (**built in P4**) |

## 8. Degradation matrix

| Dependency down | Affected tools | Behaviour | Signal to client |
|---|---|---|---|
| OpenAI | `search_knowledge_base` | Full-text-only ranking: an open breaker, a spent per-minute quota or daily cap, a budget too short to call, or a failed call (**built in P5**) | `degraded: true`, `degraded_reason: "embeddings_unavailable"`, `retrieval: "full_text"`; never `isError` |
| `screening-sim` | `screen_entity` | No synchronous result, and nothing recorded for later (no worker exists to replay it). Deferred when the breaker is open, the outbound quota is empty, the bulkhead is full, or the vendor fails or times out at its attempt cap after its retries; a rejected name (`400`) is `invalid_argument` and never counts against the breaker | `status: "deferred"` with `reason` (`vendor_unavailable`, `circuit_open`, `rate_limited`, `busy`) and `retry_after_s`; a normal result, never `isError` (**built in P4**) |
| DynamoDB | all | Rate limiting falls back to per-instance buckets (fail soft); breaker overrides ignored | Metric + alarm only |
| SQS | `raise_dispute`, `flag_transaction_for_review` | Unaffected: events stay in `ops.outbox` until SQS recovers | none |
| PostgreSQL | all data tools | `dependency_unavailable` after breaker opens | Error with `retry_after_s` |
| `core-api` | all data tools | Breaker opens; `get_service_health` still answers from gateway state | Error with `dependency: "core-api"` |
| Cognito JWKS | all | Cached keys used until expiry (10 min + grace) | none while cache valid |

## 9. Chaos header

Fault injection for demos and resilience tests. It is off by default, and off means absent: unless `CHAOS_ENABLED=true` the gateway builds no chaos stage and its clients carry no chaos wrapper, so production has no code path that reads the header.

```
X-Kosha-Chaos: v1;client=ops-runner;target=screening-sim;fault=latency;ms=2500;p=0.5;exp=1767225600;sig=<base64url>
```

| Field | Meaning |
|---|---|
| `client` | The OAuth `client_id` the header was minted for. It must equal the verified caller's, so a header lifted from one operator's request is useless in another's |
| `target` | `core-api` or `screening-sim`. `openai` and `postgres` are dependencies of core-api, not of the gateway: a header aimed at them is ignored |
| `fault` | `latency`, `error` (returns 503), `timeout` (hang past attempt cap), `reset` (connection error), `lost` (see below) |
| `ms` | Added latency for `latency`, 0 to 60000; optional, default 0 |
| `p` | Probability **per downstream attempt**, 0 to 1; optional, default 1 |
| `exp` | Unix expiry; in the future and at most 15 minutes ahead. There is no allowance for clock skew, so signing tooling should mint at most 14 minutes ahead |
| `sig` | HMAC-SHA256 over the header without the final `;sig=...`, base64url without padding, keyed by `CHAOS_KEY` (Secrets Manager), compared in constant time. The key is the whole value of the setting, at least 32 bytes: an empty, comma-only or short `CHAOS_KEY` stops the gateway starting (as an empty `INTERNAL_SIGNING_KEY` already fails at its first signature), so leave it unset rather than empty |

**Who may use it.** There is no operator Role (plan §4 and ADR 0016 stay as they are). "Operator" means the verified OAuth `client_id` of the call is listed in `CHAOS_OPERATOR_CLIENTS` (comma-separated, empty by default) **and** the caller is that client itself (`sub` equals `client_id`, which is what a client-credentials token carries). Such a client also needs a `MACHINE_CLIENT_ROLES` entry, because a client-credentials token carries no group and `Authorize` refuses every call without a Role before the chaos stage is reached. Only client-credentials clients belong on the list: any user in the pool can sign in through a human-facing client, so listing one would make every one of its users an operator. A call also needs the signing key and the switch, none of which a Staff Role grants.

**What each fault does**, applied to one downstream attempt by a transport wrapper under that downstream's HTTP client, so the failure travels the same retry policy, breaker and error mapping a real one would:

| Fault | The attempt |
|---|---|
| `latency` | waits `ms`, then goes through normally |
| `error` | is answered `503` with `Retry-After: 1` and core-api's error body (`{"error": {"code": "unavailable", "message": "injected by chaos"}}`); the downstream is not asked |
| `timeout` | hangs until the caller's attempt cap cancels it; the downstream is not asked |
| `reset` | fails with a connection error before the request is sent |
| `lost` | **is delivered and committed by the downstream, then its answer is discarded** and the caller sees a read timeout |

`latency` with `ms` at or above the attempt cap behaves like `timeout`: the cap cancels the attempt before the wait ends.

`lost` makes the hardest write failure reproducible: a response lost after the commit. With it, the retry carries the original `Idempotency-Key`, core-api replays the stored response, and the caller sees one Dispute with `replayed: true`. None of the other faults can show this, because none lets the write commit; the P3 exit run could only argue it.

**Blast radius.** A fault aimed at `core-api` is injected under the core-api client, which shares one breaker for reads, writes and the audit write; one aimed at `screening-sim` is injected under the screening client, whose own breaker a persistent fault opens for the instance (every `screen_entity` is then `deferred`, `circuit_open`), leaving core-api's untouched. A persistent fault therefore opens that instance's breaker for everyone it serves, and while it is open other callers' calls are refused and their audit writes fail too, so they go unaudited and are only logged (security LLD §5). That is what a real outage does; the difference is that an operator can now cause one, which is why the switch is off by default and the list is short.

**Traces.** Every honoured header logs one `WARNING` line, `chaos fault armed`, with `client_id`, `sub`, the tool, `target`, `fault`, `ms`, `p` and `exp`; never the key or the signature.

**What is ignored.** When chaos is enabled, a header is ignored, and the call proceeds exactly as without it, when no `CHAOS_KEY` is set, the caller is not on the operator list or is a person behind a listed client, the signature does not verify, the version is not `v1`, the header was minted for another client, its `exp` is already past or more than 15 minutes ahead, the target or fault is unknown, or a number does not parse (an `exp` or `ms` longer than 20 digits is refused unread). Each refusal is logged at `WARNING` with a reason code (`no_key`, `not_operator`, `not_machine_client`, `client_mismatch`, `malformed`, `bad_signature`, `unsupported_version`, `expired`, `too_far_ahead`, `unknown_target`, `unknown_fault`, `bad_number`) and the client, subject and tool; never the key, the signature or the header. Any unexpected failure while reading a header is logged as `malformed`: a chaos header can never fail a call. A gateway with chaos disabled is silent by design: it has no chaos stage, so it neither honours nor notes a header. The attempt is not in the audit record, which has a fixed set of fields and no free-form place for it; that schema is core-api's and stays as it is. `screening-sim` additionally exposes its own knobs (`/admin/chaos`) for scenarios that must not depend on the gateway.

**The simulator's own knobs.** `screening-sim` additionally exposes its own knobs (`/admin/chaos`) for local runs and scenarios that must not depend on the gateway; they are never mounted on Lambda, so deployed drills use this header ([screening-sim LLD](screening-sim.md)).

## 10. Self-healing

Every failure the system expects has four answers: how it is **detected**, how the damage is **contained**, how it **recovers** without a person, and how recovery is **verified**. Where recovery cannot be automatic safely (money, data), detection pages a person and the runbook is named instead.

```mermaid
flowchart LR
    detect["Detect<br/>health checks, breaker windows,<br/>alarms, synthetic probes"] --> contain["Contain<br/>open the breaker, shed load,<br/>degrade, park the message"]
    contain --> recover["Recover<br/>half-open probes, retries,<br/>replacement, rollback, redrive"]
    recover --> verify["Verify<br/>gauge back to normal,<br/>probe green, lag drained"]
    verify -.->|"still failing"| detect
```

*Notice: containment always comes before recovery, so a failing dependency costs fast, well-formed errors rather than piled-up timeouts while it heals.*

| Failure | Detect | Contain | Recover (automatic unless noted) | Verify | Phase |
|---|---|---|---|---|---|
| Transient downstream error | Error on the call | Retry budget caps extra load at ~10% | Retry with full jitter, deadline-aware (§3) | Call succeeds | P4 |
| Dependency down or slow | Breaker failure rate over its window (§4) | Breaker opens; degradation matrix (§8) | Half-open probes close it | `breaker_state` back to 0 | P4 |
| Overload | In-flight count, remaining budget (§7) | Shed with `503` + `Retry-After` | Clients back off; load falls | Shed rate back to 0 | P3 |
| Lambda environment crashes, hangs or leaks | Invocation error or timeout | That invocation fails alone | Lambda discards the environment and starts a fresh one; the adapter waits on `/healthz` | Error rate normal | ✅ platform |
| Stale database connection (restart, failover, idle) | Pool `check` on checkout | The connection is discarded, not handed out | A new connection is opened | Request succeeds | ✅ P2 |
| Database behind on migrations | `/readyz` not at the shipped head | Instance reports not ready | Migration step in the deploy | `/readyz` 200 | ✅ P2 |
| Rotated database password | Authentication failure on connect | One failed connect | Re-read the secret once, bypassing its cache, then reconnect | Connect succeeds | P6 |
| Signing key rotation (ADR 0013) | Signature fails under the current key | None needed | Verifier holds `new,old` for the rotation window | Unsigned-request alarm quiet | ✅ P2 |
| Identity provider rotates keys | JWT names an unknown `kid` | Request waits on one refetch | Refetch JWKS once (rate-limited), then validate; cached keys serve during outages (10 min + grace) | Auth-failure rate normal | P3 |
| Rate-limit store (DynamoDB) down | Store errors | Per-instance buckets (fail soft, §6) | Back to shared buckets on first success | `rate_limiter_degraded` back to 0 | P3 |
| Bad deploy | Canary alarms: error rate, latency, pre-traffic hook | 10% of traffic for 5 minutes | CodeDeploy shifts the alias back | Alarms clear | P6 |
| Transient consumer error (OpenAI `429`, connection reset) | Exception in the consumer | Message returns to the queue | Visibility timeout grows with the receive count (`ChangeMessageVisibility`, exponential), so short outages retry with backoff instead of reaching the DLQ | Queue age drains | ✅ P5 (unit tests pin the visibility for each receive count; in LocalStack a refused database connection, injected twice, hides the message 1 s then 2 s at the test's scale; eight receives ride out about 45 minutes) |
| Poison message | `maxReceiveCount` exceeded | Message parked in the DLQ | **Manual**: fix, then `poe redrive` (SQS message move task) | DLQ empty | ✅ P5 (an unreadable file is parked after its eight quick receives; once fixed it is ingested and the redriven event is acknowledged) |
| Duplicate delivery | `event_id` already in `ops.processed_events` | No second effect | Acknowledge and skip | Effect applied once | ✅ P5 (an S3 event delivered again after its object changed has no effect) |
| Outbox relay crash or missed run | Outbox lag | Events wait in `ops.outbox`; nothing is lost | Next run (10 s) resumes; `SKIP LOCKED` lets runs overlap safely; EventBridge Scheduler retries a failed invocation | `outbox_lag_seconds` < 120 | P6 |
| NAT instance fails | EC2 status checks | Internet-bound calls fail; breakers open; OpenAI → full text, secrets served from cache | EC2 automatic recovery restarts the instance on healthy hardware | Breakers close | P6 |
| RDS host failure (single-AZ) | RDS event, `/readyz` 503 | Every data tool answers `dependency_unavailable` quickly (breaker) | RDS replaces the host; pools reconnect via `check` | Synthetic probe green | P6 |
| Database storage filling | Free-storage alarm | None needed | Storage autoscaling (20 → 40 GB) | Alarm clears | P6 |
| Partition runway running out | Rows in `core.transactions_default` > 0, or fewer than 3 future months | Default partition still accepts rows | Scheduled job calls `kosha.create_transaction_partitions()` daily | Runway ≥ 3 months | P6 |
| Ledger drift | Nightly `kosha_datagen.reconcile` finds a mismatch | Alarm; nothing is auto-corrected | **Manual**: money is never self-healed; investigate the entry | Reconcile clean | P6 |
| Whole stack lost | Synthetic probe red, nothing answers | n/a | **Manual**: `cdk deploy`, restore RDS to a point in time, `poe migrate` | Probe green | P6 |

**Synthetic probe.** A scheduled Lambda calls `core-api` `/readyz` and one cheap read tool through the gateway with client credentials every 5 minutes, publishing `synthetic_success`. It catches what per-request metrics cannot: a stack that is quietly receiving no traffic.

**Proving it.** Each automatic row gets a test that injects the failure (chaos header, LocalStack fault, killed container) and asserts the recovery and its signal; P4's exit criterion, "breaker lifecycle demonstrated in tests", grows to cover the rows of this table tagged P4 ([plan v1.3](../../plans/v1.3-worker-recovery-rows-follow-the-workers.md) moves the worker rows to the phases that build the workers).
