"""Travel & Expense Policy Guidance."""
from __future__ import annotations

from datetime import date
from typing import Literal, Optional

from mcp.server.fastmcp import FastMCP

from hr_mcp.data.models import Expense
from hr_mcp.data.store import store


def register(mcp: FastMCP) -> None:
    @mcp.tool()
    def get_travel_policy(
        travel_class: Literal["domestic", "international"],
        destination_type: Literal["metro", "non_metro", "tier1", "tier2", "any"],
    ) -> dict:
        """Return travel policy (per-diem, lodging cap, class of travel) for a trip type."""
        for p in store.travel_policies:
            if p.travel_class == travel_class and (
                p.destination_type == destination_type or destination_type == "any"
            ):
                return p.model_dump()
        return {"error": f"No travel policy found for {travel_class}/{destination_type}"}

    @mcp.tool()
    def list_travel_policies() -> list[dict]:
        """List all travel policy variants (all classes and destination types)."""
        return [p.model_dump() for p in store.travel_policies]

    @mcp.tool()
    def submit_expense(
        employee_id: str,
        category: str,
        amount: float,
        currency: str,
        incurred_on: date,
        description: str,
        receipt_url: Optional[str] = None,
    ) -> dict:
        """Submit a new expense claim (status = submitted)."""
        if employee_id not in store.employees:
            return {"error": f"Unknown employee {employee_id}"}
        if amount <= 0:
            return {"error": "amount must be positive"}
        exp = Expense(
            id=store.gen_expense.next(),
            employee_id=employee_id,
            category=category,
            amount=amount,
            currency=currency.upper(),
            incurred_on=incurred_on,
            status="submitted",
            description=description,
            receipt_url=receipt_url,
        )
        store.expenses[exp.id] = exp
        return exp.model_dump()

    @mcp.tool()
    def list_expenses(
        employee_id: str,
        status: Optional[Literal[
            "submitted", "under_review", "approved", "reimbursed", "rejected"
        ]] = None,
    ) -> list[dict]:
        """List an employee's expenses, optionally filtered by status."""
        items = [e for e in store.expenses.values() if e.employee_id == employee_id]
        if status:
            items = [e for e in items if e.status == status]
        items.sort(key=lambda e: e.incurred_on, reverse=True)
        return [e.model_dump() for e in items]

    @mcp.tool()
    def get_expense_status(expense_id: str) -> dict:
        """Return the status and details of a single expense claim."""
        exp = store.expenses.get(expense_id)
        if exp is None:
            return {"error": f"Unknown expense {expense_id}"}
        return exp.model_dump()
