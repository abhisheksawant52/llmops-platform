"""FastAPI application entrypoint for the llmops-platform service."""

from __future__ import annotations

from fastapi import FastAPI

from llmops import __version__
from llmops.api import deployments, evaluations, prompts
from llmops.config import get_settings
from llmops.logging_config import configure_logging, get_logger

logger = get_logger(__name__)


def create_app() -> FastAPI:
    """Build and configure the FastAPI application.

    Returns:
        A fully wired :class:`fastapi.FastAPI` instance with routers and
        health/readiness probes attached.
    """
    settings = get_settings()
    configure_logging(settings.log_level)

    app = FastAPI(
        title=settings.app_name,
        version=__version__,
        summary="Prompt management, evaluation, deployment, and monitoring for LLMs.",
    )

    app.include_router(prompts.router)
    app.include_router(evaluations.router)
    app.include_router(deployments.router)

    @app.get("/health", tags=["system"])
    def health() -> dict[str, str]:
        """Liveness probe: the process is up and serving requests."""
        return {"status": "ok", "version": __version__}

    @app.get("/ready", tags=["system"])
    def ready() -> dict[str, str]:
        """Readiness probe: dependencies are configured and reachable.

        In this scaffold readiness simply confirms configuration is loaded; a
        production implementation would also check the prompt store and any
        downstream LLM providers.
        """
        return {"status": "ready", "environment": settings.environment}

    logger.info("application configured app=%s env=%s", settings.app_name, settings.environment)
    return app


app = create_app()
