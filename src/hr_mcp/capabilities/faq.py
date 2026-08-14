"""HR FAQ Resolution."""
from __future__ import annotations

from typing import Optional

from mcp.server.fastmcp import FastMCP

from hr_mcp.data.store import store


def register(mcp: FastMCP) -> None:
    @mcp.tool()
    def list_faqs(category: Optional[str] = None) -> list[dict]:
        """List HR FAQs, optionally filtered by category (e.g. Leave, Payroll, Benefits)."""
        items = list(store.faqs.values())
        if category:
            items = [f for f in items if f.category.lower() == category.lower()]
        return [f.model_dump() for f in items]

    @mcp.tool()
    def search_faqs(query: str, top_k: int = 5) -> list[dict]:
        """Search FAQs by keyword; returns the top matches with a relevance score."""
        results = store.search_faqs(query, top_k=top_k)
        return [
            {**f.model_dump(), "score": round(score, 4)}
            for f, score in results
        ]

    @mcp.tool()
    def get_faq(faq_id: str) -> dict:
        """Return a single FAQ by id."""
        f = store.faqs.get(faq_id)
        if f is None:
            return {"error": f"Unknown FAQ {faq_id}"}
        return f.model_dump()
