"""Asking the running stack's core-api, as the gateway would (ADR 0013): each request signed,
for an evaluation actor, at the question's own ceiling, so row-level security sees exactly
what a caller allowed to read the answer would see."""

import time
from collections.abc import Generator
from dataclasses import dataclass, field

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


_SEPARATOR = " \u203a "
"""Between a section path's levels (plan v0.2)."""


def section_of(doc_code: str, section_path: str | None) -> Section:
    """The section a passage comes from, named as the golden set names it: the innermost
    level's number (for ``4.2 Timelines`` inside section 4, 4.2), or, for a level without one
    such as an API operation, the level itself (``createPayment``)."""
    if not section_path:
        return Section(doc_code, None)
    innermost = section_path.split(_SEPARATOR)[-1].strip()
    first = innermost.split(" ", 1)[0]
    return Section(doc_code, first if first[:1].isdigit() else innermost)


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
            sections=tuple(
                section_of(r["doc_code"], r.get("section_path")) for r in body["results"]
            ),
            # A search not ranked by both halves is not the system under evaluation.
            degraded=bool(body.get("degraded", False)) or body.get("retrieval") != "hybrid",
            passages=tuple(str(r.get("content", "")) for r in body["results"]),
        )
