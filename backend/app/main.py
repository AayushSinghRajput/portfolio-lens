from __future__ import annotations

import logging

from fastapi import FastAPI, Request
from fastapi.middleware.cors import CORSMiddleware
from fastapi.responses import JSONResponse

from app.api.routes import ai, analytics, data, health, portfolio
from app.core.config import get_settings

logger = logging.getLogger(__name__)


def create_app() -> FastAPI:
    settings = get_settings()

    app = FastAPI(
        title=settings.APP_NAME,
        version=settings.APP_VERSION,
        description=(
            "PortfolioLens institutional equity portfolio analytics, risk intelligence, "
            "stress simulation, and DeepSeek AI Financial Research Assistant API."
        ),
    )

    app.add_middleware(
        CORSMiddleware,
        allow_origins=settings.cors_origins,
        allow_credentials=True,
        allow_methods=["*"],
        allow_headers=["*"],
    )

    @app.exception_handler(Exception)
    async def unhandled_exception_handler(request: Request, exc: Exception) -> JSONResponse:
        logger.exception("Unhandled error on %s %s", request.method, request.url.path)
        return JSONResponse(
            status_code=500,
            content={"detail": "An internal server error occurred while processing the request."},
        )

    app.include_router(health.router)
    app.include_router(portfolio.router)
    app.include_router(analytics.router)
    app.include_router(data.router)
    app.include_router(ai.router)

    @app.get("/", tags=["Health"])
    @app.head("/", include_in_schema=False)
    def root() -> dict[str, str]:
        return {
            "service": settings.APP_NAME,
            "version": settings.APP_VERSION,
            "status": "ok",
            "health": "/api/health",
            "docs": "/docs",
        }

    return app


app = create_app()
