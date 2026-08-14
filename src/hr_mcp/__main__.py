"""CLI entrypoint: `python -m hr_mcp` or `hr-mcp`.

Builds the FastMCP streamable-HTTP ASGI app, wraps it with bearer-token
auth + a `/healthz` probe, and runs it under uvicorn.
"""
from __future__ import annotations

import logging

import uvicorn
from starlette.responses import PlainTextResponse
from starlette.routing import Route

from hr_mcp.auth import BearerAuthMiddleware
from hr_mcp.config import settings
from hr_mcp.server import build_server


def _build_app():
    mcp = build_server()
    # Streamable-HTTP transport lives at /mcp on this app.
    app = mcp.streamable_http_app()

    # Health check for platform probes (Render, Fly, Cloud Run all expect one).
    async def healthz(_request):
        return PlainTextResponse("ok")

    app.router.routes.append(Route("/healthz", healthz, methods=["GET"]))
    app.add_middleware(BearerAuthMiddleware, token=settings.auth_token)
    return app


def main() -> None:
    logging.basicConfig(
        level=settings.log_level,
        format="%(asctime)s %(levelname)-7s %(name)s: %(message)s",
    )
    log = logging.getLogger("hr_mcp")
    if settings.auth_token:
        log.info("Bearer-token auth ENABLED")
    else:
        log.warning("Bearer-token auth DISABLED (HR_MCP_AUTH_TOKEN is empty)")
    log.info(
        "Starting HR MCP on http://%s:%d/mcp (streamable HTTP)",
        settings.host, settings.port,
    )
    uvicorn.run(
        _build_app(),
        host=settings.host,
        port=settings.port,
        log_level=settings.log_level.lower(),
    )


if __name__ == "__main__":
    main()
