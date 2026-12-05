"""Guard: a field that looks like personal data carries a masking rule, on every tool.

Masking (LLD §7) is declared on a field's type. Nothing forces a developer adding a tool to
declare it, so this test reads every registered tool's output model, however deeply nested,
and fails on a field whose name says it holds personal data but that no rule covers. A tool
added later is checked without anyone remembering to extend this file.

The name check is deliberately blunt: it is a tripwire for forgetting, not a classifier.
`pan_last4` and `counterparty_account_masked` do not match because they already end in what
the rule would leave, and `pan_status` or `mobile_verified` are about the data, not the data.
"""

import re
import types
import typing
from collections.abc import Iterator
from pathlib import Path

import pytest
from fastmcp.tools import FunctionTool, Tool
from gateway_harness import FakeCoreApi, access_token, gateway
from pydantic import BaseModel

import mcp_gateway
from mcp_gateway.masking import AccountNumber, Mobile, masked_fields

pytestmark = pytest.mark.anyio

SUSPECT = re.compile(r"(^|_)(mobile|phone|email|date_of_birth|dob|pan|aadhaar|account_number|vpa)$")
"""Names that hold personal data: the field itself, or one the data is named in (`*_vpa`)."""


def _models_in(annotation: object) -> Iterator[type[BaseModel]]:
    """Every model inside an annotation: through lists, unions, `Annotated` and dicts."""
    if isinstance(annotation, type) and issubclass(annotation, BaseModel):
        yield annotation
    for member in typing.get_args(annotation):
        yield from _models_in(member)


def _reachable(root: object) -> Iterator[type[BaseModel]]:
    seen: set[type[BaseModel]] = set()
    pending = list(_models_in(root))
    while pending:
        model = pending.pop()
        if model in seen:
            continue
        seen.add(model)
        yield model
        pending.extend(
            m for field in model.model_fields.values() for m in _models_in(field.annotation)
        )


def _ours(model: type[BaseModel]) -> bool:
    """The gateway's own views (and this file's fixtures), not the SDK's protocol types."""
    return model.__module__.startswith("mcp_gateway.") or model.__module__ == __name__


def unguarded_fields(root: object) -> list[str]:
    """``Model.field`` for each suspect field under ``root`` that has no masking rule."""
    return sorted(
        f"{model.__name__}.{name}"
        for model in _reachable(root)
        if _ours(model)
        for name in model.model_fields
        if SUSPECT.search(name) and name not in masked_fields(model)
    )


class _Guarded(BaseModel):
    mobile: Mobile
    note: str


class _Unguarded(BaseModel):
    mobile: str
    account_number: str | None
    counterparty_vpa: str
    pan_last4: str
    mobile_verified: bool


class _Wrapper(BaseModel):
    items: list[_Unguarded | None]
    owner: _Guarded


def test_the_guard_sees_a_missing_rule_however_deeply_it_is_nested() -> None:
    assert unguarded_fields(_Wrapper) == [
        "_Unguarded.account_number",
        "_Unguarded.counterparty_vpa",
        "_Unguarded.mobile",
    ]


def test_a_rule_declared_on_an_optional_field_counts() -> None:
    class Holder(BaseModel):
        account_number: AccountNumber | None

    assert unguarded_fields(Holder) == []


def _output_type(tool: Tool) -> object:
    """What the tool's function is annotated to return."""
    assert isinstance(tool, FunctionTool), f"{tool.name} is not a plain function tool"
    return typing.get_type_hints(tool.fn, include_extras=True).get("return", types.NoneType)


async def test_every_tool_output_masks_the_fields_that_look_like_personal_data() -> None:
    server = gateway(FakeCoreApi(), access_token())
    tools = await server.list_tools()

    assert len(tools) >= 15, "the guard found too few tools to be reading the real ones"
    missing = {
        tool.name: found for tool in tools if (found := unguarded_fields(_output_type(tool)))
    }

    assert missing == {}, f"personal data without a masking rule: {missing}"


def test_tools_and_resources_mask_through_masked_view_so_the_audit_cannot_miss_a_reveal() -> None:
    """A tool that called `mask()` itself would show a Role personal data without saying so."""
    package = Path(mcp_gateway.__file__).parent
    offenders = [
        str(path.relative_to(package))
        for path in [*(package / "tools").glob("*.py"), package / "resources.py"]
        if re.search(r"(?<![\w.])mask\(", path.read_text(encoding="utf-8"))
    ]

    assert offenders == [], f"call masked_view(ctx, view, scopes) instead of mask(): {offenders}"
