"""MCP resources — browsable, read-only views onto HR content."""
from __future__ import annotations

import json

from mcp.server.fastmcp import FastMCP

from hr_mcp.data.store import store


def register(mcp: FastMCP) -> None:
    @mcp.resource("hr://policies", description="Index of every HR policy (id, title, category).")
    def policies_index() -> str:
        return json.dumps(
            [
                {"id": p.id, "title": p.title, "category": p.category}
                for p in store.policies.values()
            ],
            indent=2,
        )

    @mcp.resource(
        "hr://policies/{policy_id}",
        description="Full text of a single HR policy document.",
    )
    def policy_doc(policy_id: str) -> str:
        p = store.policies.get(policy_id)
        if p is None:
            return json.dumps({"error": f"Unknown policy {policy_id}"})
        return (
            f"# {p.title}\n"
            f"Category: {p.category}\n"
            f"Effective: {p.effective_date.isoformat()}\n"
            f"Tags: {', '.join(p.tags)}\n\n"
            f"{p.body}"
        )

    @mcp.resource("hr://faqs", description="All HR FAQs (question and answer pairs).")
    def faqs_catalog() -> str:
        return json.dumps(
            [f.model_dump() for f in store.faqs.values()],
            indent=2,
            default=str,
        )

    @mcp.resource(
        "hr://employees/{employee_id}",
        description="Employee profile (read-only).",
    )
    def employee_profile(employee_id: str) -> str:
        emp = store.employees.get(employee_id)
        if emp is None:
            return json.dumps({"error": f"Unknown employee {employee_id}"})
        return json.dumps(emp.model_dump(), indent=2, default=str)
