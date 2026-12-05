# LLD — `screening-sim`

`screening-sim` stands in for the third-party sanctions and PEP screening vendor that a bank calls before onboarding a Customer or approving a payee. It exists so the gateway has a real network dependency that is slow, flaky or silent on demand: the vendor breaker, retry, timeout and `status: deferred` degradation are proved against it, not against a mock. All names it holds are invented; no real person or organisation is on any list.

## 1. Contract

One endpoint carries the screening; everything else is a probe or a test knob.

```
POST /v1/screen        {"name": "Borislav Grundmann"}
```

| Request field | Rule |
|---|---|
| `name` | String, 1 to 200 characters after trimming. Extra fields are rejected |

```json
{
  "vendor_ref": "VND-7a0a19f81b",
  "decision": "true_match",
  "matches": [
    {"list_source": "UN_SC", "matched_name": "Borislav Grundmann", "match_score": 1.0}
  ],
  "screened_at": "2026-12-05T10:30:00Z"
}
```

| Field | Meaning |
|---|---|
| `vendor_ref` | `VND-` plus the first 10 hex characters of the SHA-256 of the normalised name, lower case. The same name always gets the same reference |
| `decision` | `true_match` if any score is at least 0.92; else `potential_match` if any is at least 0.75; else `clear` |
| `matches` | Entries scoring at least 0.75, best first, at most 5. Empty when `clear` |
| `matches[].list_source` | `UN_SC`, `OFAC_SDN`, `MHA_UAPA` or `INTERNAL_PEP` |
| `matches[].match_score` | 0 to 1, rounded to 3 places |
| `screened_at` | UTC, from an injectable clock |

Errors share the shape every Kosha service uses, `{"error": {"code", "message"}}`:

| Status | `code` | When |
|---|---|---|
| 400 | `invalid_argument` | Missing, empty, blank, over-long or non-string `name`, an unknown field, or a body that is not JSON |
| 503 | `unavailable` | The chaos error rate fired (below). Carries `Retry-After: 1` |

`GET /healthz` and `GET /readyz` are the usual probes. The committed OpenAPI snapshots (`tests/__snapshots__`) are the reviewed contract.

## 2. Matching

```mermaid
flowchart LR
    name["name"] --> norm["normalise<br/>casefold · drop punctuation<br/>collapse spaces"]
    norm --> direct["ratio as written"]
    norm --> sorted["ratio with words sorted"]
    direct --> best["best of the two,<br/>per list entry"]
    sorted --> best
    best --> cut["keep >= 0.75<br/>best first, top 5"]
    cut --> decide["decision"]
```

*Notice: the word-sorted comparison is what lets "Grundmann Borislav" match "Borislav Grundmann" with a perfect score; the as-written ratio alone would score it well below the 0.75 line.*

The ratio is `difflib.SequenceMatcher`: twice the characters in matching blocks over the combined length. "kasimir novak" against "kasimir vondrak" shares 11 characters of 28, so 0.786 (`potential_match`). The lists (`watchlists.py`) hold about a dozen names each, plus a family of near-identical `INTERNAL_PEP` entries that exercises the cap of five. The scoring is deterministic by design: a resilience test must be able to say what the vendor will answer.

## 3. Chaos knobs

These simulate a failing vendor. They act on `POST /v1/screen` only; probes and the admin routes never feel them, so an orchestrator can still see the process is alive while the vendor misbehaves.

| Route | Effect |
|---|---|
| `GET /admin/chaos` | The current knobs |
| `PUT /admin/chaos` | Sets all knobs; any left out return to their defaults |
| `DELETE /admin/chaos` | Switches every knob off |

| Knob | Default | On `POST /v1/screen` |
|---|---|---|
| `latency_ms` | `0` | Sleeps this long first, then continues |
| `hang` | `false` | Waits for an hour (cancelled by the caller's timeout long before), so the call never answers |
| `error_rate` | `0.0` | With this probability, answers 503 `unavailable` with `Retry-After: 1` |

Order: latency, then hang, else the error roll. A knob out of range (negative latency, a rate outside 0 to 1, an unknown knob) is a 400 and changes nothing.

**Off by default.** The whole `/admin/chaos` surface is mounted only when `CHAOS_ADMIN_ENABLED=true`; otherwise those paths are plain 404s and the knobs cannot be set. The simulator runs as a deployed Lambda, and an unauthenticated switch that breaks it must not exist there unless someone asked for it. Local compose and the resilience demos turn it on; a deployed environment turns it on only for an exercise. The gateway's own signed chaos header ([resilience §9](resilience.md)) is the route for scenarios that go through the gateway; these knobs are for those that must not depend on it.

## 4. How the gateway uses it

The gateway's `screening` client calls `POST /v1/screen` behind its own bulkhead, breaker and retry (attempt cap 1.5 s, 2 attempts, bulkhead 8, breaker on 10 calls at 50%, open for 30 s: [resilience §1](resilience.md)). `screen_entity` turns the vendor's answer into its tool result; when the breaker is open or the attempts are spent it answers `status: "deferred"` instead of failing ([resilience §8](resilience.md)). A 503 with `Retry-After` is a retryable failure; a 400 is the gateway's own bug and is not retried.

Typical drills, with `CHAOS_ADMIN_ENABLED=true`:

| Set | Observe |
|---|---|
| `{"latency_ms": 3000}` | The attempt timeout fires; the retry budget and then the breaker take over |
| `{"error_rate": 1.0}` | Retries exhaust, the breaker opens, `screen_entity` answers `deferred` |
| `{"hang": true}` | Only the timeout saves the caller; the bulkhead stops hung calls piling up |
| `DELETE` | The breaker half-opens after its open duration and closes again |

## 5. Settings

| Variable | Default | Purpose |
|---|---|---|
| `HOST` | `127.0.0.1` | Containers set `0.0.0.0` |
| `PORT` | `8002` | What the Lambda Web Adapter forwards to |
| `LOG_LEVEL` | `info` | Uvicorn log level |
| `CHAOS_ADMIN_ENABLED` | `false` | Mounts `/admin/chaos` |

`create_app(settings, *, clock, sleep, random)` takes the clock, the sleep and the dice as arguments, so the tests assert recorded sleeps and force rolls instead of waiting or flaking.
