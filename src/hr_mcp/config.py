"""Runtime configuration loaded from environment variables."""
from __future__ import annotations

import os
from dataclasses import dataclass


@dataclass(frozen=True)
class Settings:
    host: str = "0.0.0.0"
    port: int = 8765
    log_level: str = "INFO"
    auth_token: str = ""
    allowed_hosts: tuple[str, ...] = ()


def _resolve_port() -> int:
    # Render (and most PaaS providers) inject $PORT. Fall back to our own var,
    # then to the default.
    for var in ("PORT", "HR_MCP_PORT"):
        raw = os.getenv(var)
        if raw:
            try:
                return int(raw)
            except ValueError:
                continue
    return 8765


def _resolve_allowed_hosts() -> tuple[str, ...]:
    raw = os.getenv("HR_MCP_ALLOWED_HOSTS", "").strip()
    if not raw:
        return ()
    return tuple(h.strip() for h in raw.split(",") if h.strip())


def load_settings() -> Settings:
    return Settings(
        host=os.getenv("HR_MCP_HOST", "0.0.0.0"),
        port=_resolve_port(),
        log_level=os.getenv("HR_MCP_LOG_LEVEL", "INFO").upper(),
        auth_token=os.getenv("HR_MCP_AUTH_TOKEN", "").strip(),
        allowed_hosts=_resolve_allowed_hosts(),
    )


settings = load_settings()
