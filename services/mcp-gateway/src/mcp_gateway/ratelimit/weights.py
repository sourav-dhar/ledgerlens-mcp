"""What each tool costs in tokens (resilience LLD §6): dearer tools run out sooner."""

from collections.abc import Mapping
from types import MappingProxyType

DEFAULT_WEIGHT = 1
"""A request that is not a call to a known tool: a listing, a handshake, an unknown name."""

TOOL_WEIGHTS: Mapping[str, int] = MappingProxyType(
    {
        # One indexed lookup.
        "get_customer_profile": 1,
        "get_kyc_status": 1,
        "list_kyc_documents": 1,
        "list_accounts": 1,
        "get_account_summary": 1,
        "get_transaction": 1,
        "get_aml_alert": 1,
        "get_document": 1,
        "get_service_health": 1,
        # Scans a range or aggregates.
        "search_customers": 2,
        "search_transactions": 2,
        "get_spending_insights": 2,
        "list_aml_alerts": 2,
        # A paid or rate-limited downstream: OpenAI, the screening vendor.
        "search_knowledge_base": 3,
        "screen_entity": 3,
        # Writes: a confused agent should hit the wall after a dozen, not a thousand.
        "raise_dispute": 5,
        "flag_transaction_for_review": 5,
    }
)
"""Tokens taken per call. `tests/test_rate_limit_weights.py` holds it to the LLD's table."""
