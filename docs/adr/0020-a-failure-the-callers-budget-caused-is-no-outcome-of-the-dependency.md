# A timeout or refusal the caller's budget caused is no outcome of the dependency

The gateway's circuit breakers count timeouts and 5xx as failures of a dependency. A request carries a budget (`min(tool budget, X-Client-Timeout-Ms)`), and each attempt is limited to `min(remaining - margin, attempt cap)`. When the budget sets that limit, an attempt that does not finish says nothing about the dependency, yet it was counted: a client sending a short budget made every attempt time out at what the budget left, and ten such calls opened the breaker of a healthy dependency for everyone on the instance (30 s for the screening vendor, 15 s for core-api). Two independent reviews found it from both ends, and the first fix introduced two regressions of its own before the rule below settled.

The rule: **an attempt whose time limit was set by the budget, not by the attempt cap, that does not finish is `DeadlineExceeded`, which the breaker records as no outcome and releases any half-open probe slot for.** Only a timeout the cap set is an `AttemptTimeout`, a failure. The same holds for a core-api 504 to an attempt that had less than the smaller of its cap and core-api's own 3 s statement cap left after both hops' margins (150 ms and 100 ms): the budget ended core-api's statement, not core-api. A call is also never started, nor an attempt, with 250 ms or less left, because core-api would refuse it and the refusal would be the gateway's doing.

Two refinements keep the rule honest. If an earlier attempt of the same call failed, a later attempt ended by the budget does not erase it: that failure is what the call raises and records, because a retry that does not fit leaves the original failure. And a vendor quota token is returned only if no attempt reached the vendor, so a short budget cannot lift the quota.

## Considered Options

- **Count the timeout anyway**: simple, and what the first version did; it hands any caller a way to open a breaker for everyone.
- **Count it only past a slow-call threshold** (Resilience4j style): a refinement worth having later, since a budget-limited timeout whose limit was already long is some evidence; not built.
- **Return `deferred` for a budget-limited vendor timeout**: rejected. `vendor_unavailable` would claim a vendor failure the breaker was just told did not happen, a retry with the same short budget would fail again, and the taxonomy already defines an exhausted budget as `deadline_exceeded`.
- **Raise the minimum budget alone**: reduces the window, does not close it, since a slow tool under a legitimate budget still ends at what the budget left.

## Consequences

- A dependency that hangs while all of its traffic carries budgets below the cap plus margin never opens its breaker on timeouts; each such call ends within its own budget as `deadline_exceeded`. Fast failures still open it, and a caller with a normal budget sees a cap-limited timeout and counts it.
- A short-budget caller can only prolong a half-open episode (its probe slot comes back), never end one by its budget alone.
- `screen_entity` can return `deadline_exceeded` for a vendor that was asked and did not answer in the caller's short budget, and `deferred` for one that failed; the earlier failure is what decides.
- The rule is pinned by tests at the retrier, the policy and both clients (including the boundary where the limit equals the cap), by a Hypothesis property on the core-api client (the breaker is open if and only if the last answer that said anything about core-api was a failure), and by a deterministic test that pins "latest failure, not first".
