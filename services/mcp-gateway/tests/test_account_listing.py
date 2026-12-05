"""`list_accounts`: how an agent finds a Customer's Accounts, with the failure matrix (plan §8).

Until it existed, nothing could name an Account from a Customer: `get_account_summary` and
`search_transactions` both need an `account_id`. The list identifies Accounts and shows
their balances; the number is masked for every Role, as everywhere.
"""

from datetime import UTC, datetime
from typing import Any

import pytest
from fastmcp import Client
from fastmcp.server.auth import AccessToken
from gateway_harness import FakeCoreApi, access_token, core_api_error, gateway

from core_api.schemas.accounts import AccountList, AccountListItem
from core_api.schemas.audit import AuditRecord
from kosha_domain.ids import IdPrefix, new_id
from kosha_domain.lifecycles import AccountStatus
from kosha_domain.vocabulary import ProductCode
from mcp_gateway.auth.scopes import ROLE_SCOPES, Role, Scope

pytestmark = pytest.mark.anyio

CUSTOMER_ID = new_id(IdPrefix.CUSTOMER)
OLD = new_id(IdPrefix.ACCOUNT)
NEW = new_id(IdPrefix.ACCOUNT)
PATH = f"/v1/customers/{CUSTOMER_ID}/accounts"
OPENED = datetime(2022, 1, 10, tzinfo=UTC)

ACCOUNTS = AccountList(
    accounts=[
        AccountListItem(
            account_id=OLD,
            account_number="77310000004321",
            ifsc="KOSH0000001",
            product_code=ProductCode.CURRENT,
            status=AccountStatus.CLOSED,
            opened_at=OPENED,
            closed_at=datetime(2024, 3, 1, tzinfo=UTC),
            ledger_balance_paise=0,
            available_balance_paise=0,
            last_txn_at=datetime(2024, 2, 27, tzinfo=UTC),
        ),
        AccountListItem(
            account_id=NEW,
            account_number="77310000009876",
            ifsc="KOSH0000001",
            product_code=ProductCode.SAVINGS_REGULAR,
            status=AccountStatus.ACTIVE,
            opened_at=datetime(2025, 6, 1, tzinfo=UTC),
            closed_at=None,
            ledger_balance_paise=1_250_000,
            available_balance_paise=1_200_000,
            last_txn_at=None,
        ),
    ]
)


@pytest.fixture
def core() -> FakeCoreApi:
    return FakeCoreApi({f"GET {PATH}": ACCOUNTS})


async def call(core: FakeCoreApi, token: AccessToken | None, args: dict[str, Any]) -> Any:
    async with Client(gateway(core, token)) as client:
        return await client.call_tool("list_accounts", args, raise_on_error=False)


async def test_a_customers_accounts_come_back_with_balances_in_rupees_and_paise(
    core: FakeCoreApi,
) -> None:
    result = await call(core, access_token(Role.SUPPORT_AGENT), {"customer_id": CUSTOMER_ID})

    assert not result.is_error
    old, new = result.structured_content["accounts"]
    assert [old["account_id"], new["account_id"]] == [OLD, NEW]
    assert (old["status"], old["closed_at"]) == ("closed", "2024-03-01T00:00:00Z")
    assert (new["ledger_balance_paise"], new["available_balance_paise"]) == (1_250_000, 1_200_000)
    assert (new["ledger_balance_display"], new["available_balance_display"]) == (
        "₹12,500.00",
        "₹12,000.00",
    )
    assert core.last.url.path == PATH


@pytest.mark.parametrize("role", list(Role))
async def test_the_account_number_is_masked_for_every_role(core: FakeCoreApi, role: Role) -> None:
    result = await call(core, access_token(role), {"customer_id": CUSTOMER_ID})

    numbers = [a["account_number"] for a in result.structured_content["accounts"]]
    assert numbers == ["XXXXXX4321", "XXXXXX9876"]


async def test_an_unknown_customer_is_not_found(core: FakeCoreApi) -> None:
    core.route(f"GET {PATH}", core_api_error(404, "not_found"))

    result = await call(core, access_token(Role.ANALYST), {"customer_id": CUSTOMER_ID})

    assert result.is_error
    assert result.structured_content["error"]["code"] == "not_found"


async def test_a_customer_with_no_account_has_an_empty_list(core: FakeCoreApi) -> None:
    core.route(f"GET {PATH}", AccountList(accounts=[]))

    result = await call(core, access_token(Role.ANALYST), {"customer_id": CUSTOMER_ID})

    assert result.structured_content == {"accounts": []}


@pytest.mark.parametrize("bad", ["not-an-id", new_id(IdPrefix.ACCOUNT), "cus_" + "x" * 30])
async def test_a_malformed_customer_id_is_refused_before_core_api_is_called(
    core: FakeCoreApi, bad: str
) -> None:
    result = await call(core, access_token(Role.ANALYST), {"customer_id": bad})

    assert result.is_error
    assert result.structured_content["error"]["code"] == "invalid_argument"
    assert core.requests == []


async def test_without_transactions_read_the_tool_is_forbidden(core: FakeCoreApi) -> None:
    token = access_token(Role.ANALYST, scopes=ROLE_SCOPES[Role.ANALYST] - {Scope.TRANSACTIONS_READ})

    result = await call(core, token, {"customer_id": CUSTOMER_ID})

    assert result.structured_content["error"]["code"] == "forbidden"
    assert core.requests == []


async def test_without_a_verified_identity_the_call_is_unauthenticated(core: FakeCoreApi) -> None:
    result = await call(core, None, {"customer_id": CUSTOMER_ID})

    assert result.structured_content["error"]["code"] == "unauthenticated"


async def test_an_unexpected_answer_from_core_api_is_internal(core: FakeCoreApi) -> None:
    core.route(f"GET {PATH}", core_api_error(200, "x"))

    result = await call(core, access_token(Role.ANALYST), {"customer_id": CUSTOMER_ID})

    assert result.structured_content["error"]["code"] == "internal"


async def test_the_call_is_audited_against_the_customer(core: FakeCoreApi) -> None:
    await call(core, access_token(Role.ANALYST), {"customer_id": CUSTOMER_ID})

    [request] = core.audit_requests
    record = AuditRecord.model_validate_json(request.content)
    assert (record.tool_name, record.outcome) == ("list_accounts", "success")
    assert record.resource_ids == [CUSTOMER_ID]
    assert not record.pii_unmasked  # the number is masked for every Role
