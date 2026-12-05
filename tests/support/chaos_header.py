"""Sign a chaos header the way an operator would (resilience LLD §9).

The signer lives here, apart from the gateway's verifier, so a test of the verifier does not
check the code against itself: the HMAC over everything before the final ``;sig=`` is
written out independently.
"""

import base64
import hashlib
import hmac
import time

CHAOS_KEY = "chaos-key-for-tests-" + "k" * 16
"""A throwaway key, at least 32 bytes, configured into the gateway under test."""
OPERATOR = "ops-console"
"""The OAuth client the gateway under test lists as an operator."""
HEADER = "X-Kosha-Chaos"


def sign(payload: str, key: str = CHAOS_KEY) -> str:
    """``payload`` with its signature appended."""
    digest = hmac.new(key.encode(), payload.encode(), hashlib.sha256).digest()
    return f"{payload};sig={base64.urlsafe_b64encode(digest).rstrip(b'=').decode()}"


def chaos_header(
    fault: str = "error",
    *,
    target: str = "core-api",
    ms: str = "0",
    p: str = "1",
    exp: int | str | None = None,
    client: str = OPERATOR,
    version: str = "v1",
    key: str = CHAOS_KEY,
) -> str:
    """A signed header value minted for ``client``; every field is a string so a test can send
    nonsense. ``exp`` defaults to five minutes from when the header is made."""
    expires = exp if exp is not None else int(time.time()) + 300
    payload = f"{version};client={client};target={target};fault={fault};ms={ms};p={p};exp={expires}"
    return sign(payload, key)
