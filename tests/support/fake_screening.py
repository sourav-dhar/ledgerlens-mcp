"""The screening vendor as a script, for the gateway's tool tests.

It answers the way the vendor's contract says (`POST /v1/screen`): a decision with its
matches, or a `400` / `503`. It keeps what it was asked, so a test can see whether the
vendor was called at all.
"""

from typing import Any

import httpx

CLEAR: dict[str, Any] = {
    "vendor_ref": "VND-0123456789",
    "decision": "clear",
    "matches": [],
    "screened_at": "2026-12-05T10:15:00Z",
}
POTENTIAL_MATCH: dict[str, Any] = {
    "vendor_ref": "VND-abcdef0123",
    "decision": "potential_match",
    "matches": [{"list_source": "OFAC_SDN", "matched_name": "Ravi Kumarr", "match_score": 0.91}],
    "screened_at": "2026-12-05T10:15:01Z",
}
TRUE_MATCH: dict[str, Any] = {
    "vendor_ref": "VND-fedcba9876",
    "decision": "true_match",
    "matches": [
        {"list_source": "UN_SC", "matched_name": "Ravi Kumar", "match_score": 1.0},
        {"list_source": "INTERNAL_PEP", "matched_name": "Ravi Kumar", "match_score": 0.97},
    ],
    "screened_at": "2026-12-05T10:15:02Z",
}


def unavailable(retry_after: str | None = "1") -> httpx.Response:
    headers = {} if retry_after is None else {"Retry-After": retry_after}
    return httpx.Response(
        503,
        json={"error": {"code": "unavailable", "message": "the vendor is busy"}},
        headers=headers,
    )


def rejected(message: str = "the name is empty") -> httpx.Response:
    return httpx.Response(400, json={"error": {"code": "invalid_argument", "message": message}})


class FakeScreeningSim(httpx.AsyncBaseTransport):
    """Answers each request with the next scripted outcome; the last one repeats."""

    def __init__(self, *outcomes: httpx.Response | Exception) -> None:
        self._outcomes = list(outcomes or (httpx.Response(200, json=CLEAR),))
        self.requests: list[httpx.Request] = []

    async def handle_async_request(self, request: httpx.Request) -> httpx.Response:
        await request.aread()
        self.requests.append(request)
        outcome = self._outcomes.pop(0) if len(self._outcomes) > 1 else self._outcomes[0]
        if isinstance(outcome, Exception):
            raise outcome
        return outcome
