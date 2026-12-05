"""The simulator: ``POST /v1/embeddings`` as OpenAI answers it, plus health and chaos."""

import asyncio
import logging
import math
from random import SystemRandom
from typing import Literal

from fastapi import APIRouter, FastAPI, Response
from fastapi.responses import JSONResponse
from pydantic import BaseModel, ConfigDict, Field

from embeddings_sim import __version__
from embeddings_sim.recordings import Recordings, key
from embeddings_sim.settings import Settings
from embeddings_sim.vectors import synthetic

logger = logging.getLogger("embeddings_sim")
_dice = SystemRandom()


class EmbeddingRequest(BaseModel):
    model_config = ConfigDict(extra="ignore", frozen=True)

    input: str | list[str]
    model: str
    dimensions: int = Field(default=1024, ge=1, le=3072)
    encoding_format: Literal["float"] = "float"


class Chaos(BaseModel):
    model_config = ConfigDict(extra="forbid", frozen=True)

    error_rate: float = Field(default=0.0, ge=0.0, le=1.0)
    throttle: bool = False
    """Answer every request ``429`` with a ``Retry-After``, as OpenAI does at its limits."""
    retry_after_s: int = Field(default=1, ge=0, le=60)
    """The wait a throttled answer names."""
    latency_ms: int = Field(default=0, ge=0, le=30_000)
    """Added before every answer, to play a slow OpenAI."""


def _tokens(text: str) -> int:
    return max(1, math.ceil(len(text) / 4))


def create_app(settings: Settings | None = None) -> FastAPI:
    settings = settings or Settings()
    app = FastAPI(title="Kosha Embeddings Simulator", version=__version__)
    recorded = Recordings.load(settings.recordings_dir)
    logger.info("%d recorded vectors loaded", len(recorded))
    chaos = {"knobs": Chaos()}

    @app.get("/healthz", include_in_schema=False)
    async def healthz() -> dict[str, str]:
        return {"status": "ok"}

    @app.get("/readyz", include_in_schema=False)
    async def readyz() -> dict[str, object]:
        return {"status": "ok", "recorded_vectors": len(recorded)}

    @app.post("/v1/embeddings", summary="Create embeddings (OpenAI-compatible)")
    async def embeddings(request: EmbeddingRequest, response: Response) -> object:
        knobs = chaos["knobs"]
        if knobs.latency_ms:
            await asyncio.sleep(knobs.latency_ms / 1000)
        if knobs.throttle:
            return JSONResponse(
                {"error": {"message": "Rate limit reached", "type": "requests"}},
                status_code=429,
                headers={"Retry-After": str(knobs.retry_after_s)},
            )
        if knobs.error_rate and _dice.random() < knobs.error_rate:
            return JSONResponse({"error": {"message": "injected failure"}}, status_code=500)
        texts = [request.input] if isinstance(request.input, str) else request.input
        data: list[dict[str, object]] = []
        stand_ins = 0
        for index, text in enumerate(texts):
            vector = recorded.get(key(request.model, request.dimensions, text))
            if vector is None or len(vector) != request.dimensions:
                vector = synthetic(text, request.dimensions)
                stand_ins += 1
            data.append({"object": "embedding", "index": index, "embedding": vector})
        response.headers["x-embeddings-sim-synthetic"] = str(stand_ins)
        tokens = sum(_tokens(text) for text in texts)
        return {
            "object": "list",
            "data": data,
            "model": request.model,
            "usage": {"prompt_tokens": tokens, "total_tokens": tokens},
        }

    if settings.chaos_admin_enabled and settings.aws_lambda_function_name:
        logger.warning("CHAOS_ADMIN_ENABLED is ignored on Lambda")
    elif settings.chaos_admin_enabled:
        admin = APIRouter(prefix="/admin", tags=["admin"])

        @admin.get("/chaos")
        async def get_chaos() -> Chaos:
            return chaos["knobs"]

        @admin.put("/chaos")
        async def put_chaos(knobs: Chaos) -> Chaos:
            chaos["knobs"] = knobs
            return knobs

        @admin.delete("/chaos")
        async def delete_chaos() -> Chaos:
            chaos["knobs"] = Chaos()
            return chaos["knobs"]

        app.include_router(admin)
    return app
