"""Risk tools: `list_aml_alerts`, `get_aml_alert` and `screen_entity` (LLD §6).

The two alert tools need aml:read, which only investigating Roles hold. The queue is worked
soonest SLA first and pages through signed cursors over ``(sla_due_at, alert_id)``. An
alert's evidence uses the payments `Transaction` view, so it carries the same masking rules
and display amounts as a transaction search.

`screen_entity` asks the screening vendor, behind its own breaker, bulkhead and outbound
quota. When the vendor cannot be asked now the answer is `status: "deferred"` with a reason
and when to retry: a normal result, never an error, and nothing is recorded for later.
"""

from collections.abc import Mapping
from datetime import datetime
from typing import Annotated, Any, Literal

from fastmcp import FastMCP
from fastmcp.server.context import Context
from mcp.types import ToolAnnotations
from pydantic import Field, StringConstraints

from kosha_domain.lifecycles import AmlAlertStatus
from kosha_domain.vocabulary import ListSource, ScreeningDecision, Severity, Typology
from mcp_gateway.clients.screening import DeferralReason, Deferred
from mcp_gateway.runtime import core_api, cursors, masked_view, principal, screening
from mcp_gateway.tools.common import READ_ONLY, AlertId, CustomerId, View
from mcp_gateway.tools.payments import Transaction


class AmlAlertSummary(View):
    alert_id: str
    customer_id: str
    rule_id: str
    rule_name: str
    typology: Typology
    severity: Severity
    score: float
    status: AmlAlertStatus
    assigned_to: str | None
    sla_due_at: datetime
    created_at: datetime
    closed_at: datetime | None


class AmlRule(View):
    rule_id: str
    name: str
    typology: Typology
    severity: Severity
    params: dict[str, Any]
    """The thresholds the rule fires on, e.g. ``{"threshold_paise": ..., "window_days": 7}``."""
    enabled: bool


class AmlAlert(AmlAlertSummary):
    narrative: str | None
    disposition: str | None
    str_reference: str | None
    """Set once a Suspicious Transaction Report has been filed with FIU-IND."""
    rule: AmlRule
    triggering_transactions: list[Transaction]
    """The evidence the rule fired on, oldest first."""


class _Position(View):
    sla_due_at: datetime
    alert_id: str


class _Page(View):
    items: list[AmlAlertSummary]
    next: _Position | None


class AlertQueue(View):
    items: list[AmlAlertSummary]
    """Soonest SLA first, then by alert ID."""
    next_cursor: str | None = Field(
        description="Pass back with the same filters for the next page; null on the last."
    )


async def list_aml_alerts(
    ctx: Context,
    *,
    customer_id: CustomerId | None = None,
    statuses: list[AmlAlertStatus] | None = None,
    typologies: list[Typology] | None = None,
    assigned_to: Annotated[
        str | None, Field(max_length=128, description="A Staff member's ID.")
    ] = None,
    limit: Annotated[int, Field(ge=1, le=100)] = 25,
    cursor: Annotated[
        str | None,
        Field(max_length=2048, description="next_cursor from the previous page."),
    ] = None,
) -> AlertQueue:
    """The AML alert queue, soonest SLA first, a page at a time.

    Each alert names the rule it fired on and its severity. To read the next page, call
    again with the same filters and the previous page's next_cursor.
    """
    caller = await principal(ctx)
    pages = cursors(ctx)
    filters: Mapping[str, Any] = {
        "customer_id": customer_id,
        "status": sorted(statuses or []),
        "typology": sorted(typologies or []),
        "assigned_to": assigned_to,
    }
    after = {} if cursor is None else pages.open(cursor, query=filters, sub=caller.sub)
    page = await core_api(ctx).get(
        caller.signed_as(),
        "/v1/aml/alerts",
        _Page,
        params={
            **filters,
            "limit": limit,
            "after_sla_due_at": after.get("sla_due_at"),
            "after_alert_id": after.get("alert_id"),
        },
    )
    next_cursor = (
        None
        if page.next is None
        else pages.issue(
            {"sla_due_at": page.next.sla_due_at.isoformat(), "alert_id": page.next.alert_id},
            query=filters,
            sub=caller.sub,
        )
    )
    return await masked_view(
        ctx, AlertQueue(items=page.items, next_cursor=next_cursor), caller.scopes
    )


