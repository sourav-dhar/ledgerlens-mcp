<div align="center">

# LedgerLens MCP

**A production-grade [Model Context Protocol](https://modelcontextprotocol.io) server for a fictional Indian neobank — built the way a regulated fintech would build it.**

[![CI](https://github.com/sourav-dhar/ledgerlens-mcp/actions/workflows/ci.yml/badge.svg)](https://github.com/sourav-dhar/ledgerlens-mcp/actions/workflows/ci.yml)
[![Docs](https://github.com/sourav-dhar/ledgerlens-mcp/actions/workflows/docs.yml/badge.svg)](https://sourav-dhar.github.io/ledgerlens-mcp/)
[![Release](https://img.shields.io/github/v/release/sourav-dhar/ledgerlens-mcp?sort=semver)](https://github.com/sourav-dhar/ledgerlens-mcp/releases)
[![Python 3.13](https://img.shields.io/badge/python-3.13-3776AB?logo=python&logoColor=white)](https://www.python.org/)
[![uv](https://img.shields.io/endpoint?url=https://raw.githubusercontent.com/astral-sh/uv/main/assets/badge/v0.json)](https://github.com/astral-sh/uv)
[![Ruff](https://img.shields.io/endpoint?url=https://raw.githubusercontent.com/astral-sh/ruff/main/assets/badge/v2.json)](https://github.com/astral-sh/ruff)
[![pyright strict](https://img.shields.io/badge/types-pyright%20strict-1f6feb)](https://github.com/microsoft/pyright)
[![License: MIT](https://img.shields.io/badge/license-MIT-green)](LICENSE)

[**Documentation**](https://sourav-dhar.github.io/ledgerlens-mcp/) · [Architecture](https://sourav-dhar.github.io/ledgerlens-mcp/architecture/hld/) · [Decisions](docs/adr/index.md) · [Glossary](GLOSSARY.md)

</div>

---

AI agents connect to LedgerLens to investigate **customers, payments, KYC and AML alerts** at *Kosha Financial*, take **audited, idempotent write actions**, and search **85 internal SOPs and policies** with cited, permission-aware hybrid retrieval. Every piece of data is synthetic but regulator-realistic: UPI, IMPS and NEFT rails, PAN and Aadhaar handling under the RBI KYC Master Direction, PMLA-style alert typologies.

![LedgerLens system architecture](docs/diagrams/system-architecture.svg)

## Highlights

| | |
|---|---|
| **OAuth 2.1 to the MCP spec** | Protected Resource Metadata (RFC 9728) discovery, Cognito, per-tool scopes, role-based PII masking, append-only audit log |
| **Resilience you can watch** | Deadline propagation, retries with jitter and budgets, circuit breakers, bulkheads, per-client rate limits, idempotency, chaos injection |
| **Hybrid RAG with citations** | pgvector + Postgres full-text fused by reciprocal rank fusion, row-level security on document classification, graceful degradation |
| **Serverless on AWS** | Lambda container images, CDK, keyless OIDC deploys, CodeDeploy canaries with automatic rollback |
| **Supply-chain hygiene** | SHA-pinned actions, digest-pinned images, Trivy and pip-audit gates, gitleaks, Dependabot with cooldown, protected `main` |

## Build progress

Delivered in phases; each phase lands as one reviewed pull request with green CI. Full plan: [`docs/plans/v1.0-architecture.md`](docs/plans/v1.0-architecture.md).

| Phase | Scope | Status |
|---|---|---|
| **P0** | Repository, uv workspace, CI/CD, hardened Docker image, design docs, ADRs | ✅ [v0.2.0](https://github.com/sourav-dhar/ledgerlens-mcp/releases/tag/v0.2.0) |
| **P1** | Deterministic synthetic data generator, PostgreSQL schema and migrations | ✅ Domain, schema, generator, loader and `poe seed` merged; the full 5,000-Customer dataset loads in about 3 minutes (10.7M rows) and the ledger reconciles |
| **P2** | Core Banking API: customers, accounts, ledger, KYC, AML, disputes | ✅ 16 routes behind signed internal requests, idempotent writes, PAN envelope encryption; failure matrix green (release pending with v0.3.0) |
| **P3** | MCP gateway: tools, resources, prompts, OAuth, masking, audit | 🚧 Foundation merged: structured errors, signed core-api client with same-key write retries, one Role per principal (ADR 0016), declarative masking, signed cursors; customer, KYC, payments, AML-alert, knowledge and write tools live and proven on real data (PAN revealed only on request, audited; transaction search and the alert queue paged by signed cursors; the KB ceiling enforced by row-level security, results capped at 12 KB; every write idempotent and confirmed by the user in either MCP protocol era, ADR 0017; a PII guard test over every tool output; bearer tokens verified over HTTP with a `401` challenge and RFC 9728 metadata, ADR 0018; per-principal and per-client token buckets in DynamoDB, weighted by tool cost, `429` with `RateLimit` headers and fail-soft fallback, ADR 0015; every tool call audited with its arguments hashed, never failing the call; an instance at capacity sheds the next request with `503` before authenticating it; customer and knowledge-base resources and three investigation prompts, held to the same gates as the tools). The exit run against the compose stack next; `screen_entity` waits for P4 |
| P4 | Resilience toolkit, chaos mode, screening vendor simulator | |
| P5 | SOP corpus, SQS ingestion pipeline, hybrid retrieval, RAG evals | |
| P6 | AWS CDK, OIDC deploys, CodeDeploy canaries, end-to-end and load tests | |
| P7 | LangGraph and Google ADK agents, Streamlit console, demo | |
| P8 | Showcase polish: animated infographics, docs site, walkthrough | |

## Quick start

Requires [uv](https://docs.astral.sh/uv/) and Docker.

```bash
git clone https://github.com/sourav-dhar/ledgerlens-mcp && cd ledgerlens-mcp
uv sync --all-packages          # Python 3.13 and every workspace package
uv run poe check                # lint, strict type check, tests
uv run poe test-integration     # migrations and constraints against a real Postgres (Docker)
uv run poe up                   # gateway :8700 · core API :8701 · screening sim :8702
uv run poe migrate              # bring the local database to the latest schema
uv run poe seed                 # migrate, load the synthetic dataset, prove the ledger reconciles
```

Call a tool over MCP Streamable HTTP:

```bash
curl -s localhost:8700/mcp \
  -H 'Content-Type: application/json' -H 'Accept: application/json, text/event-stream' \
  -d '{"jsonrpc":"2.0","id":1,"method":"tools/call","params":{"name":"get_service_health","arguments":{}}}'
```

## Repository layout

```
services/      core-api (FastAPI) · mcp-gateway (FastMCP) · screening-sim (FastAPI)
packages/      kosha-domain (money, IDs, lifecycles, validators) · kosha-datagen (synthetic data)
tests/support/ shared Postgres test container and row helpers
docker/        one multi-stage image recipe for every service (Lambda Web Adapter)
docs/          plans · architecture (HLD + 10 LLDs) · ADRs · diagrams · MkDocs site
.github/       CI, docs, release workflows · Dependabot · templates
```

## Engineering standards

- **Test-first**, with a failure matrix per tool (auth, scopes, masking, timeouts, breaker open, rate limits, idempotency).
- **Strict gates:** ruff, pyright strict at zero errors, pytest with warnings as errors, ≥ 90% coverage per package.
- **Reproducible images:** code-only rebuilds in ~7 s via a bit-for-bit reproducible dependency layer; non-root, read-only, all capabilities dropped.
- **Decisions are written down:** [18 ADRs](docs/adr/index.md), a [domain glossary](GLOSSARY.md) and [versioned plans](docs/plans/CHANGELOG.md).

---

<sub>Kosha Financial, its staff and its customers are fictional; all data is synthetic. Real regulations are cited for realism only — nothing here is legal or compliance advice. MIT licensed.</sub>
