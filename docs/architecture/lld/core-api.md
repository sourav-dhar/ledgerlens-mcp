# LLD — `core-api`

`core-api` is the Core Banking API: a FastAPI service that owns every Postgres schema and all domain rules. It is only reachable from inside the VPC (the gateway and workers); it is not exposed through CloudFront.

## 1. Module structure

```
services/core-api/src/core_api/
├── app.py                 # create_app(settings) -> FastAPI; lifespan opens the pool
├── settings.py
├── deps.py                # Caller from the gateway's signed headers (ADR 0013); Database
├── errors.py              # ApiError family, database-error mapping, one error body
├── budget.py              # framework-free: the request-deadline ContextVar, the 100 ms margin, is_spent, the timeout
├── deadline.py            # X-Request-Deadline: the ASGI middleware that reads the header
├── health.py              # /healthz (liveness), /readyz (database at the shipped revision)
├── db/
│   ├── database.py        # Database: AsyncConnectionPool (min 0, max 2) + unit_of_work
│   └── rls.py             # Caller; one set_config round trip: role, read-only, timeout, context
├── schemas/               # response models: the HTTP contract, snapshot-tested
├── routers/
│   ├── customers.py       # /v1/customers, /v1/customers/{id}/accounts
│   ├── accounts.py        # /v1/accounts, /v1/accounts/{id}/transactions
│   ├── transactions.py    # /v1/transactions/{id}
│   ├── insights.py        # /v1/accounts/{id}/insights
│   ├── kyc.py             # /v1/customers/{id}/kyc
│   ├── aml.py             # /v1/aml/alerts
│   ├── disputes.py        # /v1/disputes
│   ├── reviews.py         # /v1/reviews
│   ├── kb.py              # /v1/kb/search, /v1/kb/documents/{doc_code}
│   └── audit.py           # /v1/audit
├── repositories/          # one per aggregate; SQL lives here and only here
├── services/              # use cases: DisputeService, ReviewService, LedgerService
└── migrations/            # Alembic; forward-only in production
```

Domain types (money, identifiers, statuses, state machines, validators) come from `kosha-domain`, so the gateway and `core-api` share one definition.

## 2. Layering

```mermaid
flowchart TB
    router["Router<br/>HTTP shape, Pydantic models, status codes"]
    service["Service (use case)<br/>orchestrates one business operation"]
    domain["kosha-domain<br/>state machines, money, validators (pure)"]
    repo["Repository<br/>SQL, row mapping"]
    uow["UnitOfWork<br/>transaction + RLS context"]
    pg[("PostgreSQL")]

    router --> service
    service --> domain
    service --> repo
    service --> uow
    repo --> uow
    uow --> pg
```

*Notice: only repositories contain SQL and only the unit of work opens transactions; domain code is pure and has no I/O, so it is tested without a database.*

Read-only routes call repositories directly through a read-only unit of work (`SET TRANSACTION READ ONLY`). Write routes always go through a service.

Every unit of work opens with one statement that sets, transaction-locally (`set_config(..., true)`):

| Setting | Value | Why |
|---|---|---|
| `role` | `kosha_app` | Grants, `forbid_change()` and row-level security apply even when the login role is the owner (locally, a superuser) |
| `transaction_read_only` | `on` for reads | A read route cannot write by mistake |
| `statement_timeout` | `min(remaining - 100 ms, DB_STATEMENT_TIMEOUT_MS)` with `remaining` read when this statement is built, after the connection is in hand (§2a); the 3 s cap alone when the request carries no deadline | A runaway query answers `504` instead of holding the connection, and never outlives the caller |
| `kosha.actor`, `kosha.kb_ceiling` | From the `X-Kosha-Actor` and `X-Kosha-Kb-Ceiling` headers, once their signature verifies (ADR 0013) | Audit and knowledge-base RLS; no ceiling means no KB rows |

Because each setting ends with the transaction, a pooled connection never carries one caller's identity into another's request.

### 2a. The request deadline

The gateway sends `X-Request-Deadline` (epoch milliseconds, already less its 150 ms hop margin; resilience LLD §2). `DeadlineMiddleware` (`deadline.py`) is a pure ASGI middleware, so the value reaches the handlers through a `ContextVar` and no route signature carries it:

