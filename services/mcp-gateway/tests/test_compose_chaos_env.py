"""Guard: the end-to-end stack's chaos configuration is the one the test signer uses.

`compose.e2e.yaml` cannot import the signer's key, so a change to either that the other does
not follow would make every signed header in the end-to-end tests quietly ignored.
"""

import json
from pathlib import Path

import yaml
from chaos_header import CHAOS_KEY, OPERATOR

COMPOSE_E2E = Path(__file__).parents[3] / "compose.e2e.yaml"


def _gateway_environment() -> dict[str, str]:
    compose = yaml.safe_load(COMPOSE_E2E.read_text(encoding="utf-8"))
    environment: dict[str, str] = compose["services"]["mcp-gateway"]["environment"]
    return environment


def test_the_e2e_gateway_trusts_the_key_and_operator_the_test_signer_uses() -> None:
    environment = _gateway_environment()

    assert environment["CHAOS_ENABLED"] == "true"
    assert environment["CHAOS_KEY"] == CHAOS_KEY
    assert environment["CHAOS_OPERATOR_CLIENTS"] == OPERATOR


def test_the_operator_has_a_role_because_a_machine_client_has_no_groups() -> None:
    environment = _gateway_environment()

    # The e2e tests mint the operator's token with the analyst's scopes: a different Role would
    # make the write they send `forbidden`, and a similarly named client would not be this one.
    assert json.loads(environment["MACHINE_CLIENT_ROLES"]) == {OPERATOR: "analyst"}
