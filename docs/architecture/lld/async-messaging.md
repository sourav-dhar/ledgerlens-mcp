# LLD — Async messaging

Two asynchronous flows, both on Amazon SQS standard queues with dead-letter queues:

| Flow | Producer | Queue | Consumer |
|---|---|---|---|
| Document ingestion | S3 `ObjectCreated` notifications | `ingest-queue` → `ingest-dlq` | `ingest-worker` |
| Domain events | `outbox-relay` reading `ops.outbox` | `domain-events` → `domain-events-dlq` | `events-worker` |

Kafka is not used: there is no high-throughput streaming need, and MSK is not available on the project's plan.

## 1. Transactional outbox

A business write and the event announcing it must not diverge. Writing to SQS inside a database transaction cannot be atomic, so the event is written to `ops.outbox` in the same transaction and published afterwards.

```mermaid
sequenceDiagram
    autonumber
    participant G as mcp-gateway
    participant C as core-api
    participant P as PostgreSQL
    participant R as outbox-relay
    participant Q as SQS domain-events
    participant W as events-worker

    G->>C: POST /v1/disputes (idempotency key)
    C->>P: BEGIN
    C->>P: INSERT ops.disputes
    C->>P: INSERT ops.outbox (DisputeRaised)
    C->>P: COMMIT
    C-->>G: 201 Created

    loop every 10 s (EventBridge Scheduler) and on demand
        R->>P: SELECT ... FROM ops.outbox WHERE published_at IS NULL ORDER BY created_at LIMIT 50 FOR UPDATE SKIP LOCKED
        R->>Q: SendMessageBatch (event_id as message attribute)
        Q-->>R: Successful / Failed entries
        R->>P: UPDATE ops.outbox SET published_at = now() WHERE event_id IN (successful)
        R->>P: COMMIT
    end

    Q->>W: ReceiveMessage (batch)
    W->>P: INSERT ops.processed_events (event_id) ON CONFLICT DO NOTHING
    alt first delivery
        W->>P: Apply effect (start TAT timer, enqueue review), COMMIT
    else duplicate delivery
        W->>W: Skip, ack
    end
```

*Notice: the relay may publish an event twice (crash after send, before marking), so the consumer, not the queue, guarantees the effect happens once.*

| Property | How it is achieved |
|---|---|
| No lost events | Event row commits with the business row |
| No phantom events | Rolled-back transactions leave no outbox row |
| Parallel relays are safe | `FOR UPDATE SKIP LOCKED` |
| Ordering | Best-effort by `created_at`; consumers do not depend on order (each event carries the full state they need) |
| Exactly-once effect | At-least-once delivery + `ops.processed_events` dedupe table keyed by `event_id` (revision 0008), kept 30 days: longer than DLQ retention plus redrive time |

## 2. Event envelope

```json
{
  "event_id": "evt_01JD3K5Z8Q3W6X2N4P7R9T1V0B",
  "event_type": "DisputeRaised",
  "event_version": 1,
  "aggregate_type": "dispute",
  "aggregate_id": "dsp_01JD3K5Z7M2B8C4D6F8H0J2K4L",
  "occurred_at": "2026-11-12T09:14:03.512Z",
  "trace_id": "4bf92f3577b34da6a3ce929d0e0e4736",
  "payload": { "txn_id": "txn_...", "reason_code": "credit_not_received", "tat_due_at": "..." }
}
```

| Event | Emitted by | Consumer effect |
|---|---|---|
| `DisputeRaised` | `raise_dispute` | Compute TAT, schedule reminder, auto-reverse eligible `failed_but_debited` UPI disputes |
| `TransactionFlagged` | `flag_transaction_for_review` | Create review queue entry, escalate to AML when risk score ≥ threshold |
| `DocumentIngested` | `ingest-worker` | Refresh KB statistics for `get_service_health` |

`trace_id` carries the originating request's trace so an asynchronous effect appears in the same trace.

## 3. Queue configuration

| Setting | `ingest-queue` | `domain-events` | Reason |
|---|---|---|---|
| Visibility timeout | 360 s | 60 s | AWS guidance: at least 6 × the consumer Lambda timeout |
| Consumer Lambda timeout | 60 s | 10 s | |
| Batch size | 5 | 10 | |
| `ReportBatchItemFailures` | on | on | Only failed messages return to the queue |
| `maxReceiveCount` | 8 | 5 | Then moved to the DLQ. For `ingest-queue`, eight receives with backoffs of 30 s to 15 min ride out about 45 minutes of outage (three would park everything after about 3.5 minutes); a permanent failure still parks in seconds, because it returns at once |
| DLQ retention | 14 days | 14 days | Time to investigate and redrive |
| Encryption | SSE-SQS | SSE-SQS | |
| Long polling | 20 s | 20 s | Fewer empty receives |

## 4. Poison messages

