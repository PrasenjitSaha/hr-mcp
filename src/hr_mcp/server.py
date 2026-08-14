"""Server assembly: build a FastMCP instance and register all capabilities."""
from __future__ import annotations

from mcp.server.fastmcp import FastMCP
from mcp.server.transport_security import TransportSecuritySettings

from hr_mcp.capabilities import (
    benefits,
    faq,
    learning,
    leave,
    lifecycle,
    performance,
    policy,
    prompts,
    resources,
    travel,
)
from hr_mcp.config import settings


def _transport_security() -> TransportSecuritySettings:
    # FastMCP's DNS-rebinding protection rejects any request whose Host header
    # isn't in `allowed_hosts`. On a PaaS the public hostname must be listed
    # (e.g. hr-mcp.onrender.com). If no hosts are configured, disable the
    # check entirely so local dev works without extra ceremony.
    if not settings.allowed_hosts:
        return TransportSecuritySettings(enable_dns_rebinding_protection=False)
    return TransportSecuritySettings(
        enable_dns_rebinding_protection=True,
        allowed_hosts=list(settings.allowed_hosts),
    )


def build_server() -> FastMCP:
    mcp = FastMCP(
        "hr-system",
        instructions=(
            "Mock HR system exposing eight capability groups: leave & attendance, "
            "benefits & compensation, employee lifecycle, learning & development, "
            "performance management, travel & expense, HR policy search, and HR FAQ. "
            "All data is seeded in memory — restarting the server resets state. "
            "Sample employee ids are E001 through E010."
        ),
        transport_security=_transport_security(),
    )
    for module in (
        leave,
        benefits,
        lifecycle,
        learning,
        performance,
        travel,
        policy,
        faq,
        resources,
        prompts,
    ):
        module.register(mcp)
    return mcp
