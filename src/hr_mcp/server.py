"""Server assembly: build a FastMCP instance and register all capabilities."""
from __future__ import annotations

from mcp.server.fastmcp import FastMCP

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
