"""Application factory."""

from collections.abc import AsyncGenerator
from contextlib import asynccontextmanager

import httpx
from fastapi import FastAPI

from core_api import __version__
from core_api.db import Database
from core_api.deadline import DeadlineMiddleware
from core_api.embeddings import QueryEmbedder
from core_api.embeddings import build as build_embedder
from core_api.errors import install_error_handlers
from core_api.health import router as health_router
from core_api.routers.accounts import router as accounts_router
from core_api.routers.aml import router as aml_router
from core_api.routers.audit import router as audit_router
from core_api.routers.cases import router as cases_router
from core_api.routers.customers import router as customers_router
from core_api.routers.insights import router as insights_router
from core_api.routers.kb import router as kb_router
from core_api.routers.kyc import router as kyc_router
from core_api.routers.transactions import router as transactions_router
from core_api.settings import Settings
from kosha_domain.vault import LocalKeyring, PanVault


def create_app(
    settings: Settings | None = None, *, query_embedder: QueryEmbedder | None = None
) -> FastAPI:
    """Build the ASGI app. Tests pass explicit settings (and may pass a query embedder);
    production reads the environment and embeds through ``EMBEDDINGS_BASE_URL`` if set."""
    settings = settings or Settings()
    database = None if settings.database_url is None else Database.from_settings(settings)

    @asynccontextmanager
    async def lifespan(app: FastAPI) -> AsyncGenerator[None]:
        app.state.database = database
        app.state.query_embedder = query_embedder
        if database is None:
            yield
            return
        await database.open()
        try:
            if query_embedder is None and settings.embeddings_base_url:
                async with httpx.AsyncClient(
                    base_url=settings.embeddings_base_url, timeout=5
                ) as http:
                    app.state.query_embedder = build_embedder(settings, database, http)
                    yield
            else:
                yield
        finally:
            await database.close()

    app = FastAPI(title="Kosha Core Banking API", version=__version__, lifespan=lifespan)
    app.state.settings = settings
    app.state.database = None  # until the lifespan has opened the pool
    app.state.query_embedder = None
    passphrase = settings.pan_keyring_passphrase
    app.state.pan_vault = (
        None if passphrase is None else PanVault(LocalKeyring(passphrase.get_secret_value()))
    )
    install_error_handlers(app)
    app.add_middleware(DeadlineMiddleware)
    app.include_router(health_router)
    app.include_router(customers_router)
    app.include_router(kyc_router)
    app.include_router(accounts_router)
    app.include_router(transactions_router)
    app.include_router(insights_router)
    app.include_router(aml_router)
    app.include_router(kb_router)
    app.include_router(audit_router)
    app.include_router(cases_router)
    return app
