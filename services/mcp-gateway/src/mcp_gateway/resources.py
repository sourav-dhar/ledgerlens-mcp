"""Resources: `customer://{customer_id}` and `kb://{department}/{doc_code}` (LLD §1, §6).

A resource is a second way to reach data a tool already returns, so it is held to everything
the tool is: `Authorize` needs the scope its URI scheme maps to, the answer is the tool's own
masked, ceiling-limited and size-capped view, `ErrorResults` gives a failure the same body
with a trace ID, and `Audit` records the read.
"""

from fastmcp import FastMCP
from fastmcp.server.context import Context
from pydantic import TypeAdapter
from pydantic import ValidationError as PydanticValidationError

from mcp_gateway.errors import InvalidArgumentError
from mcp_gateway.tools.common import CustomerId
from mcp_gateway.tools.customers import read_customer_profile

JSON = "application/json"
_CUSTOMER_ID = TypeAdapter(CustomerId)


def _checked(adapter: TypeAdapter[str], value: str, what: str) -> str:
    """``value`` if it is a well-formed ``what``; URI parts are not validated by the SDK."""
    try:
        return adapter.validate_python(value)
    except PydanticValidationError:
        msg = f"{what} is not a valid identifier"
        raise InvalidArgumentError(msg) from None


async def customer(customer_id: str, ctx: Context) -> str:
    """A Customer's profile, masked for your Role, as the get_customer_profile tool returns it."""
    profile = await read_customer_profile(ctx, _checked(_CUSTOMER_ID, customer_id, "customer_id"))
    return profile.model_dump_json()


def register(mcp: FastMCP) -> None:
    mcp.resource(
        "customer://{customer_id}",
        name="customer_profile",
        title="Customer profile",
        mime_type=JSON,
    )(customer)
