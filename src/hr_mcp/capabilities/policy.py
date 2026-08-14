"""HR Policy Search and Summarization."""
from __future__ import annotations

import re

from mcp.server.fastmcp import FastMCP

from hr_mcp.data.store import store


_SENTENCE = re.compile(r"(?<=[.!?])\s+")


def register(mcp: FastMCP) -> None:
    @mcp.tool()
    def list_policies() -> list[dict]:
        """List every policy in the corpus (id, title, category, effective_date, tags)."""
        return [
            {
                "id": p.id,
                "title": p.title,
                "category": p.category,
                "effective_date": p.effective_date.isoformat(),
                "tags": p.tags,
            }
            for p in store.policies.values()
        ]

    @mcp.tool()
    def search_policies(query: str, top_k: int = 5) -> list[dict]:
        """Full-text search across policy titles, bodies, tags, and categories."""
        results = store.search_policies(query, top_k=top_k)
        return [
            {
                "id": p.id,
                "title": p.title,
                "category": p.category,
                "score": round(score, 4),
                "snippet": _snippet(p.body, query),
            }
            for p, score in results
        ]

    @mcp.tool()
    def get_policy(policy_id: str) -> dict:
        """Return the full text of a policy document."""
        p = store.policies.get(policy_id)
        if p is None:
            return {"error": f"Unknown policy {policy_id}"}
        return p.model_dump()

    @mcp.tool()
    def summarize_policy(policy_id: str, max_words: int = 80) -> dict:
        """Return a short extractive summary of a policy (first key sentences up to `max_words`)."""
        p = store.policies.get(policy_id)
        if p is None:
            return {"error": f"Unknown policy {policy_id}"}
        sentences = _SENTENCE.split(p.body.strip())
        picked: list[str] = []
        words = 0
        for s in sentences:
            wc = len(s.split())
            if words + wc > max_words and picked:
                break
            picked.append(s.strip())
            words += wc
        return {
            "id": p.id,
            "title": p.title,
            "category": p.category,
            "summary": " ".join(picked),
            "word_count": words,
        }


def _snippet(body: str, query: str, radius: int = 60) -> str:
    q = query.lower()
    lower = body.lower()
    idx = lower.find(q)
    if idx < 0:
        return body[:2 * radius].strip() + ("…" if len(body) > 2 * radius else "")
    start = max(0, idx - radius)
    end = min(len(body), idx + len(query) + radius)
    prefix = "…" if start > 0 else ""
    suffix = "…" if end < len(body) else ""
    return prefix + body[start:end].strip() + suffix
