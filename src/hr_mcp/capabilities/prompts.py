"""Reusable prompt templates the client can invoke."""
from __future__ import annotations

from mcp.server.fastmcp import FastMCP


def register(mcp: FastMCP) -> None:
    @mcp.prompt(description="Draft a leave application for an employee.")
    def draft_leave_request(employee_id: str, reason: str) -> str:
        return (
            f"You are drafting a leave application on behalf of employee {employee_id}. "
            f"Use the `get_leave_balance` tool to confirm available balance, then compose a "
            f"concise, professional leave request explaining: '{reason}'. "
            f"If dates are not yet decided, ask the user for start_date and end_date before "
            f"calling `apply_leave`."
        )

    @mcp.prompt(description="Walk through a payslip and explain each line item.")
    def explain_payslip(employee_id: str, month: int, year: int) -> str:
        return (
            f"Fetch the payslip for {employee_id} for {month:02d}/{year} using `get_payslip`. "
            f"Then explain each earnings and deduction line in plain language, and reconcile "
            f"the net pay. Call out anything unusual (e.g. one-off bonuses, missing HRA, "
            f"TDS changes)."
        )

    @mcp.prompt(description="Scaffold a self-assessment for a performance review cycle.")
    def performance_self_review(employee_id: str, cycle_id: str) -> str:
        return (
            f"Help employee {employee_id} write a self-assessment for cycle {cycle_id}. "
            f"1) Use `list_goals` to fetch the goals for this cycle. "
            f"2) For each goal, ask the employee for outcome, impact, and evidence. "
            f"3) Suggest a 1.0–5.0 self-rating with justification. "
            f"4) Compose a 4–6 sentence summary suitable for `submit_self_assessment`."
        )
