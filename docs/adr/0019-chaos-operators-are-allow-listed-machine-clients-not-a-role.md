# Chaos operators are allow-listed machine clients acting as themselves, not a Role

The chaos header (`X-Kosha-Chaos`, resilience LLD §9) lets a caller make the gateway's downstreams fail on purpose, for demos and resilience tests. The LLD said it is honoured "only for principals with the operator role". [ADR 0016](0016-one-role-per-principal-scopes-capped-by-role.md) and plan v1.0 §4 fix four Roles (support agent, analyst, compliance officer, demo read-only), each describing a job a Staff member does, and none of them is "operate chaos". A header that can open a breaker for everyone on an instance should be reachable by very few identities.

So there is no operator Role. "Operator" means a verified OAuth `client_id` listed in `CHAOS_OPERATOR_CLIENTS` **and** a caller that is that client itself: its token's `sub` equals its `client_id`, which is what a client-credentials token carries. On top of that the header must carry a valid HMAC-SHA256 signature under `CHAOS_KEY` (at least 32 bytes), name the caller's own `client_id` in a signed field, expire within 15 minutes, and the whole stage exists only when `CHAOS_ENABLED` is true. Anything that fails any of those is ignored, never an error, and logged with a reason code.

## Considered Options

- **A fifth Role, `operator`, with no data scopes**: closest to the LLD's wording, but it changes the Role table (a new plan version), amends ADR 0016, the role-table test and the prompt guards, for one demo capability, and it would make every Staff member who is granted it a chaos operator through a human-facing sign-in.
- **A Cognito group or a custom scope for operators**: a scope must also be in a Role's set to survive the scope-and-Role rule of ADR 0016, so it changes the Role table just like a fifth Role, and adds a deployment-time dependency the local stack would have to fake.
- **The signature alone**: whoever holds the key is an operator. Simple, but the key then guards the whole control and an allow-list is a cheap second one.
- **The allow-list without `sub == client_id`**: any Staff member in the pool can sign in through any app client, so listing a human-facing client would make every one of them an operator.

## Consequences

- Every honoured fault is logged at WARNING with the caller's `client_id`, `sub`, the tool, the target and fault, and when it expires; a refusal is logged with a reason code and never with the key or the signature. The audit record has fixed fields and no place for this, so the log is the trail until the audit model grows one.
- An operator client also needs a `MACHINE_CLIENT_ROLES` entry: a client-credentials token has no groups, and without a Role `Authorize` refuses its calls before the chaos stage runs.
- FastMCP takes `client_id` from the token's `client_id`, then `azp`, then `sub`; a token with neither of the first two would pass the `sub == client_id` test. Cognito access tokens always carry `client_id`, so this cannot happen with this repo's identity provider; a different provider needs the check revisited.
- There is no production header minter, only the test signer. A demo script or task that mints headers is a follow-up.
- A persistent fault opens the breaker of one dependency on one instance, for everyone that instance serves, and the audit write shares core-api's breaker: this is what a real outage does, and why the switch is off by default and the list short.
