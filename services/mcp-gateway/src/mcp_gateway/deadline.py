"""The request budget of a tool call, and how it reaches the calls beneath it (LLD §2).

Stage 6 starts the budget and holds it for the call; the core-api client reads it from here,
so no tool passes it along by hand.
"""

from collections.abc import Mapping
from contextvars import ContextVar
from types import MappingProxyType

from kosha_resilience import Deadline

DEADLINE_HEADER = "X-Request-Deadline"
HOP_MARGIN_S = 0.15
"""What each hop takes off the deadline it passes on, so the caller still gets a well-formed
error before its own timeout fires (resilience LLD §2)."""

DOWNSTREAM_MARGIN_S = 0.1
"""What core-api keeps back from the deadline it is sent (its `budget.MARGIN_S`; a test holds
the two together): it refuses a request with nothing left after it."""

CORE_API_STATEMENT_CAP_S = 3.0
"""The longest core-api lets one database statement run whatever the deadline says (its
`db_statement_timeout_ms`; a test holds the two together). A 504 after that long is core-api's
own limit, not the caller's budget."""

START_FLOOR_S = HOP_MARGIN_S + DOWNSTREAM_MARGIN_S
"""The least budget with which an attempt may start: under it core-api is bound to refuse, and
a refusal the gateway caused is not evidence about core-api (resilience LLD §2)."""

CURRENT: ContextVar[Deadline | None] = ContextVar("kosha_request_deadline", default=None)
"""The deadline of the tool call running in this task, if any."""

CLIENT_TIMEOUT_HEADER = "X-Client-Timeout-Ms"
"""How long the client will wait, in milliseconds: it can shorten a call's budget, never
lengthen it, and anything but a plain positive integer is ignored."""

MIN_BUDGET_S = 0.45
"""Less than this at the start of a call and nothing downstream could answer in time, so the
call is refused without asking anyone: the two hops' margins (`START_FLOOR_S`) plus 200 ms to
do the work in (resilience LLD §7)."""

DEFAULT_BUDGET_S = 5.0

TOOL_BUDGET_S: Mapping[str, float] = MappingProxyType(
    {
        # One lookup, or a scan or aggregate: three attempts of up to 2 s would not all fit,
        # and the deadline cuts them short, so the agent waits at most this long.
        "get_customer_profile": 5.0,
        "get_kyc_status": 5.0,
        "list_kyc_documents": 5.0,
        "list_accounts": 5.0,
        "get_account_summary": 5.0,
        "get_transaction": 5.0,
        "get_aml_alert": 5.0,
        "get_document": 5.0,
        "search_customers": 5.0,
        "search_transactions": 5.0,
        "get_spending_insights": 5.0,
        "list_aml_alerts": 5.0,
        # Embeds the query with a paid downstream, then searches (resilience LLD §2: 8 s).
        "search_knowledge_base": 8.0,
        # The vendor: up to two attempts of 1.5 s (the second only after a fast failure).
        "screen_entity": 3.0,
        # Writes: two attempts of up to 4 s, the second only with the original key.
        "raise_dispute": 8.0,
        "flag_transaction_for_review": 8.0,
        # Answers from the gateway's own state.
        "get_service_health": 2.0,
    }
)
