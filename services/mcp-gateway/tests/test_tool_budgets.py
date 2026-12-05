"""Guard: every tool has a budget, and the budgets are the gateway LLD's table (stage 6)."""

import re
from pathlib import Path

from mcp_gateway.auth.scopes import TOOL_SCOPES
from mcp_gateway.deadline import TOOL_BUDGET_S

LLD = Path(__file__).parents[3] / "docs" / "architecture" / "lld" / "mcp-gateway.md"


def _lld_budgets() -> dict[str, float]:
    section = LLD.read_text(encoding="utf-8").split("**Tool budgets**", 1)[1].split("\n**", 1)[0]
    budgets: dict[str, float] = {}
    for seconds, tools in re.findall(r"^\| (\d+) s \| ([^|]+) \|", section, flags=re.MULTILINE):
        for tool in re.findall(r"`(\w+)`", tools):
            budgets[tool] = float(seconds)
    return budgets


def test_the_budgets_are_the_llds() -> None:
    assert dict(TOOL_BUDGET_S) == _lld_budgets()


def test_every_tool_that_can_be_called_has_a_budget() -> None:
    assert set(TOOL_SCOPES) <= set(TOOL_BUDGET_S), set(TOOL_SCOPES) - set(TOOL_BUDGET_S)
