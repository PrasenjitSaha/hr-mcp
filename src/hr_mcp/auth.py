"""Bearer-token authentication middleware.

If `HR_MCP_AUTH_TOKEN` is set, every request must include
`Authorization: Bearer <token>`. Paths in `EXEMPT_PATHS` (health check) bypass
the check so platform probes work without leaking the token.

When the env var is empty, the middleware is a no-op — convenient for local
development.
"""
from __future__ import annotations

import hmac
from typing import Iterable

from starlette.middleware.base import BaseHTTPMiddleware
from starlette.requests import Request
from starlette.responses import JSONResponse


EXEMPT_PATHS: tuple[str, ...] = ("/healthz",)


class BearerAuthMiddleware(BaseHTTPMiddleware):
    def __init__(self, app, token: str | None, exempt: Iterable[str] = EXEMPT_PATHS) -> None:
        super().__init__(app)
        self._token = token or ""
        self._exempt = tuple(exempt)

    async def dispatch(self, request: Request, call_next):
        if not self._token or request.url.path in self._exempt:
            return await call_next(request)

        header = request.headers.get("authorization", "")
        scheme, _, presented = header.partition(" ")
        if scheme.lower() != "bearer" or not presented or not hmac.compare_digest(
            presented, self._token
        ):
            return JSONResponse(
                {"error": "unauthorized", "detail": "valid bearer token required"},
                status_code=401,
                headers={"WWW-Authenticate": 'Bearer realm="hr-mcp"'},
            )
        return await call_next(request)
