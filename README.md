<picture>
  <source media="(prefers-color-scheme: dark)" srcset="docs/assets/masthead-dark.svg">
  <img src="docs/assets/masthead.svg" alt="LedgerLens MCP: a Model Context Protocol server for a fictional Indian neobank" width="100%">
</picture>

[![CI](https://img.shields.io/github/actions/workflow/status/sourav-dhar/ledgerlens-mcp/ci.yml?branch=main&style=flat-square&label=CI&labelColor=2b2d33&color=5f6b5a)](https://github.com/sourav-dhar/ledgerlens-mcp/actions/workflows/ci.yml)
[![Docs](https://img.shields.io/github/actions/workflow/status/sourav-dhar/ledgerlens-mcp/docs.yml?branch=main&style=flat-square&label=docs&labelColor=2b2d33&color=5f6b5a)](https://sourav-dhar.github.io/ledgerlens-mcp/)
[![Release](https://img.shields.io/github/v/release/sourav-dhar/ledgerlens-mcp?style=flat-square&labelColor=2b2d33&color=8a5a44)](https://github.com/sourav-dhar/ledgerlens-mcp/releases)
[![Licence](https://img.shields.io/badge/licence-MIT-5f6b5a?style=flat-square&labelColor=2b2d33)](LICENSE)

AI agents connect to LedgerLens to investigate **customers, payments, KYC and AML alerts** at *Kosha Financial*, take **audited, idempotent write actions**, and search internal policy with **permission-aware retrieval**. Every record is synthetic, but the shape is regulator-realistic: UPI, IMPS and NEFT rails, PAN and Aadhaar handling under the RBI KYC Master Direction, PMLA-style alert typologies.

> It is built the way a regulated fintech would build it, and every claim on this page is backed by a test that runs in CI.

**Contents** &nbsp;·&nbsp; [Principles](#principles) &nbsp;·&nbsp; [Architecture](#architecture) &nbsp;·&nbsp; [The request path](#the-request-path) &nbsp;·&nbsp; [What is built](#what-is-built) &nbsp;·&nbsp; [Stack](#stack) &nbsp;·&nbsp; [Quick start](#quick-start) &nbsp;·&nbsp; [Roadmap](#roadmap) &nbsp;·&nbsp; [Contributing](#contributing) &nbsp;·&nbsp; [Documentation](#documentation)

<picture>
  <source media="(prefers-color-scheme: dark)" srcset="docs/assets/stats-dark.svg">
  <img src="docs/assets/stats.svg" alt="By the numbers: 17 tools, 4 Roles and 9 scopes, 1,971 tests plus 108 end to end, 97% coverage, 10.7 million seeded rows, 22 decisions" width="100%">
</picture>

---

## Principles

**Secure by construction.** An OAuth 2.1 resource server with RFC 9728 discovery. One Role per principal, with scopes capped by it. Personal data is masked per field, declared on the type, and a guard test fails if a tool forgets. PANs are envelope-encrypted behind a keyring, internal requests are HMAC-signed, and the audit log is append-only.

**Resilient on purpose.** Rate limits come from two buckets weighted by tool cost and shared in DynamoDB, and they fail soft when the store is down. Load is shed before a request is authenticated. Writes are idempotent and survive a lost response. Every failure is a structured error carrying a trace ID.

**Engineered, not assembled.** Each tool is built test-first with a failure matrix. `pyright --strict` runs at zero errors, tool, prompt and OpenAPI contracts are reviewed snapshots, and a real-container end-to-end suite runs on every pull request. Decisions are written down as ADRs, design as LLDs, and the plan is versioned.

---

## Architecture

<picture>
  <source media="(prefers-color-scheme: dark)" srcset="docs/assets/architecture-dark.svg">
  <img src="docs/assets/architecture.svg" alt="Architecture: MCP clients call the FastMCP gateway, which makes HMAC-signed calls to the FastAPI core API over PostgreSQL; DynamoDB holds rate-limit buckets; the screening simulator stands in for a sanctions vendor, and the ingest worker turns the corpus, queued from S3 through SQS, into chunks embedded with OpenAI" width="100%">
</picture>

| Component | Responsibility | Built with |
|---|---|---|
| `mcp-gateway` | The only thing MCP clients talk to: protocol, identity, authorization, masking, rate limits, audit. It holds no domain state | FastMCP, Streamable HTTP, stateless |
| `core-api` | All domain logic and persistence: customers, accounts, ledger, KYC, AML, disputes, knowledge search | FastAPI, psycopg 3, Alembic |
| PostgreSQL 16 + pgvector | The single system of record: a double-entry ledger, row-level security on document classification, an append-only audit log | [ADR 0003](docs/adr/0003-postgres-pgvector-as-single-system-of-record.md) |
| DynamoDB | Rate-limit buckets shared by every gateway instance (LocalStack locally) | [ADR 0015](docs/adr/0015-layered-rate-limits-weighted-and-fail-soft.md) |
| `screening-sim` | A simulated sanctions and PEP vendor with failure knobs of its own (off by default, never mounted on Lambda), which `screen_entity` calls | FastAPI, [LLD](docs/architecture/lld/screening-sim.md) |
| `ingest-worker` | Turns each document dropped in the corpus bucket into chunks and vectors: an SQS consumer with backoff, a dead-letter queue and duplicate delivery skipped; untrusted files parsed in a memory- and CPU-limited child process; a scanner that marks text written to steer an AI | boto3, pdfplumber, python-docx, [LLD](docs/architecture/lld/rag-pipeline.md) |
| `embeddings-sim` | OpenAI's embeddings endpoint, replaying vectors recorded once from the real API, so CI ranks with real vectors at no cost | FastAPI, [ADR 0021](docs/adr/0021-ci-embeddings-replay-vectors-recorded-from-openai.md) |
| *Identity provider* | Cognito in P6 | planned |

---

## The request path

<picture>
  <source media="(prefers-color-scheme: dark)" srcset="docs/assets/pipeline-dark.svg">
  <img src="docs/assets/pipeline.svg" alt="One tool call passes nine gates: load shed, authenticate, rate limit, authorize, chaos, deadline, tool, mask and audit. Each gate refuses with its own status, and a refused request never reaches the next gate" width="100%">
</picture>

Each gate has a test over the real HTTP transport, and the [end-to-end suite](tests/e2e/) exercises them against the real containers, chaos and the deadline included (a call with too little time is refused before core-api is asked). The design is in [`docs/architecture/lld/mcp-gateway.md`](docs/architecture/lld/mcp-gateway.md).

---

## What is built

Phases 0 to 5 are complete. P0 to P4 are released as [`v0.5.0`](https://github.com/sourav-dhar/ledgerlens-mcp/releases/tag/v0.5.0); P5 goes into the next release. The gateway serves 17 live tools, 2 resources and 3 prompts, and a full tool matrix, with the resilience behaviours below, runs against the real containers on every pull request.

### The MCP surface

| Domain | Tool | Scope | Cost | Notes |
|---|---|---|:-:|---|
| Customers and KYC | `search_customers` | `customers:read` | 2 | Name, CIF number or the mobile's last four |
| | `get_customer_profile` | `customers:read` | 1 | Masked unless the caller holds `kyc:pii` |
| | `get_kyc_status` | `kyc:read` | 1 | The full PAN needs `reveal_pan` and `kyc:pii`; each reveal is audited twice |
| | `list_kyc_documents` | `kyc:read` | 1 | Metadata only, never the document |
| Accounts and payments | `list_accounts` | `transactions:read` | 1 | A Customer's Accounts, number masked |
| | `get_account_summary` | `transactions:read` | 1 | Balances, cards, VPAs |
| | `search_transactions` | `transactions:read` | 2 | Keyset paging with signed cursors bound to the query and the caller |
| | `get_transaction` | `transactions:read` | 1 | Status history; device and location need `aml:read` |
| | `get_spending_insights` | `transactions:read` | 2 | Monthly aggregates by category |
| Risk | `list_aml_alerts`, `get_aml_alert` | `aml:read` | 2, 1 | Soonest SLA first; rule thresholds and triggering Transactions |
| | `screen_entity` | `screening:run` | 3 | Screens a name against the vendor. When the vendor cannot be asked it answers `deferred` with a reason and when to retry, never an error: its own breaker, bulkhead and a quota of 5 screenings a second |
| Writes | `raise_dispute`, `flag_transaction_for_review` | `disputes:write`, `reviews:write` | 5 | An idempotency key is required, and the user must agree (elicitation, or `confirm` where a client cannot ask) |
| Knowledge | `search_knowledge_base`, `get_document` | `kb:read` | 3, 1 | Hybrid search: meaning and words fused by reciprocal rank, words alone (`degraded: true`) when embeddings are unavailable. The Role's classification ceiling is enforced by row-level security; a passage written to steer an AI is flagged with a warning; results are capped at 12 KB |
| Operations | `get_service_health` | `customers:read` | 1 | |

**Resources.** `customer://{customer_id}` and `kb://{department}/{doc_code}` return exactly what the matching tool does, through the same gates. **Prompts.** `investigate_suspicious_activity`, `kyc_periodic_review` and `dispute_triage` are data-free templates that name only real tools, which a test enforces.

### Who can do what

| Scope | `support_agent` | `analyst` | `compliance_officer` | `demo_readonly` |
|---|:-:|:-:|:-:|:-:|
| `customers:read`, `transactions:read`, `kyc:read` | ✓ | ✓ | ✓ | ✓ |
| `kyc:pii` (unmasked contact details; the PAN on request) | | | ✓ | |
| `aml:read` (alerts, counterparty VPA, device detail) | | ✓ | ✓ | |
| `screening:run` | | ✓ | ✓ | |
| `disputes:write` | ✓ | | ✓ | |
| `reviews:write` | | ✓ | ✓ | |
| `kb:read`, up to this classification | internal | confidential | restricted | public |

A token can only narrow what its Role allows, and a principal with no Role, or two, is refused. A test reads this table and fails if the code and the plan disagree ([ADR 0016](docs/adr/0016-one-role-per-principal-scopes-capped-by-role.md)).

<details>
<summary><strong>Masking rules</strong> (a pure function, property-tested)</summary>

| Field | Seen without the scope | Revealed with |
|---|---|---|
| PAN | `******234X` | `kyc:pii`, and only on request |
| Aadhaar | `XXXX XXXX 1234` | never; only the last four digits are stored |
| Mobile, email, date of birth | `******7890`, `r****@example.com`, year only | `kyc:pii` |
| Account number | `XXXXXX4321` | never through MCP |
| Counterparty VPA; device ID, IP and location | `ra***@okaxis`; withheld | `aml:read` |

Every call that shows personal data a masked view would hide is flagged `pii_unmasked` in its audit record, and a guard test fails if any tool masks without going through the one function that sets the flag.

</details>

<details>
<summary><strong>The data</strong> (deterministic, synthetic, reconciled)</summary>

`uv run poe seed` loads 5,000 Customers in about three minutes: 7,396 Accounts, 1.3 million Transactions with 5.5 million status changes, a 2.6 million-posting double-entry ledger, 456 AML alerts, and KYC profiles with envelope-encrypted PANs, 10.7 million rows in all. The load then proves, set-based, that every entry balances, every foreign key holds and postings sum to zero. The same seed always produces the same data, and a smaller scale is a prefix of a larger one.

</details>

<details>
<summary><strong>Security and compliance controls</strong></summary>

- **Identity.** RS256 JWTs are verified against a cached JWKS with throttled refetch, `token_use` must be `access`, and RFC 9728 metadata lets clients discover the issuer ([ADR 0018](docs/adr/0018-access-tokens-verified-by-fastmcp-jwt-with-a-token-use-check.md)).
- **Gateway to core-api.** Every request is HMAC-signed over its method, target, actor, knowledge-base ceiling and body ([ADR 0013](docs/adr/0013-gateway-signs-internal-requests-with-hmac.md)).
- **PAN.** Envelope-encrypted behind a keyring, opened only by core-api, and audited in the same transaction as the read ([ADR 0014](docs/adr/0014-pan-envelope-encryption-behind-a-keyring.md)).
- **Audit.** One record per call, denied and failed calls included, with arguments hashed and never stored, written without ever failing the call.
- **Writes.** Idempotency keys are stored in the write's own transaction ([ADR 0007](docs/adr/0007-idempotency-in-the-write-transaction.md)), and the user confirms each one ([ADR 0017](docs/adr/0017-writes-confirmed-by-elicitation-in-either-protocol-era.md)).
- **Supply chain.** Actions are pinned by commit SHA and images by tag and digest, with Trivy and pip-audit gates, gitleaks, Dependabot with a cooldown, and a protected `main`.

</details>

<details>
<summary><strong>Resilience</strong> (what happens when a dependency is slow, down, or lied to)</summary>

- **One budget per call.** The tool's budget, shortened by the client's `X-Client-Timeout-Ms` and never lengthened, becomes an absolute deadline. core-api is sent it less a hop margin, keeps a margin of its own, and sets its database statement timeout from what is left. A call with too little left is refused before anyone is asked.
- **Retries that cannot pile up.** Full jitter, a `Retry-After` as a floor, and a budget of one retry per ten successes, so retries add about a tenth of the load. A write is retried only with its original idempotency key.
- **Breakers per dependency**, with a window, three half-open probes and an operator flag in DynamoDB that forces one open across every instance. A timeout the caller's short budget caused says nothing about the dependency, so it never opens one ([ADR 0020](docs/adr/0020-a-failure-the-callers-budget-caused-is-no-outcome-of-the-dependency.md)).
- **Degrade, don't fail.** `screen_entity` answers `deferred`, not an error, when the vendor cannot be asked; `get_service_health` reports each breaker, its latency, and whether rate limiting is shared or has silently fallen back to per-instance.
- **Proved by breaking things.** A signed chaos header ([ADR 0019](docs/adr/0019-chaos-operators-are-allow-listed-machine-clients-not-a-role.md)) injects latency, errors, timeouts, resets and a response lost after the commit. The end-to-end suite shows that write committed once and replayed on retry, a vendor failing until its breaker opened and healing until it closed, and an operator forcing one open.

</details>

<details>
<summary><strong>Retrieval</strong> (hybrid search over an 85-document SOP corpus, measured)</summary>

- **The corpus.** 72 documents in 85 versions across nine departments, written from cited research into the real rules they follow (RBI master directions, PMLA, NPCI circulars). It is rendered deterministically to Markdown, HTML, DOCX, PDF and OpenAPI, with edge cases put there to be tested: superseded versions, tables, cross-references, an exact-threshold trap, and one planted prompt injection.
- **Ingestion.** Files dropped in the bucket queue an SQS message each. The worker parses them in a sandboxed child process and chunks them by section. It embeds each chunk with its document's title and section path in front, and upserts the result idempotently. A failure backs off with each receive, a poison file lands in the dead-letter queue (`poe redrive` returns it), and a duplicate delivery is skipped. When OpenAI is unavailable, a document is stored for word search and its vectors are retried later.
- **Search.** The 50 nearest chunks by meaning and the 50 best by words are fused by reciprocal rank, in one SQL query under row-level security. When the query cannot be embedded quickly (a breaker open, a quota or the daily spend cap spent, OpenAI slow), the answer is word search marked `degraded`, never an error ([ADR 0022](docs/adr/0022-the-full-text-fallback-matches-any-word-hybrid-search-every-word.md)).
- **Measured, in CI.** 135 golden questions, asked as an agent would and each with the sections that answer it, go through the API at each question's classification ceiling, on every pull request: **recall@5 0.898, MRR 0.752** (gates 0.85 and 0.70). Ablations show what each half adds: on questions asked in full, meaning does the work (vector alone scores as hybrid does), and the words half, requiring every word, finds 3% of the expected sections in the top five; the fallback that answers when OpenAI is down matches any word and finds 58%. A separate workflow writes answers from the passages, has DeepEval judge their faithfulness against the real model, and checks that the vectors CI replays have not drifted from OpenAI's.
- **Prompt injection.** Ingestion marks text written to steer an AI (in a paragraph, a heading or the document record, obfuscation folded first), and the gateway flags the passage with a warning. Over the whole corpus only the planted passage is marked.

</details>

---

## Stack

![Python](https://img.shields.io/badge/Python-3.13-3776AB?style=flat-square&logo=python&logoColor=white&labelColor=2b2d33)
![FastMCP](https://img.shields.io/badge/FastMCP-MCP%20server-7C3AED?style=flat-square&logo=modelcontextprotocol&logoColor=white&labelColor=2b2d33)
![FastAPI](https://img.shields.io/badge/FastAPI-core%20API-009688?style=flat-square&logo=fastapi&logoColor=white&labelColor=2b2d33)
![Pydantic](https://img.shields.io/badge/Pydantic-v2-E92063?style=flat-square&logo=pydantic&logoColor=white&labelColor=2b2d33)
![PostgreSQL](https://img.shields.io/badge/PostgreSQL-16-4169E1?style=flat-square&logo=postgresql&logoColor=white&labelColor=2b2d33)
![pgvector](https://img.shields.io/badge/pgvector-hybrid%20search-336791?style=flat-square&logo=postgresql&logoColor=white&labelColor=2b2d33)
![DynamoDB](https://img.shields.io/badge/DynamoDB-rate%20limits-4053D6?style=flat-square&logo=data%3Aimage%2Fsvg%2Bxml%3Bbase64%2CPHN2ZyB4bWxucz0naHR0cDovL3d3dy53My5vcmcvMjAwMC9zdmcnIHZpZXdCb3g9JzAgMCAyNCAyNCcgZmlsbD0nbm9uZScgc3Ryb2tlPSd3aGl0ZScgc3Ryb2tlLXdpZHRoPScyJz48ZWxsaXBzZSBjeD0nMTInIGN5PSc1JyByeD0nOCcgcnk9JzMnLz48cGF0aCBkPSdNNCA1djE0YzAgMS43IDMuNiAzIDggM3M4LTEuMyA4LTNWNU00IDEyYzAgMS43IDMuNiAzIDggM3M4LTEuMyA4LTMnLz48L3N2Zz4%3D&labelColor=2b2d33)
![Docker](https://img.shields.io/badge/Docker-Compose-2496ED?style=flat-square&logo=docker&logoColor=white&labelColor=2b2d33)
![GitHub Actions](https://img.shields.io/badge/GitHub%20Actions-CI-2088FF?style=flat-square&logo=githubactions&logoColor=white&labelColor=2b2d33)
![uv](https://img.shields.io/badge/uv-workspace-DE5FE9?style=flat-square&logo=uv&logoColor=white&labelColor=2b2d33)
![Ruff](https://img.shields.io/badge/Ruff-lint%20%2B%20format-D7FF64?style=flat-square&logo=ruff&logoColor=white&labelColor=2b2d33)
![pytest](https://img.shields.io/badge/pytest-Hypothesis-0A9EDC?style=flat-square&logo=pytest&logoColor=white&labelColor=2b2d33)
![OpenAI](https://img.shields.io/badge/OpenAI-embeddings-412991?style=flat-square&logo=openai&logoColor=white&labelColor=2b2d33)
![DeepEval](https://img.shields.io/badge/DeepEval-RAG%20evals-6B5BD2?style=flat-square&labelColor=2b2d33)

| | |
|---|---|
| **Built** | Python 3.13 · FastMCP · FastAPI · Pydantic v2 · PostgreSQL 16 with pgvector · OpenAI `text-embedding-3-large` · DynamoDB, S3 and SQS (LocalStack 4.14 locally) · Docker Compose · GitHub Actions · a `kosha-resilience` package (no framework imports) |
| **Tooling** | uv workspace · Ruff · `pyright --strict` · pytest with Hypothesis and syrupy · Testcontainers · DeepEval · Material for MkDocs |
| **Planned** | AWS Lambda, CDK and Cognito (P6) · LangGraph and Google ADK (P7) · Streamlit (P7) · Locust (P6) |

---

## Quick start

Replicate the whole project on a laptop. You need [uv](https://docs.astral.sh/uv/), [Docker](https://docs.docker.com/get-docker/) (about 8 GB of memory available to it) and git; uv installs Python 3.13 for you.

```bash
# 1. Get the code and every workspace package
git clone https://github.com/sourav-dhar/ledgerlens-mcp && cd ledgerlens-mcp
uv sync --all-packages                      # Python 3.13 + all locked dependencies
uv run pre-commit install --install-hooks   # format, lint, types, secrets, commit message

# 2. Prove your checkout is healthy (what CI runs on every push)
uv run poe check                            # ruff + pyright --strict + fast tests
uv run poe test-all                         # + integration tests (real Postgres, DynamoDB)

# 3. Run the whole stack with an identity provider configured
uv run poe up-e2e                           # gateway :8700 · core API :8701 · sims :8702/:8703 · LocalStack :4566
uv run poe seed                             # migrate, load 5,000 Customers (~3 min), reconcile, ingest the corpus

# 4. Exercise it end to end, against the real containers
uv run poe evals                            # RAG evaluation: retrieval vs the gates, ablations (evals-out/)
uv run poe test-e2e                         # every tool and Role, limits, shedding, fail-soft, resilience

# 5. Read the docs site locally, and stop the stack
uv run poe docs                             # http://127.0.0.1:8000
uv run poe down
```

The end-to-end tests write a few rows (reviews, a dispute, audit records) to the local database. To reset it: `docker compose down -v && uv run poe up-e2e && uv run poe seed`.

**A first call.** The gateway refuses every call without a verified token, so a bare `curl` is answered `401` with a `WWW-Authenticate` challenge that points at the discovery metadata:

```bash
curl -si localhost:8700/mcp -H 'Content-Type: application/json' -H 'Accept: application/json, text/event-stream' \
  -d '{"jsonrpc":"2.0","id":1,"method":"tools/call","params":{"name":"get_service_health","arguments":{}}}' | head -n 5
curl -s localhost:8700/.well-known/oauth-protected-resource/mcp | python3 -m json.tool
```

To call tools as a Role, use the end-to-end harness. [`tests/e2e/conftest.py`](tests/e2e/conftest.py) serves a JWKS and mints a token per principal, and [`tests/e2e/test_tool_matrix.py`](tests/e2e/test_tool_matrix.py) shows each tool called through a real MCP client. A client built on [FastMCP](https://gofastmcp.com) connects like this:

```python
from fastmcp import Client

async with Client(
    "http://127.0.0.1:8700/mcp", auth=ACCESS_TOKEN
) as client:  # a verified access token
    accounts = await client.call_tool("list_accounts", {"customer_id": "cus_01…"})
```

<details>
<summary><strong>Every task</strong> (<code>uv run poe &lt;task&gt;</code>)</summary>

| Task | What it does |
|---|---|
| `check` | Lint, strict type check and the fast tests: the gate before every commit |
| `fmt`, `lint`, `typecheck` | Ruff format, Ruff lint, `pyright --strict` |
| `test`, `test-all` | Fast unit and tool tests; everything but e2e, with the combined coverage report |
| `test-integration` | Migrations, repositories and AWS adapters against real containers (Docker) |
| `up`, `up-e2e`, `down` | Start the stack with no identity provider; start it with one for the e2e tests; stop either |
| `migrate`, `seed`, `seed-data` | Bring the database to the latest schema; migrate and load the dataset; load only (`--scale 0.1` for a tenth) |
| `test-e2e` | The end-to-end suite against the running stack |
| `docs`, `docs-check` | Preview the docs site; parse every Mermaid diagram |
| `readme-assets` | Regenerate this README's figures |
| `tunnel` | Expose the local gateway with ngrok (development only) |

</details>

<details>
<summary><strong>Gateway settings</strong> (environment variables)</summary>

| Variable | Default | Meaning |
|---|---|---|
| `SCREENING_SIM_URL` | `http://127.0.0.1:8002` | Where the screening vendor (or its simulator) is; compose sets it to the simulator |
| `BREAKER_OVERRIDE_TABLE` | unset | The DynamoDB table of `breaker#<dependency>` flags an operator sets to force a breaker open; unset, the rate-limit table is used |
| `CORE_API_URL`, `INTERNAL_SIGNING_KEY` | `http://127.0.0.1:8001`, unset | Where core-api is, and the key requests to it are signed with (at least 32 bytes) |
| `JWT_ISSUER`, `JWT_JWKS_URI`, `PUBLIC_URL` | unset | The identity provider: all three or none. With none, every tool call is refused (`unauthenticated`) |
| `JWT_AUDIENCE` | unset | The required `aud`; unset for Cognito access tokens, which carry none unless resource binding is on |
| `RATE_LIMIT_TABLE` | unset | The DynamoDB table for the shared buckets; unset, each instance limits by itself |
| `PRINCIPAL_PER_MINUTE`, `PRINCIPAL_BURST` | `60`, `20` | One verified principal's fair share |
| `CLIENT_PER_MINUTE`, `CLIENT_BURST` | `300`, `100` | The ceiling of everyone behind one OAuth client |
| `MAX_IN_FLIGHT` | `64` | MCP requests one instance answers at once before it sheds the next with `503` |
| `AUDIT_TIMEOUT_S` | `1.0` | The longest a call waits for its audit record |
| `CURSOR_KEYS` | unset | Comma-separated keys that sign pagination cursors |
| `MACHINE_CLIENT_ROLES` | `{}` | A JSON map from service client to Role |
| `CHAOS_ENABLED` | `false` | Honour signed fault-injection headers; off, the gateway has no chaos stage at all |
| `CHAOS_KEY` | unset | The key those headers are signed with: unset, or at least 32 bytes. **Not empty**: an empty value stops startup even with chaos disabled, so compose and IaC must omit the variable |
| `CHAOS_OPERATOR_CLIENTS` | empty | Comma-separated client-credentials clients (each also needs a `MACHINE_CLIENT_ROLES` entry) that may arm a fault |
| `JWT_ALLOW_INSECURE_JWKS` | `false` | **Local only:** accept a plain-http JWKS (the e2e stack needs it; a deployment never sets it) |

</details>

---

## Roadmap

<picture>
  <source media="(prefers-color-scheme: dark)" srcset="docs/assets/roadmap-dark.svg">
  <img src="docs/assets/roadmap.svg" alt="Roadmap: phases 0 to 5 shipped, phase 6 next, phases 7 and 8 planned" width="100%">
</picture>

| Phase | Scope | Status |
|---|---|---|
| P0 | Repository, uv workspace, CI/CD, hardened Docker image, design docs, ADRs | Shipped |
| P1 | Deterministic synthetic data generator, schema and migrations, `poe seed` | Shipped: 5,000 Customers, 10.7 million rows, the ledger reconciles |
| P2 | Core Banking API: customers, accounts, ledger, KYC, AML, disputes | Shipped: 17 routes behind signed requests, idempotent writes, PAN envelope encryption |
| P3 | MCP gateway: tools, resources, prompts, OAuth, masking, limits, audit | Shipped: 16 tools live, JWT discovery, DynamoDB rate limits, load shedding, audit, an end-to-end suite in CI |
| P4 | Resilience toolkit (deadlines, retries with a budget, circuit breakers, bulkheads), signed chaos injection, the screening vendor simulator, `screen_entity` | Shipped: all 17 tools live, the breaker lifecycle, a lost response after a commit, an operator force-open and a healing vendor demonstrated on the running stack |
| P5 | An 85-document SOP corpus, SQS ingestion, hybrid retrieval, RAG evaluations | Shipped: hybrid search over 85 researched documents, recall@5 0.90 on 135 golden questions gated in CI, the ingest queue's recovery proved, prompt-injection marking |
| P6 | AWS CDK, OIDC deploys, CodeDeploy canaries, Cognito, load and SLO tests | Planned |
| P7 | LangGraph and Google ADK agents, a Streamlit console, a demo | Planned |
| P8 | Showcase polish: docs site, walkthrough | Planned |

The plan and its amendments are in [`docs/plans/`](docs/plans/CHANGELOG.md).

---

## Repository layout

```text
services/      core-api (FastAPI) · mcp-gateway (FastMCP) · screening-sim (FastAPI)
packages/      kosha-domain (money, IDs, lifecycles, validators, signing, vault) · kosha-datagen (synthetic data) · kosha-resilience (deadline, retry, breaker, bulkhead, policy)
tests/         e2e (the running stack) · support (shared fixtures: Postgres, LocalStack, identity provider)
docker/        one multi-stage image recipe for every service (Lambda Web Adapter) · LocalStack init
docs/          plans · architecture (HLD + 11 LLDs) · ADRs · diagrams · MkDocs site · README figures
scripts/       Mermaid checker · README figure generator
.github/       CI (lint, types, tests, integration, e2e, images, scans), docs and release workflows · Dependabot
compose.yaml   the local stack · compose.e2e.yaml adds an identity provider for the end-to-end tests
```

---

## Contributing

Contributions are welcome: bug reports, design discussion and pull requests. The short version is below, and [`CONTRIBUTING.md`](CONTRIBUTING.md) has the detail.

**Workflow**

1. **Read first.** Start with the relevant [design doc](docs/architecture/index.md), the [ADRs](docs/adr/index.md) (a rejected option stays rejected unless a new ADR supersedes it) and the [glossary](GLOSSARY.md), and use its terms in code, tests and commit messages.
2. **Branch** from an up-to-date `main`: `feat/pN-<slug>` for a feature, `fix/<slug>` for a fix. `main` is protected, so changes reach it only through pull requests with every check green.
3. **Test first.** Write a failing test through the public interface, make it pass with the smallest change, then refactor. Each tool ships with its failure matrix: auth, scopes, masking per role, bad input, not found, timeouts, rate limit and idempotency.
4. **Keep the gates green** before you push: `uv run poe check` (ruff, `pyright --strict` at zero errors, pytest with warnings as errors) and, if you touched a database or AWS adapter, `uv run poe test-all`. Coverage is gated at 90% per package.
5. **Commit** as [Conventional Commits](https://www.conventionalcommits.org): `type(scope): summary`, where the scope is a service (`mcp-gateway`, `core-api`) or `docker`, `compose`, `plans`, `adr` or `ci`. The body says why. One logical change per commit.
6. **Open a pull request.** CI runs lint and types, tests with coverage, integration tests, the end-to-end suite, a dependency audit, a secret scan, and image builds with smoke tests and a Trivy scan. Merging is a rebase, so history stays linear.

**Design changes**

| If you are | Do this |
|---|---|
| Making a hard-to-reverse or surprising decision | Add an [ADR](docs/adr/index.md) |
| Changing the plan (adding a tool, moving scope between phases) | Add a new plan version and a row in the [plans changelog](docs/plans/CHANGELOG.md); accepted plans are superseded, not rewritten |
| Changing a component's design | Update its LLD in the same pull request |
| Changing a tool, resource, prompt or API schema | Review the contract snapshot diff (`pytest --snapshot-update`); it must be intentional |

**Keeping this page current.** The figures are generated by [`scripts/readme_assets.py`](scripts/readme_assets.py). The version, tool count and ADR count are read from the repository, and the few measured numbers (tests, coverage, rows) are in its `FACTS` block. When a feature or phase lands, update the roadmap table above and the `FACTS`, then run `uv run poe readme-assets`.

Found a vulnerability? Please read [`SECURITY.md`](SECURITY.md) and report it privately.

---

## Documentation

| | |
|---|---|
| [Docs site](https://sourav-dhar.github.io/ledgerlens-mcp/) | Everything below, rendered, with search |
| [High-level design](docs/architecture/hld.md) | Context, containers, the request lifecycle, SLOs and failure handling |
| [Low-level designs](docs/architecture/index.md) | `mcp-gateway`, `core-api`, `screening-sim`, data model, resilience, security, RAG pipeline, async messaging, observability, deployment, datagen |
| [Decisions](docs/adr/index.md) | Twenty ADRs: why Lambda over Fargate, why HMAC between services, why one Role per principal, and more |
| [Plans](docs/plans/CHANGELOG.md) | v1.0 architecture, v1.1 system-design hardening, v1.2 account listing, v1.3 where the worker recovery rows live |
| [Glossary](GLOSSARY.md) | The domain language, with the synonyms to retire |
| [HANDOFF](HANDOFF.md) and [MEMORY](MEMORY.md) | Where the build stands, and the lessons learned along the way |

---

<sub>Kosha Financial, its staff and its customers are fictional; all data is synthetic. Real regulations are cited for realism only: nothing here is legal or compliance advice. MIT licensed. Built by <a href="https://github.com/sourav-dhar">Sourav Dhar</a>.</sub>