- **Unusable or missing header:** no deadline; the request behaves exactly as without the feature. The header comes from the network and never fails a request.
- **Nothing left after the 100 ms response margin** (`remaining <= 100 ms`, `budget.is_spent`, the one definition both layers use): the middleware answers `504 deadline_exceeded` itself, before routing, authentication or the database, so a request that cannot be answered in time takes no connection. Any budget beyond the margin is admitted. The gateway sends at least about 300 ms at the start of a call (its 0.45 s minimum less its 150 ms hop margin) and does not start an attempt with 250 ms or less left, so in normal operation this refusal is for a request that was slow to arrive (resilience LLD §2).
- **Otherwise:** `unit_of_work` repeats the spent check before taking a connection, then waits for one for at most `min(DB_POOL_TIMEOUT_S, remaining - 100 ms)`; a wait the deadline cut short is `504 deadline_exceeded`, not the pool's `503`. Only once the connection is in hand does it set `statement_timeout` to `min(remaining - 100 ms, 3 s)` in whole milliseconds, floored at 1 ms (0 would disable it), in the same single `set_config` round trip. Pool wait and connect time are therefore subtracted from the budget, and the statement ends inside the deadline.
- **Probes:** `/healthz` and `/readyz` bypass the middleware, so an orchestrator is never told a healthy instance is late.

A statement the shortened timeout cancels raises `QueryCanceled`, which `from_database_error` already maps to `504 deadline_exceeded`.

## 3. Transaction boundaries

One HTTP request maps to at most one database transaction.

| Operation | Inside a single transaction |
|---|---|
| `POST /v1/disputes` | idempotency check → state-machine check on the transaction → insert `ops.disputes` → insert `ops.outbox` (`DisputeRaised`) → store idempotency response |
| `POST /v1/reviews` | idempotency check → insert `ops.transaction_reviews` → update `core.transactions.is_flagged` → insert `ops.outbox` (`TransactionFlagged`) → store idempotency response |
| `POST /v1/audit` | insert `ops.audit_log` (own short transaction; never joined with business writes) |
| Ledger posting (generator, reversals) | insert `ledger.journal_entries` → insert balanced `ledger.postings` → update `core.accounts` balances → insert `core.transaction_status_history` |

Isolation is `READ COMMITTED` with explicit row locks (`SELECT ... FOR UPDATE`) on the rows a write depends on.

## 4. Idempotency inside the transaction

```mermaid
sequenceDiagram
    autonumber
    participant G as mcp-gateway
    participant S as DisputeService
    participant P as PostgreSQL

    G->>S: raise_dispute(key, payload)
    S->>P: BEGIN
    S->>P: INSERT ops.idempotency_keys (key, scope, request_hash, status='in_progress') ON CONFLICT DO NOTHING
    alt inserted (first attempt)
        S->>P: Validate and lock transaction row
        S->>P: INSERT ops.disputes, INSERT ops.outbox
        S->>P: UPDATE ops.idempotency_keys SET status='completed', response=...
        S->>P: COMMIT
        S-->>G: 201 Created + body
    else key exists, same request_hash, completed
        S->>P: ROLLBACK
        S-->>G: 200 OK + stored response (replay)
    else key exists, different request_hash
        S->>P: ROLLBACK
        S-->>G: 409 conflict
    else key exists, in_progress (concurrent duplicate)
        S->>P: ROLLBACK
        S-->>G: 409 conflict, retry later
    end
```

*Notice: the idempotency record, the business row and the outbox event commit or roll back together, so a crash can never leave one without the others.*

`request_hash` is SHA-256 over the canonical JSON of the payload plus the actor's `sub`, so the same key sent by another caller is a conflict too. Keys are scoped by operation (`raise_dispute`, `flag_transaction`) and expire after 24 hours (cleaned by a scheduled job); an expired key may be claimed again by the same `INSERT ... ON CONFLICT DO UPDATE ... WHERE expires_at <= now()`.

A concurrent duplicate never reaches the `in_progress` branch in practice: its insert waits on the first request's uncommitted key, then finds it completed and replays it. A refused request (`400`, `404`, `409`) rolls back its key with everything else, so the client can correct the request and retry with the same key.

After the key is claimed, the Transaction is locked `FOR UPDATE`, so two writes about one Transaction run one after the other and the second sees what the first decided:

