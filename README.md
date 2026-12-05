<div align="center">

<img src="docs/assets/hero.svg" alt="LedgerLens MCP: a production-grade Model Context Protocol server for a fictional Indian neobank" width="100%">

<br>

[![CI](https://github.com/sourav-dhar/ledgerlens-mcp/actions/workflows/ci.yml/badge.svg)](https://github.com/sourav-dhar/ledgerlens-mcp/actions/workflows/ci.yml)
[![Docs](https://github.com/sourav-dhar/ledgerlens-mcp/actions/workflows/docs.yml/badge.svg)](https://sourav-dhar.github.io/ledgerlens-mcp/)
[![Release](https://img.shields.io/github/v/release/sourav-dhar/ledgerlens-mcp?sort=semver&color=8b5cf6)](https://github.com/sourav-dhar/ledgerlens-mcp/releases)
[![License: MIT](https://img.shields.io/badge/license-MIT-34d399)](LICENSE)
[![Conventional Commits](https://img.shields.io/badge/commits-conventional-fa6673)](https://www.conventionalcommits.org)

**[Quick start](#-quick-start)** · **[Architecture](#-architecture)** · **[What's built](#-whats-built)** · **[Roadmap](#-roadmap)** · **[Contributing](#-contributing)** · **[Docs site](https://sourav-dhar.github.io/ledgerlens-mcp/)**

</div>

<br>

<img src="docs/assets/stats.svg" alt="17 MCP tools, 4 Roles, 1,325 tests, 99% coverage, 10.7M seeded rows, 18 ADRs" width="100%">

<br>

AI agents connect to LedgerLens to investigate **customers, payments, KYC and AML alerts** at *Kosha Financial*, take **audited, idempotent write actions**, and search internal policies with **permission-aware retrieval**. Everything is synthetic but regulator-realistic: UPI, IMPS and NEFT rails, PAN and Aadhaar handling under the RBI KYC Master Direction, PMLA-style alert typologies.

It is built the way a regulated fintech would build it, and every claim below is backed by a test that runs in CI.

<table>
<tr>
<td width="33%" valign="top">

### 🔐 Secure by construction
OAuth 2.1 resource server with RFC 9728 discovery · one Role per principal, scopes capped by it · PII masked **per field**, declared on the type · a guard test fails if a tool forgets · PAN envelope-encrypted behind a keyring · HMAC-signed internal requests · append-only audit

</td>
<td width="33%" valign="top">

### 🛡️ Resilient on purpose
Two-bucket rate limits weighted by tool cost, shared in DynamoDB, **fail-soft** when the store is down · load shedding before authentication · idempotent writes that survive a lost response · structured errors with trace IDs

</td>
<td width="33%" valign="top">

### 🧪 Engineered, not assembled
Test-first with a failure matrix per tool · `pyright --strict` at zero errors · reviewed contract snapshots for tools, prompts and OpenAPI · a real-container end-to-end suite in CI · 18 ADRs, 10 design docs, versioned plans

</td>
</tr>
</table>

<br>

<img src="docs/assets/divider.svg" alt="" width="100%">

## 🏗 Architecture

<img src="docs/assets/architecture.svg" alt="Architecture: MCP clients, the FastMCP gateway, the FastAPI core API, PostgreSQL with pgvector, DynamoDB, and the planned identity provider, screening simulator and ingestion pipeline" width="100%">

| Component | Role | Built with |
|---|---|---|
| **`mcp-gateway`** | The only thing MCP clients talk to: protocol, identity, authorization, masking, rate limits, audit. Holds no domain state | FastMCP · Streamable HTTP · stateless |
| **`core-api`** | All domain logic and persistence: customers, accounts, ledger, KYC, AML, disputes, knowledge search | FastAPI · psycopg 3 · Alembic |
| **PostgreSQL 16 + pgvector** | Single system of record: double-entry ledger, row-level security on document classification, append-only audit | [ADR 0003](docs/adr/0003-postgres-pgvector-as-single-system-of-record.md) |
| **DynamoDB** | Rate-limit buckets shared by every gateway instance (LocalStack locally) | [ADR 0015](docs/adr/0015-layered-rate-limits-weighted-and-fail-soft.md) |
| *identity provider, `screening-sim`, ingest pipeline* | Cognito in P6, vendor simulator with chaos knobs in P4, SQS ingestion in P5 | planned |

<img src="docs/assets/pipeline.svg" alt="One tool call passes nine gates: load shed, authenticate, rate limit, authorize, chaos, deadline, tool, mask, audit; each refuses with its own status" width="100%">

Every gate has a test that goes over the real HTTP transport, and the first four are also exercised against the real containers in the [end-to-end suite](tests/e2e/). Read the design in [`docs/architecture/lld/mcp-gateway.md`](docs/architecture/lld/mcp-gateway.md).

<br>

<img src="docs/assets/divider.svg" alt="" width="100%">

## ✅ What's built

> **Phases P0 to P3 are complete** (release [`v0.4.0`](https://github.com/sourav-dhar/ledgerlens-mcp/releases/tag/v0.4.0)). The gateway serves 16 live tools, 2 resources and 3 prompts, and a full tool matrix runs against the real containers on every pull request.

### The MCP surface

| Domain | Tool | Scope | Cost | Notes |
|---|---|---|:-:|---|
| **Customers & KYC** | `search_customers` | `customers:read` | 2 | Name, CIF number or mobile's last four |
| | `get_customer_profile` | `customers:read` | 1 | Masked unless `kyc:pii` |
| | `get_kyc_status` | `kyc:read` | 1 | Full PAN only with `reveal_pan` **and** `kyc:pii`; every reveal audited twice |
| | `list_kyc_documents` | `kyc:read` | 1 | Metadata only, never the document |
| **Accounts & payments** | `list_accounts` | `transactions:read` | 1 | A Customer's Accounts, number masked |
| | `get_account_summary` | `transactions:read` | 1 | Balances, cards, VPAs |
| | `search_transactions` | `transactions:read` | 2 | Keyset paging with **signed cursors** bound to the query and the caller |
| | `get_transaction` | `transactions:read` | 1 | Status history; device and location need `aml:read` |
| | `get_spending_insights` | `transactions:read` | 2 | Monthly aggregates by category |
| **Risk** | `list_aml_alerts` · `get_aml_alert` | `aml:read` | 2 · 1 | Soonest SLA first; rule thresholds and triggering Transactions |
| | `screen_entity` | `screening:run` | 3 | *Planned (P4): behind its own circuit breaker* |
| **Writes** | `raise_dispute` · `flag_transaction_for_review` | `disputes:write` · `reviews:write` | 5 | Idempotency key required; the **user must agree** (elicitation, or `confirm` where a client cannot ask) |
| **Knowledge** | `search_knowledge_base` · `get_document` | `kb:read` | 3 · 1 | Role's classification ceiling enforced by row-level security; results capped at 12 KB |
| **Ops** | `get_service_health` | `customers:read` | 1 | |

**Resources:** `customer://{customer_id}` and `kb://{department}/{doc_code}` return exactly what the matching tool does, through the same gates. **Prompts:** `investigate_suspicious_activity`, `kyc_periodic_review`, `dispute_triage`: data-free templates that name only real tools, enforced by a test.

### Who can do what

| Scope | `support_agent` | `analyst` | `compliance_officer` | `demo_readonly` |
|---|:-:|:-:|:-:|:-:|
| `customers:read` · `transactions:read` · `kyc:read` | ✅ | ✅ | ✅ | ✅ |
| `kyc:pii` (unmasked contact details, PAN on request) | | | ✅ | |
| `aml:read` (alerts, counterparty VPA, device detail) | | ✅ | ✅ | |
| `screening:run` | | ✅ | ✅ | |
| `disputes:write` | ✅ | | ✅ | |
| `reviews:write` | | ✅ | ✅ | |
| `kb:read`, up to classification | internal | confidential | restricted | public |

A token can only **narrow** what its Role allows, and a principal with no Role (or two) is refused. The table is read by a test that fails if the code and the plan disagree ([ADR 0016](docs/adr/0016-one-role-per-principal-scopes-capped-by-role.md)).

<details>
<summary><b>🎭 Masking rules</b> (a pure function, property-tested)</summary>

| Field | Seen without the scope | Revealed with |
|---|---|---|
| PAN | `******234X` | `kyc:pii`, and only on request |
| Aadhaar | `XXXX XXXX 1234` | never (only the last four is stored) |
| Mobile · email · date of birth | `******7890` · `r****@example.com` · year only | `kyc:pii` |
| Account number | `XXXXXX4321` | never through MCP |
| Counterparty VPA · device ID, IP, location | `ra***@okaxis` · withheld | `aml:read` |

Every call that shows personal data a masked view would hide is flagged `pii_unmasked` in its audit record, and a guard test fails if any tool masks without going through the one function that sets the flag.

</details>

<details>
<summary><b>🗄 The data</b> (deterministic, synthetic, reconciled)</summary>

`uv run poe seed` loads **5,000 Customers in about three minutes**: 7,396 Accounts, 1.3 M Transactions with 5.5 M status changes, a 2.6 M-posting double-entry ledger, 456 AML alerts, KYC profiles with envelope-encrypted PANs, and 10.7 M rows in all. The load then proves, set-based, that every entry balances, every foreign key holds and postings sum to zero. The same seed always produces the same data, and a smaller scale is a prefix of a larger one.

</details>

<details>
<summary><b>🛡 Security and compliance controls</b></summary>

- **Identity:** RS256 JWTs verified against a cached JWKS (refetch throttled), `token_use` must be `access`, RFC 9728 metadata for client discovery ([ADR 0018](docs/adr/0018-access-tokens-verified-by-fastmcp-jwt-with-a-token-use-check.md)).
- **Gateway to core-api:** every request HMAC-signed over its method, target, actor, KB ceiling and body ([ADR 0013](docs/adr/0013-gateway-signs-internal-requests-with-hmac.md)).
- **PAN:** envelope-encrypted behind a keyring, opened only by core-api, audited in the same transaction as the read ([ADR 0014](docs/adr/0014-pan-envelope-encryption-behind-a-keyring.md)).
- **Audit:** one record per call, denied and failed ones included, arguments hashed and never stored, written without ever failing the call.
- **Writes:** idempotency keys stored in the write's own transaction ([ADR 0007](docs/adr/0007-idempotency-in-the-write-transaction.md)); the user confirms each one ([ADR 0017](docs/adr/0017-writes-confirmed-by-elicitation-in-either-protocol-era.md)).
- **Supply chain:** actions pinned by commit SHA, images by tag and digest, Trivy and pip-audit gates, gitleaks, Dependabot with a cooldown, protected `main`.

</details>

<br>

<img src="docs/assets/divider.svg" alt="" width="100%">

## 🧰 Tech stack

<div align="center">

**Built and running**

![Python](https://img.shields.io/badge/Python-3.13-3776AB?style=for-the-badge&logo=python&logoColor=white)
![FastMCP](https://img.shields.io/badge/FastMCP-MCP%20server-7C3AED?style=for-the-badge&logo=modelcontextprotocol&logoColor=white)
![FastAPI](https://img.shields.io/badge/FastAPI-core%20API-009688?style=for-the-badge&logo=fastapi&logoColor=white)
![Pydantic](https://img.shields.io/badge/Pydantic-v2-E92063?style=for-the-badge&logo=pydantic&logoColor=white)
![PostgreSQL](https://img.shields.io/badge/PostgreSQL-16-4169E1?style=for-the-badge&logo=postgresql&logoColor=white)
![pgvector](https://img.shields.io/badge/pgvector-hybrid%20search-336791?style=for-the-badge&logo=postgresql&logoColor=white)
![DynamoDB](https://img.shields.io/badge/DynamoDB-rate%20limits-4053D6?style=for-the-badge&logo=amazondynamodb&logoColor=white)
![Docker](https://img.shields.io/badge/Docker-Compose-2496ED?style=for-the-badge&logo=docker&logoColor=white)
![LocalStack](https://img.shields.io/badge/LocalStack-4.14-4D0DFD?style=for-the-badge&logo=localstack&logoColor=white)
![GitHub Actions](https://img.shields.io/badge/GitHub%20Actions-CI-2088FF?style=for-the-badge&logo=githubactions&logoColor=white)

**Quality tooling**

![uv](https://img.shields.io/badge/uv-workspace-DE5FE9?style=for-the-badge&logo=uv&logoColor=white)
![Ruff](https://img.shields.io/badge/Ruff-lint%20%2B%20format-D7FF64?style=for-the-badge&logo=ruff&logoColor=black)
![Pyright](https://img.shields.io/badge/pyright-strict-1f6feb?style=for-the-badge&logo=python&logoColor=white)
![pytest](https://img.shields.io/badge/pytest-Hypothesis%20%2B%20syrupy-0A9EDC?style=for-the-badge&logo=pytest&logoColor=white)
![Testcontainers](https://img.shields.io/badge/Testcontainers-real%20Postgres-9B1FD4?style=for-the-badge&logo=testcontainers&logoColor=white)
![Material for MkDocs](https://img.shields.io/badge/Material%20for%20MkDocs-docs%20site-526CFE?style=for-the-badge&logo=materialformkdocs&logoColor=white)

**Planned** *(see the [roadmap](#-roadmap))*

![AWS Lambda](https://img.shields.io/badge/AWS%20Lambda-P6-4b5563?style=for-the-badge&logo=awslambda&logoColor=white)
![Amazon Cognito](https://img.shields.io/badge/Cognito-P6-4b5563?style=for-the-badge&logo=amazoncognito&logoColor=white)
![AWS CDK](https://img.shields.io/badge/AWS%20CDK-P6-4b5563?style=for-the-badge&logo=amazonaws&logoColor=white)
![OpenAI](https://img.shields.io/badge/OpenAI%20embeddings-P5-4b5563?style=for-the-badge&logo=openai&logoColor=white)
![LangGraph](https://img.shields.io/badge/LangGraph-P7-4b5563?style=for-the-badge&logo=langchain&logoColor=white)
![Google ADK](https://img.shields.io/badge/Google%20ADK-P7-4b5563?style=for-the-badge&logo=google&logoColor=white)
![Streamlit](https://img.shields.io/badge/Streamlit-P7-4b5563?style=for-the-badge&logo=streamlit&logoColor=white)
![Locust](https://img.shields.io/badge/Locust-P6-4b5563?style=for-the-badge&logo=locust&logoColor=white)

</div>

<br>

<img src="docs/assets/divider.svg" alt="" width="100%">

## 🚀 Quick start

Replicate the whole project on a laptop. You need [**uv**](https://docs.astral.sh/uv/), [**Docker**](https://docs.docker.com/get-docker/) (about 8 GB of memory available to it) and **git**; uv installs Python 3.13 for you.

```bash
# 1. Get the code and every workspace package
git clone https://github.com/sourav-dhar/ledgerlens-mcp && cd ledgerlens-mcp
uv sync --all-packages                      # Python 3.13 + all dependencies, locked
uv run pre-commit install --install-hooks   # format, lint, types, secret scan, commit-message check

# 2. Prove your checkout is healthy (what CI runs on every push)
uv run poe check                            # ruff + pyright --strict + fast tests
uv run poe test-all                         # + integration tests on real Postgres and DynamoDB (Docker)

# 3. Run the whole stack with an identity provider configured
uv run poe up-e2e                           # gateway :8700 · core API :8701 · screening sim :8702 · DynamoDB :4566
uv run poe seed                             # migrate, load 5,000 Customers (about 3 min), prove the ledger balances

# 4. Exercise it end to end, against the real containers
uv run poe test-e2e                         # every tool and Role, limits, shedding, fail-soft, audit

# 5. Read the docs site locally, and stop the stack
uv run poe docs                             # http://127.0.0.1:8000
uv run poe down
```

> The end-to-end tests write a few rows (a review, a dispute, audit records) to the local database. Reset it with `docker compose down -v && uv run poe up-e2e && uv run poe seed`.

**See a call for yourself.** The gateway refuses every call without a verified token, so a bare `curl` is answered `401` with a `WWW-Authenticate` challenge pointing at the discovery metadata:

```bash
curl -si localhost:8700/mcp -H 'Content-Type: application/json' -H 'Accept: application/json, text/event-stream' \
  -d '{"jsonrpc":"2.0","id":1,"method":"tools/call","params":{"name":"get_service_health","arguments":{}}}' | head -n 5
curl -s localhost:8700/.well-known/oauth-protected-resource/mcp | python3 -m json.tool
```

To call tools as a Role, use the end-to-end harness: [`tests/e2e/conftest.py`](tests/e2e/conftest.py) serves a JWKS and mints a token per principal, and [`tests/e2e/test_tool_matrix.py`](tests/e2e/test_tool_matrix.py) shows each tool called through a real MCP client. A client built on [FastMCP](https://gofastmcp.com) connects like this:

```python
from fastmcp import Client

async with Client(
    "http://127.0.0.1:8700/mcp", auth=ACCESS_TOKEN
) as client:  # a verified access token
    accounts = await client.call_tool("list_accounts", {"customer_id": "cus_01…"})
```

<details>
<summary><b>⌨️ Every task</b> (<code>uv run poe &lt;task&gt;</code>)</summary>

| Task | What it does |
|---|---|
| `check` | Lint, strict type check and the fast tests: the gate before every commit |
| `fmt` · `lint` · `typecheck` | Ruff format, Ruff lint, `pyright --strict` |
| `test` · `test-all` | Fast unit and tool tests · everything but e2e, with the combined coverage report |
| `test-integration` | Migrations, repositories and AWS adapters against real containers (Docker) |
| `up` · `up-e2e` · `down` | Start the stack (no identity provider) · start it with one for the e2e tests · stop either |
| `migrate` · `seed` · `seed-data` | Bring the database to the latest schema · migrate and load the dataset · load only (`--scale 0.1` for a tenth) |
| `test-e2e` | The end-to-end suite against the running stack |
| `docs` · `docs-check` | Preview the docs site · parse every Mermaid diagram |
| `readme-assets` | Regenerate this README's animated diagrams |
| `tunnel` | Expose the local gateway with ngrok (development only) |

</details>

<details>
<summary><b>⚙️ Gateway settings</b> (environment variables)</summary>

| Variable | Default | Meaning |
|---|---|---|
| `CORE_API_URL` · `INTERNAL_SIGNING_KEY` | `http://127.0.0.1:8001` · unset | Where core-api is, and the key requests to it are signed with (at least 32 bytes) |
| `JWT_ISSUER` · `JWT_JWKS_URI` · `PUBLIC_URL` | unset | The identity provider: all three or none. With none, every tool call is refused (`unauthenticated`) |
| `JWT_AUDIENCE` | unset | Required `aud`; unset for Cognito access tokens, which carry none unless resource binding is on |
| `RATE_LIMIT_TABLE` | unset | DynamoDB table for the shared buckets; unset, each instance limits by itself |
| `PRINCIPAL_PER_MINUTE` · `PRINCIPAL_BURST` | `60` · `20` | One verified principal's fair share |
| `CLIENT_PER_MINUTE` · `CLIENT_BURST` | `300` · `100` | The ceiling of everyone behind one OAuth client |
| `MAX_IN_FLIGHT` | `64` | MCP requests one instance answers at once before it sheds the next with `503` |
| `AUDIT_TIMEOUT_S` | `1.0` | The longest a call waits for its audit record |
| `CURSOR_KEYS` | unset | Comma-separated keys that sign pagination cursors |
| `MACHINE_CLIENT_ROLES` | `{}` | JSON map of service client to Role |
| `JWT_ALLOW_INSECURE_JWKS` | `false` | **Local only:** accept a plain-http JWKS (the e2e stack needs it; a deployment never sets it) |

</details>

<br>

<img src="docs/assets/divider.svg" alt="" width="100%">

## 🗺 Roadmap

<img src="docs/assets/roadmap.svg" alt="Roadmap: phases P0 to P3 shipped, P4 next, P5 to P8 planned" width="100%">

| Phase | Scope | Status |
|---|---|---|
| **P0** | Repository, uv workspace, CI/CD, hardened Docker image, design docs, ADRs | ✅ shipped |
| **P1** | Deterministic synthetic data generator, schema and migrations, `poe seed` | ✅ 5,000 Customers, 10.7 M rows, ledger reconciles |
| **P2** | Core Banking API: customers, accounts, ledger, KYC, AML, disputes | ✅ 17 routes behind signed requests, idempotent writes, PAN envelope encryption |
| **P3** | MCP gateway: tools, resources, prompts, OAuth, masking, limits, audit | ✅ 16 of 17 tools live, JWT discovery, DynamoDB rate limits, load shedding, audit, end-to-end suite in CI |
| **P4** | Resilience toolkit (deadlines, retries with budget, circuit breakers, bulkheads), chaos mode, screening vendor simulator, `screen_entity` | 🔜 **next** |
| P5 | 85-document SOP corpus, SQS ingestion, hybrid retrieval, RAG evals | planned |
| P6 | AWS CDK, OIDC deploys, CodeDeploy canaries, Cognito, load and SLO tests | planned |
| P7 | LangGraph and Google ADK agents, Streamlit console, demo | planned |
| P8 | Showcase polish: docs site, walkthrough | planned |

The plan and its amendments: [`docs/plans/`](docs/plans/CHANGELOG.md).

<br>

<img src="docs/assets/divider.svg" alt="" width="100%">

## 📁 Repository layout

```text
services/      core-api (FastAPI) · mcp-gateway (FastMCP) · screening-sim (FastAPI)
packages/      kosha-domain (money, IDs, lifecycles, validators, signing, vault) · kosha-datagen (synthetic data)
tests/         e2e (the running stack) · support (shared fixtures: Postgres, LocalStack, identity provider)
docker/        one multi-stage image recipe for every service (Lambda Web Adapter) · LocalStack init
docs/          plans · architecture (HLD + 10 LLDs) · ADRs · diagrams · MkDocs site · README assets
scripts/       Mermaid checker · README asset generator
.github/       CI (lint, types, tests, integration, e2e, images, scans), docs, release workflows · Dependabot
compose.yaml   the local stack · compose.e2e.yaml adds an identity provider for the end-to-end tests
```

<br>

<img src="docs/assets/divider.svg" alt="" width="100%">

## 🤝 Contributing

Contributions are welcome: bug reports, design discussion, and pull requests. The short version is below; [`CONTRIBUTING.md`](CONTRIBUTING.md) has the detail.

**Workflow**

1. **Read first:** the relevant [design doc](docs/architecture/index.md), the [ADRs](docs/adr/index.md) (a rejected option stays rejected unless a new ADR supersedes it) and the [glossary](GLOSSARY.md). Use its terms in code, tests and commit messages.
2. **Branch** from an up-to-date `main`: `feat/p4-<slug>` for a feature, `fix/<slug>` for a fix. `main` is protected: changes reach it only through pull requests with every check green.
3. **Test first.** Write a failing test through the public interface, make it pass with the smallest change, then refactor. Each tool ships with its failure matrix: auth, scopes, masking per role, bad input, not found, timeouts, rate limit, idempotency.
4. **Keep the gates green** before you push: `uv run poe check` (ruff, `pyright --strict` at zero errors, pytest with warnings as errors) and, if you touched a database or AWS adapter, `uv run poe test-all`. Coverage is gated at 90% per package.
5. **Commit** as [Conventional Commits](https://www.conventionalcommits.org): `type(scope): summary`, where the scope is a service (`mcp-gateway`, `core-api`) or `docker`, `compose`, `plans`, `adr`, `ci`. The body says *why*. One logical change per commit.
6. **Open a pull request.** CI runs lint and types, tests with coverage, integration tests, the end-to-end suite, a dependency audit, a secret scan, image builds with smoke tests and a Trivy scan. Merge is a rebase, so history stays linear.

**Design changes**

| If you are… | Do this |
|---|---|
| Making a hard-to-reverse or surprising decision | Add an [ADR](docs/adr/index.md) |
| Changing the plan (adding a tool, moving scope between phases) | Add a new plan version and a row in the [plans changelog](docs/plans/CHANGELOG.md): accepted plans are superseded, not rewritten |
| Changing a component's design | Update its LLD in the same pull request |
| Changing a tool, resource, prompt or API schema | Review the contract snapshot diff (`pytest --snapshot-update`): it must be intentional |

**Keeping this README current.** The animated diagrams are generated by [`scripts/readme_assets.py`](scripts/readme_assets.py): the version, tool count and ADR count are read from the repo, and the few measured numbers (tests, coverage, rows) are in its `FACTS` block. When a feature or phase lands, update the progress table above, the `FACTS`, and run `uv run poe readme-assets`.

Found a vulnerability? Please read [`SECURITY.md`](SECURITY.md) and report it privately.

<br>

<img src="docs/assets/divider.svg" alt="" width="100%">

## 📚 Documentation

| | |
|---|---|
| 🌐 **[Docs site](https://sourav-dhar.github.io/ledgerlens-mcp/)** | Everything below, rendered, with search |
| 🏛 **[High-level design](docs/architecture/hld.md)** | Context, containers, request lifecycle, SLOs, failure handling |
| 🔬 **[Low-level designs](docs/architecture/index.md)** | `mcp-gateway` · `core-api` · data model · resilience · security · RAG pipeline · async messaging · observability · deployment · datagen |
| ⚖️ **[Decisions (18 ADRs)](docs/adr/index.md)** | Why Lambda over Fargate, why HMAC between services, why one Role per principal, and more |
| 🗓 **[Plans](docs/plans/CHANGELOG.md)** | v1.0 architecture, v1.1 system-design hardening, v1.2 account listing |
| 📖 **[Glossary](GLOSSARY.md)** | The domain language, with the synonyms to retire |
| 🧭 **[HANDOFF](HANDOFF.md) · [MEMORY](MEMORY.md)** | Where the build stands, and the lessons learned along the way |

<br>

---

<div align="center">
<sub>Kosha Financial, its staff and its customers are fictional; all data is synthetic. Real regulations are cited for realism only: nothing here is legal or compliance advice.<br>MIT licensed · built by <a href="https://github.com/sourav-dhar">Sourav Dhar</a></sub>
</div>
