# Diagrams

Hand-drawn [Excalidraw](https://excalidraw.com) diagrams of the system. Each `.excalidraw` source sits next to its rendered SVG, so they can be edited at excalidraw.com (*Open → choose the file*) and re-rendered. They are generated from [`generate_excalidraw.py`](https://github.com/sourav-dhar/ledgerlens-mcp/blob/main/docs/diagrams/generate_excalidraw.py) so layout stays consistent.

## System architecture

Clients reach the gateway through CloudFront and API Gateway; the Lambdas run in private subnets next to PostgreSQL, with egress through a NAT instance. The gateway calls the screening vendor simulator directly, with its own breaker and quota; the simulator has no private dependencies, so it runs outside the VPC. This is the P6 target deployment; locally the same pieces run under Docker Compose.

![System architecture](system-architecture.svg)

## Request lifecycle

One tool call through the nine gates of the gateway pipeline: load shedding, authentication, rate limit, authorization, chaos (only when enabled), deadline, tool, masking and audit, with what each refuses with and the policy (bulkhead, breaker, retry, deadline) around the core-api call.

![Request lifecycle](request-lifecycle.svg)

## Circuit breaker

Closed, open, half-open and forced-open states and the conditions that move between them: a full window at 50% failures opens it, three probes in a row close it, an operator flag in DynamoDB forces it open on every instance, and a timeout the caller's budget caused is no outcome.

![Circuit breaker](circuit-breaker.svg)

## RAG pipeline

Ingestion through SQS into pgvector, and hybrid retrieval with a full-text fallback.

![RAG pipeline](rag-pipeline.svg)

## CI/CD pipeline

From pull request to a canary release that promotes itself or rolls back on alarms.

![CI/CD pipeline](cicd-pipeline.svg)