async def get_aml_alert(ctx: Context, alert_id: AlertId) -> AmlAlert:
    """One AML alert: the rule and thresholds it fired on, and the Transactions it cites."""
    caller = await principal(ctx)
    alert = await core_api(ctx).get(caller.signed_as(), f"/v1/aml/alerts/{alert_id}", AmlAlert)
    return await masked_view(ctx, alert, caller.scopes)


class ScreeningMatch(View):
    list_source: ListSource = Field(description="The watch list the name matched.")
    matched_name: str = Field(description="The name as the list holds it.")
    match_score: float = Field(description="How close the vendor judges the match, 0 to 1.")


class Screening(View):
    status: Literal["completed", "deferred"] = Field(
        description=(
            "`completed`: the vendor answered. `deferred`: it could not be asked now, nothing "
            "was screened and nothing was recorded; ask again after `retry_after_s`. A deferred "
            "name is not a cleared one."
        )
    )
    decision: ScreeningDecision | None = Field(
        default=None,
        description=(
            "Set when completed. `potential_match` and `true_match` need a human's review."
        ),
    )
    matches: list[ScreeningMatch] = Field(
        default_factory=list[ScreeningMatch],
        description="Set when completed: the watch-list entries the name matched, if any.",
    )
    vendor_ref: str | None = Field(
        default=None, description="Set when completed: the vendor's reference for this screening."
    )
    screened_at: datetime | None = Field(
        default=None, description="Set when completed: when the vendor screened the name, in UTC."
    )
    retry_after_s: float | None = Field(
        default=None,
        description="Set when deferred: how many seconds to wait before asking again.",
    )
    reason: DeferralReason | None = Field(
        default=None,
        description=(
            "Set when deferred. `vendor_unavailable`: the vendor failed or timed out. "
            "`circuit_open`: it has been failing, so it is not being asked until `retry_after_s`. "
            "`rate_limited`: the quota for asking it is used up. `busy`: too many screenings "
            "are in flight."
        ),
    )


SCREENING = ToolAnnotations(
    read_only_hint=True,
    destructive_hint=False,
    idempotent_hint=True,
    open_world_hint=True,
)


async def screen_entity(
    ctx: Context,
    name: Annotated[
        str,
        StringConstraints(strip_whitespace=True, min_length=1, max_length=200),
        Field(description="The name of a person or company, 1 to 200 characters."),
    ],
) -> Screening:
    """Screen a name against the sanctions and politically-exposed-person watch lists.

    This asks an outside screening vendor, which can be slow or down. If the result has
    `status: "deferred"`, nothing was screened and nothing was recorded: wait
    `retry_after_s` seconds and call again, and do not treat the name as cleared. A
    `completed` result carries the `decision` (`clear`, `potential_match` or `true_match`)
    and each match with its list and score.
    """
    caller = await principal(ctx)
    answer = await screening(ctx).screen(name)
    if isinstance(answer, Deferred):
        view = Screening(
            status="deferred", reason=answer.reason, retry_after_s=answer.retry_after_s
        )
    else:
        view = Screening(
            status="completed",
            decision=answer.decision,
            matches=[
                ScreeningMatch.model_validate(m, from_attributes=True) for m in answer.matches
            ],
            vendor_ref=answer.vendor_ref,
            screened_at=answer.screened_at,
        )
    return await masked_view(ctx, view, caller.scopes)


def register(mcp: FastMCP) -> None:
    mcp.tool(list_aml_alerts, title="AML alert queue", annotations=READ_ONLY)
    mcp.tool(get_aml_alert, title="AML alert", annotations=READ_ONLY)
    mcp.tool(screen_entity, title="Screen a name", annotations=SCREENING)
