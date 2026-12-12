# Plans changelog

| Version | Date | Status | Summary |
|---|---|---|---|
| [v1.4](v1.4-p6-delivered-in-four-slices.md) | 2026-12-12 | **Accepted** | Splits P6 into four slices (P6a to P6d), each with its own exit, and records the agreed test seams for infrastructure |
| [v1.3](v1.3-worker-recovery-rows-follow-the-workers.md) | 2026-12-05 | **Accepted** | Moves the four worker-dependent self-healing rows out of P4 (consumer backoff, DLQ and duplicate delivery to P5, outbox relay to P6) and narrows P4's exit to the rows that have code to run in it |
| [v1.2](v1.2-list-accounts-tool.md) | 2026-12-05 | **Accepted** | Adds the `list_accounts` tool (and its core-api route) so an agent can get from a Customer to an Account |
| [v1.1](v1.1-system-design-hardening.md) | 2026-11-18 | **Accepted** (amended by v1.2, v1.3) | Layered, weighted, fail-soft rate limiting; self-healing catalogue; RPO/RTO, caching, retention, capacity; idempotency end to end; phase scope for each |
| [v1.0](v1.0-architecture.md) | 2026-11-12 | **Accepted** (amended by v1.1, v1.2, v1.3) | Full architecture, tooling verdicts, SLOs, test strategy, delivery phases |
| [v0.2](v0.2-data-model-and-corpus.md) | 2026-11-12 | Accepted | PostgreSQL schemas, status lifecycles, data volumes, 85-document corpus |
| [v0.1](v0.1-discovery.md) | 2026-11-11 | Superseded | Discovery brief and how decisions evolved |