```mermaid
flowchart LR
    q[["queue"]] --> c["consumer"]
    c -->|"success"| ack["delete message"]
    c -->|"transient error"| retry["return to queue<br/>(visibility timeout)"]
    retry --> q
    c -->|"permanent error<br/>(schema invalid, unknown type)"| dlqnow["log + let it fail<br/>until maxReceiveCount"]
    q -->|"receive count exceeded"| dlq[["DLQ"]]
    dlq --> alarm["CloudWatch alarm<br/>messages visible > 0"]
    alarm --> fix["fix cause"]
    fix --> redrive["SQS redrive to source queue"]
    redrive --> q
```

*Notice: the DLQ is a holding area, not a graveyard; every DLQ message triggers an alarm and is redriven once the cause is fixed.*

| Error class | Example | Handling |
|---|---|---|
| Transient | OpenAI `429`, Postgres connection reset | Raise after `ChangeMessageVisibility` to `min(30 s × 2^(receive count − 1), 15 min)`, so a short outage retries with backoff instead of exhausting `maxReceiveCount` (resilience §10) |
| Permanent | Malformed envelope, unknown `event_type`, document without header block | Log with `event_id`, return at once (visibility 0); reaches DLQ after `maxReceiveCount` |
| Duplicate | Same `event_id` delivered twice | Dedupe table; ack without effect |

**As built for the ingest queue (P5).** `ingest_worker.consumer.Consumer.handle` takes Lambda's SQS event and returns `batchItemFailures`; the Lambda handler (`ingest_worker.handler.handler`) passes Lambda's clock so a record is not started with less than 15 s left. For each object a notification announces:

1. A key that is a folder marker or not a corpus format (`.md`, `.pdf`, `.docx`, `.html`, `.yaml`), or an object deleted before it is read, is acknowledged and logged, not parked.
2. The event's id is looked up in `ops.processed_events` (as `kosha_ingest`, on the connection the ingest then uses) before the object is read, so a redelivery costs no download or parse.
3. The object is read no further than 10 MB (its `ContentLength` is checked first) and prepared in a child process whose address space (1.5 GB) and CPU time (20 s) are capped by `setrlimit`, and whose answer is capped at 64 MB (`ingest_worker.sandbox`). A child stopped by a limit or killed by a signal is a refused file; a parser bug a file triggers is a refusal too; a child that exits before reading (it could not start) is transient. The read is also given only the invocation's remaining time less 5 s for the write: a read cut short by that deadline (`ReadDeadline`) returns its message at once for an invocation with time to spare, because the file was not at fault. Children fork from a server that has imported the parsers and the entry point, about 30 ms a file. The limits contain resource use; they are not privilege separation (the child has the worker's environment).
4. `ingest()` takes the doc code's advisory lock, records the event in `ops.processed_events` in the same transaction as the write, and asks S3 whether the object still has the ETag the event announced: an event overtaken by a newer upload of the key writes nothing (`stale`), because the newer upload's own event will.

A permanent failure (`UnreadableDocument`, a malformed notification) sets the visibility to 0, so the message parks after `maxReceiveCount` quick receives; anything else is transient and hides it for `min(30 s × 2^(receive count − 1), 15 min)`. A refused `ChangeMessageVisibility` is logged and the batch carries on (the message returns when its visibility ends). An S3 notification has no `event_id`, so the consumer derives one (`evt_` plus 26 Crockford characters from a SHA-256 of bucket, key, sequencer, ETag, version and event time): the same notification delivered twice names the same event, and a new upload of a key never does (LocalStack repeats the sequencer, so it cannot be the only part). S3's `s3:TestEvent` is acknowledged and ignored. S3 and SQS calls give up after two attempts of at most 5 s to connect and 10 s per read; the database connect after 5 s, a statement after 30 s and a lock wait after 10 s. These bound each call. The read, the one step that can take long, is bounded by the invocation's remaining time, and a record is not started with less than 15 s left, so a batch ends inside its invocation. Locally the `ingest-worker` container runs `python -m ingest_worker poll`, which waits for the queue to exist, long-polls, calls the same method, deletes what it handled, touches a heartbeat its health check reads, and retries an unreachable queue instead of exiting.

## 5. Testing

| Test | Tooling |
|---|---|
| Outbox row written iff business row written (including rollback paths) | testcontainers Postgres |
| Relay publishes, marks, and tolerates send failures | LocalStack SQS |
| Consumer idempotency under duplicate delivery | LocalStack S3 and SQS: the same notification sent again after its object changed (✅ P5) |
| Poison message reaches DLQ after N receives | LocalStack, eight quick receives, then a fix, `redrive`, and the redriven event acknowledged (✅ P5) |
| Transient failure backs off with the receive count | LocalStack, a refused database connection injected twice (✅ P5) |
| Concurrent relays do not double-publish within one poll | Two relay tasks, `SKIP LOCKED` assertions |
