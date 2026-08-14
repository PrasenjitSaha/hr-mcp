"""Performance Management Guidance."""
from __future__ import annotations

from datetime import date
from typing import Optional

from mcp.server.fastmcp import FastMCP

from hr_mcp.data.models import Goal, PerformanceReview
from hr_mcp.data.store import store


def register(mcp: FastMCP) -> None:
    @mcp.tool()
    def get_current_review_cycle() -> dict:
        """Return the active performance review cycle."""
        for c in store.review_cycles.values():
            if c.active:
                return c.model_dump()
        return {"error": "No active review cycle"}

    @mcp.tool()
    def list_review_cycles() -> list[dict]:
        """List all known review cycles."""
        return [c.model_dump() for c in store.review_cycles.values()]

    @mcp.tool()
    def get_performance_review(employee_id: str, cycle_id: str) -> dict:
        """Return the performance review record for an employee in a cycle."""
        rec = store.reviews.get((employee_id, cycle_id))
        if rec is None:
            return {"error": f"No review found for {employee_id} in {cycle_id}"}
        return rec.model_dump()

    @mcp.tool()
    def list_goals(employee_id: str, cycle_id: Optional[str] = None) -> list[dict]:
        """List goals for an employee, optionally scoped to a cycle."""
        items = [g for g in store.goals.values() if g.employee_id == employee_id]
        if cycle_id:
            items = [g for g in items if g.cycle_id == cycle_id]
        return [g.model_dump() for g in items]

    @mcp.tool()
    def submit_goal(
        employee_id: str,
        title: str,
        description: str,
        due_date: date,
        weight: float,
        cycle_id: Optional[str] = None,
    ) -> dict:
        """Add a new goal for an employee. Defaults to the active cycle if none supplied."""
        if employee_id not in store.employees:
            return {"error": f"Unknown employee {employee_id}"}
        if cycle_id is None:
            active = [c for c in store.review_cycles.values() if c.active]
            if not active:
                return {"error": "No active review cycle — pass cycle_id explicitly"}
            cycle_id = active[0].id
        if cycle_id not in store.review_cycles:
            return {"error": f"Unknown cycle {cycle_id}"}
        goal = Goal(
            id=store.gen_goal.next(),
            employee_id=employee_id,
            cycle_id=cycle_id,
            title=title,
            description=description,
            due_date=due_date,
            weight=weight,
            status="active",
        )
        store.goals[goal.id] = goal
        return goal.model_dump()

    @mcp.tool()
    def submit_self_assessment(
        employee_id: str,
        cycle_id: str,
        self_rating: float,
        self_comments: str,
    ) -> dict:
        """Submit the self-assessment portion of a performance review (1.0 – 5.0 scale)."""
        if not 1.0 <= self_rating <= 5.0:
            return {"error": "self_rating must be between 1.0 and 5.0"}
        key = (employee_id, cycle_id)
        existing = store.reviews.get(key)
        if existing is None:
            existing = PerformanceReview(employee_id=employee_id, cycle_id=cycle_id)
        updated = existing.model_copy(update={
            "self_rating": self_rating,
            "self_comments": self_comments,
        })
        store.reviews[key] = updated
        return updated.model_dump()