| Write | Rules |
|---|---|
| `POST /v1/disputes` | Only a debit that moved money (`kosha_domain.disputes.is_disputable`: not in flight, not declined, cancelled or expired); amount ≤ the Transaction's; no other open dispute on it; `tat_due_at` = `initiated_at` + the rail's RBI turnaround (T+1, or T+5 for ATM and cards); emits `DisputeRaised` |
| `POST /v1/reviews` | No other open review on it; sets `is_flagged`; emits `TransactionFlagged` |

The first response is `201`; a replay is `200` with the stored body and `Idempotent-Replayed: true`. `POST /v1/audit` follows the same rule on the `audit_id` the gateway mints per tool call, so a retried audit write is stored once; the same `audit_id` from another caller is `409`.

## 5. Ledger posting algorithm

Every money movement becomes one journal entry with postings that sum to zero.

| Transaction | Postings (paise) |
|---|---|
| UPI debit of ₹250 from customer account A | A: `-25000`; `UPI_SETTLEMENT`: `+25000` |
| Salary credit of ₹85,000 via NEFT | `NEFT_SETTLEMENT`: `-8500000`; A: `+8500000` |
| ₹10 SMS charges | A: `-1000`; `FEE_INCOME`: `+1000` |
| Quarterly interest ₹312.40 | `INTEREST_EXPENSE`: `-31240`; A: `+31240` |
| `credit_delayed` resolved by reversal | A `reversal` credit Transaction whose entry mirrors the original; postings are never updated or deleted |
| Balance brought forward (Account older than the ledger) | A: `+4250000`; `OPENING_BALANCES`: `-4250000`, an entry with no Transaction |

```python
def post(entry: JournalEntry) -> None:
    if sum(p.amount_paise for p in entry.postings) != 0:
        raise UnbalancedEntry(entry.entry_id)
    # INSERT journal_entries; INSERT postings; UPDATE accounts SET ledger_balance_paise += delta
```

Database invariants backing the code:

| Invariant | Enforcement |
|---|---|
| Postings of an entry sum to zero, with at least two | Deferred constraint triggers on `ledger.postings` and `ledger.journal_entries` (the second catches an entry with no postings) |
| Postings, entries and status history are immutable | `UPDATE`/`DELETE` never granted to `kosha_app`, and `kosha.forbid_change()` rejects `UPDATE`, `DELETE` and `TRUNCATE` from anyone |
| Cached balance equals Σ postings | `ledger.account_reconciliation` view: any non-zero `difference_paise` is a defect; `poe seed` and a scheduled job check it |
| Amounts are integers | `BIGINT`; `amount_paise > 0` on `core.transactions` |

## 6. Pagination and filtering

| Concern | Approach |
|---|---|
| Pagination | Keyset on `(initiated_at DESC, txn_id DESC)`, served by `transactions_account_timeline_idx`. A page's `next` is its last row's position; the caller passes it back as `after_initiated_at` and `after_txn_id`. One extra row is fetched to know whether `next` exists, so no `count(*)` runs. The gateway wraps the position in a signed cursor |
| Partition pruning | `initiated_from` is always present (defaulted to 90 days ago) so only relevant monthly partitions are scanned; the window is half-open, `[initiated_from, initiated_before)`, and spans at most 366 days |
| Text filter | `narration ILIKE`, with the caller's `%` and `_` escaped, backed by a `pg_trgm` GIN index; at least 3 characters |
| Page size | 1–100, default 25; the gateway also caps response bytes |
| One Transaction | `GET /v1/transactions/{txn_id}` probes each partition's primary-key index once (the ID alone names no month); its status history is then read with the row's `initiated_at`, which prunes to one partition |
| Aggregates (`/insights`) | Posted Transactions only (`posted_at IS NOT NULL`), `GROUP BY` Kolkata month, direction and category over the partitioned table; category is the merchant's, else the Transaction's purpose (`salary`, `emi`, …). Months are IST calendar months because a statement month is local; it is the only place `core-api` buckets by IST. Quiet months come back as zeros |
| AML queue (`/v1/aml/alerts`) | Keyset on `(sla_due_at, alert_id)` ascending, soonest SLA first; filters by Customer, statuses, typologies and assignee; each item carries its rule's name and severity. One alert adds the rule's parameters and the Transactions it cites, restricted to the alert's own Customer |

## 7. OpenAPI

FastAPI generates the OpenAPI 3.1 document. It is:

- snapshot-tested (`syrupy`) so any contract change is a reviewed diff;
- used to generate nothing: the gateway's client is hand-written against shared `kosha-domain` models, which keeps both sides typed without a codegen step;
- published on the docs site as the internal API reference.

Errors share one body, `{"error": {"code": "...", "message": "..."}}`; `code` is the stable part the gateway maps.

| Status | `code` | Meaning |
|---|---|---|
| `200` / `201` | | Success / created |
| `400` | `invalid_argument` | Validation the schema cannot express (a malformed ID, no search criterion) |
| `401` | `unauthenticated` | Missing, stale or wrong gateway signature, or no signing key configured (ADR 0013) |
| `404` | `not_found` | Not found |
| `409` | `conflict` | Idempotency conflict, illegal state transition (`check_violation` from a `*_lifecycle` trigger) or a change to append-only history (`restrict_violation`) |
| `422` | | Reserved for FastAPI request parsing errors, mapped to `invalid_argument` by the gateway |
| `503` | `unavailable` | Pool exhausted, database unreachable or not configured (`Retry-After: 1`) |
| `504` | `deadline_exceeded` | `statement_timeout` cancelled the query, or the request's `X-Request-Deadline` had already passed on arrival (§2a) |

Any other database error is a defect and answers `500`.

`/readyz` answers `200` only when the database is reachable and at the Alembic head this build ships, and `503` otherwise. The Lambda Web Adapter waits on `/healthz` instead, so a database outage cannot stop instances starting.

## 8. Failure matrix

Plan v1.0 §8 lists the failures every tool must survive. `core-api`'s share is below; rows owned by the gateway, the resilience toolkit or the RAG pipeline are marked with their phase. `tests/test_route_guards.py` reads the routes from the OpenAPI document, so the rows marked *every route* hold for any route added later.

| Failure | `core-api` behaviour | Where it is tested |
|---|---|---|
| Missing, stale or forged principal | `401 unauthenticated` (gateway signature, ADR 0013) | Every route: `test_route_guards.py`; tampering cases: `test_internal_auth.py` |
| Missing, expired or wrong-audience token; missing scope | Not seen by `core-api`: the gateway rejects it first | P3 tool matrix |
| Masking per role | Values are returned unmasked; the full PAN only from `/kyc/pan`, which the gateway calls for `kyc:pii` and which audits itself | `test_pan_api.py`; masking itself in P3 |
| Invalid input | `400 invalid_argument` for rules the schema cannot express, `422` for malformed parameters and bodies | `test_*_routes.py` for each router |
| Not found | `404 not_found`; a KB document above the ceiling is indistinguishable from a missing one | `tests/integration/test_*_api.py` |
| Empty result | Empty pages and lists, zero months for insights | `test_kyc_api.py`, `test_insights_api.py`, `test_kb_api.py` |
| Oversized result | Every list is capped (`limit` ≤ 100, KB ≤ 20); the gateway also caps bytes | `test_*_routes.py` |
| Tampered cursor | Keyset positions are plain values: half a position or a malformed ID is `400`; signing and tamper checks are the gateway's (P3) | `test_accounts_routes.py`, `test_aml_insights_routes.py` |
| Downstream timeout | `statement_timeout` → `504 deadline_exceeded` | `test_database.py` |
| Deadline spent or short | `504 deadline_exceeded` before the database, or a `statement_timeout` shortened to the budget (§2a) | `test_deadline.py`; `integration/test_deadline_database.py` |
| Database pool exhausted or unreachable | `503 unavailable`, `Retry-After: 1` | Every route: `test_route_guards.py`; pool: `test_database.py` |
| Downstream 5xx, breaker open | `core-api` has no HTTP downstream yet; breakers belong to the gateway | P4 |
| Rate limited | Enforced by the gateway on the verified client | P3 |
| Idempotent replay, conflict, concurrent duplicate | `200` replay, `409` conflict; duplicates serialise on the key and the Transaction row | `test_disputes_api.py`, `test_reviews_api.py` |
| Illegal state transition | `409 conflict` from the schema's lifecycle triggers | `test_database.py` |
| OpenAI outage → degraded | Search answers full text with `degraded: true, degraded_reason: "embeddings_unavailable"` (test: an embedder that refuses) | ✅ P5 |
| Prompt-injection content in KB results | Returned as data; handling is the gateway's and the agents' | P5 |
