"""Container and local entry point: ``kosha-serve`` or ``python -m embeddings_sim``."""

import uvicorn

from embeddings_sim.settings import Settings


def main() -> None:
    settings = Settings()
    uvicorn.run(
        "embeddings_sim.app:create_app",
        factory=True,
        host=settings.host,
        port=settings.port,
        log_level=settings.log_level,
        proxy_headers=True,
        server_header=False,
        timeout_graceful_shutdown=5,
    )


if __name__ == "__main__":
    main()
