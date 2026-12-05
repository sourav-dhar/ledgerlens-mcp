"""Application factory."""

import logging
from collections.abc import Awaitable, Callable
from datetime import UTC, datetime
from random import SystemRandom

import anyio
from fastapi import FastAPI

from screening_sim import __version__
from screening_sim.chaos import ChaosState, build_admin_router
from screening_sim.errors import document_errors_truthfully, install_error_handlers
from screening_sim.health import router as health_router
from screening_sim.screening import build_router
from screening_sim.settings import Settings

logger = logging.getLogger("screening_sim")


def _utc_now() -> datetime:
    return datetime.now(UTC)


_dice = SystemRandom()


def _roll() -> float:
    return _dice.random()


def create_app(
    settings: Settings | None = None,
    *,
    clock: Callable[[], datetime] = _utc_now,
    sleep: Callable[[float], Awaitable[None]] = anyio.sleep,
    random: Callable[[], float] = _roll,
) -> FastAPI:
    """Build the ASGI app. Tests pass explicit settings; production reads the environment."""
    app = FastAPI(title="Kosha Screening Vendor Simulator", version=__version__)
    app.state.settings = settings or Settings()
    chaos = ChaosState()
    install_error_handlers(app)
    document_errors_truthfully(app)
    app.include_router(health_router)
    app.include_router(build_router(clock, chaos, sleep, random))
    settings = app.state.settings
    if settings.chaos_admin_enabled and settings.aws_lambda_function_name:
        logger.warning(
            "CHAOS_ADMIN_ENABLED is ignored on Lambda: each instance would hold its own knobs "
            "and nothing authenticates the caller. Use the gateway's signed chaos header."
        )
    elif settings.chaos_admin_enabled:
        app.include_router(build_admin_router(chaos))
    return app
