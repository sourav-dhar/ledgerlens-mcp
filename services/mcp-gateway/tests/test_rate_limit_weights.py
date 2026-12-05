"""Guard: every tool has a weight, and the weights are the resilience LLD's table."""

import re
from pathlib import Path

from mcp_gateway.auth.scopes import TOOL_SCOPES
from mcp_gateway.ratelimit.weights import TOOL_WEIGHTS

LLD = Path(__file__).parents[3] / "docs" / "architecture" / "lld" / "resilience.md"


def _lld_weights() -> dict[str, int]:
    section = LLD.read_text(encoding="utf-8").split("**Tool weights**", 1)[1].split("\n**", 1)[0]
    weights: dict[str, int] = {}
    for weight, tools in re.findall(r"^\| (\d+) \| ([^|]+) \|", section, flags=re.MULTILINE):
        for tool in re.findall(r"`(\w+)`", tools):
            weights[tool] = int(weight)
    return weights


def test_the_weights_are_the_llds() -> None:
    assert dict(TOOL_WEIGHTS) == _lld_weights()


def test_every_tool_that_can_be_called_has_a_weight() -> None:
    assert set(TOOL_SCOPES) <= set(TOOL_WEIGHTS), set(TOOL_SCOPES) - set(TOOL_WEIGHTS)
