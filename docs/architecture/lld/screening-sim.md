# LLD — `screening-sim`

`screening-sim` stands in for the third-party sanctions and PEP screening vendor that a bank calls before onboarding a Customer or approving a payee. It exists so the gateway has a real network dependency that is slow, flaky or silent on demand: the vendor breaker, retry, timeout and `status: deferred` degradation are proved against it, not against a mock. All names it holds are invented; no real person or organisation is on any list.

## 1. Contract

One endpoint carries the screening; everything else is a probe or a test knob.

```
POST /v1/screen        {"name": "Borislav Grundmann"}
```

| Request field | Rule |
|---|---|
| `name` | String, 1 to 200 characters after trimming, with at least one letter or digit once normalised. Extra fields are rejected, and types are strict (a number is not a name) |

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
| `decision` | `true_match` if any score is at least 0.92; else `potential_match` if any is at least 0.75; else `clear`. The thresholds compare the **rounded** score, so what a caller sees is what decided |
| `matches` | Entries scoring at least 0.75, best first, at most 5. Ties keep list order (`UN_SC`, `OFAC_SDN`, `MHA_UAPA`, `INTERNAL_PEP`, each in the order written). Empty when `clear` |
| `matches[].list_source` | `UN_SC`, `OFAC_SDN`, `MHA_UAPA` or `INTERNAL_PEP` |
| `matches[].match_score` | 0 to 1, rounded to 3 places |
| `screened_at` | UTC, from an injectable clock |

Errors share the shape every Kosha service uses, `{"error": {"code", "message"}}`:

| Status | `code` | When |
|---|---|---|
| 400 | `invalid_argument` | Missing, empty, blank, over-long or non-string `name`, an unknown field, a body that is not JSON, or a `name` with no letters or digits (`"!!!"`, a lone zero-width space): such a name cannot be screened, so it is refused rather than answered `clear` |
| 503 | `unavailable` | The chaos error rate fired (below). Carries `Retry-After: 1` |

Validation runs before the chaos knobs: a bad request is a 400 whatever the knobs say. `GET /healthz` and `GET /readyz` are the usual probes. The OpenAPI document references an `ErrorResponse` schema for the 400 and 503 and documents no 422 (FastAPI's default is removed: it is never sent); the committed snapshots (`tests/__snapshots__`) are the reviewed contract.

## 2. Matching

```mermaid
flowchart LR
    name["name"] --> norm["normalise<br/>NFKD · casefold · drop marks<br/>and punctuation · collapse spaces"]
    norm --> direct["ratio as written"]
    norm --> sorted["ratio with words sorted"]
    direct --> best["best of the two,<br/>per list entry"]
    sorted --> best
    best --> cut["keep >= 0.75<br/>best first, top 5"]
    cut --> decide["decision"]
```

*Notice: the word-sorted comparison is what lets "Grundmann Borislav" match "Borislav Grundmann" with a perfect score; the as-written ratio alone would score it well below the 0.75 line.*

Normalisation makes every spelling of one name comparable: NFKD turns full-width letters into plain ones and splits accents off, which are then dropped with the punctuation, and `casefold` (not `lower`) folds "ß" to "ss". Precomposed, decomposed and full-width forms of a name therefore get the same score and the same `vendor_ref`.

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
| `latency_ms` | `0` | Sleeps this long first, then continues. At most 60 000 (a minute); `hang` is the knob for forever |
| `hang` | `false` | Waits for an hour, or until the client disconnects, whichever comes first, so the call never answers in practice |
| `error_rate` | `0.0` | With this probability, answers 503 `unavailable` with `Retry-After: 1` |

Order: latency, then hang, else the error roll. A knob out of range or of the wrong type (negative or over-long latency, a rate outside 0 to 1, `"yes"` for `hang`, an unknown knob) is a 400 and changes nothing.

**A hang ends with its caller.** The handler races the sleep against the client's disconnect, so a caller that times out frees the request at once, and the server stops within 5 seconds of being told to (`timeout_graceful_shutdown`). Behind the Lambda Web Adapter the invocation outlives a vanished caller, so there the function timeout is the bound, and the invocation is billed until then; that is one more reason the knobs are not offered on Lambda.

**Off by default.** The whole `/admin/chaos` surface is mounted only when `CHAOS_ADMIN_ENABLED=true`; otherwise those paths are plain 404s and the knobs cannot be set. The simulator runs as a deployed Lambda, and an unauthenticated switch that breaks it must not exist there unless someone asked for it. Local compose (`compose.yaml` sets it) and the tests turn it on.

**Never on Lambda.** When `AWS_LAMBDA_FUNCTION_NAME` is set, `/admin/chaos` stays unmounted even if `CHAOS_ADMIN_ENABLED=true`, and the service logs a warning at startup saying why: each Lambda instance would hold its own knobs, so a PUT would reach one instance of many, and nothing authenticates the caller of a switch that breaks the service. Drills against the deployed stack use the gateway's signed chaos header ([resilience §9](resilience.md)); these knobs are for local runs and for scenarios that must not depend on the gateway.

## 4. How the gateway will use it (planned)

*Planned: the gateway's `screening` client and the `screen_entity` tool are in review (PR #54) and not yet on `main`; this section is the design they are written against.*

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
| `CHAOS_ADMIN_ENABLED` | `false` | Mounts `/admin/chaos` (ignored on Lambda) |
| `AWS_LAMBDA_FUNCTION_NAME` | unset | Set by the Lambda runtime; its presence refuses the chaos admin |

`create_app(settings, *, clock, sleep, random)` takes the clock, the sleep and the dice as arguments, so the tests assert recorded sleeps and force rolls instead of waiting or flaking.
