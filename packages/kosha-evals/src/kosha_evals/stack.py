"""Asking the running stack's core-api, as the gateway would (ADR 0013): each request signed,
for an evaluation actor, at the question's own ceiling, so row-level security sees exactly
what a caller allowed to read the answer would see."""

import time
from collections.abc import Generator
from dataclasses import dataclass, field
from urllib.parse import urlsplit

import httpx

from kosha_domain.signing import SignedRequest, sign
from kosha_evals.golden import GoldenQuestion
from kosha_evals.metrics import Section
from kosha_evals.run import Ranking

ACTOR = "eval-runner"
RANKED = 10
"""Enough for recall@10 and nDCG@10."""


class _Signed(httpx.Auth):
    requires_request_body = True

    def __init__(self, key: bytes, ceiling: str) -> None:
        self._key = key
        self._ceiling = ceiling

    def auth_flow(self, request: httpx.Request) -> Generator[httpx.Request, httpx.Response]:
        signed = SignedRequest(
            method=request.method,
            target=request.url.raw_path.decode("ascii"),
            actor=ACTOR,
            kb_ceiling=self._ceiling,
            body=request.content,
        )
        request.headers.update(sign(self._key, signed, timestamp=int(time.time())))
        yield request


def section_of(citation: str, doc_code: str) -> Section:
    """``kb://compliance/CMP-SOP-004#4.2`` is section 4.2; without a fragment, no number."""
    fragment = urlsplit(citation).fragment
    return Section(doc_code, fragment or None)


@dataclass
class CoreApiSearch:
    http: httpx.Client
    """Its ``base_url`` is core-api's."""
    signing_key: str = field(repr=False)

    def __call__(self, question: GoldenQuestion) -> Ranking:
        response = self.http.get(
            "/v1/kb/search",
            params={"q": question.question, "limit": RANKED},
            auth=_Signed(self.signing_key.encode(), question.min_classification),
        )
        response.raise_for_status()
        body = response.json()
        return Ranking(
            sections=tuple(section_of(r["citation"], r["doc_code"]) for r in body["results"]),
            degraded=bool(body.get("degraded", False)),
            passages=tuple(str(r.get("content", "")) for r in body["results"]),
        )
